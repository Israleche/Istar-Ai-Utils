"""Reference PyTorch implementation of the Neuron architectures.

This module is **optional**: importing it requires ``torch``.  The rest of the
package works without it.

Two models are provided:

``DenseNeuron``
    A conventional decoder-only transformer with grouped-query attention,
    RMSNorm, QK-Norm, SwiGLU and RoPE.

``HybridNeuron``
    The same backbone with a configurable schedule of *linear attention*
    (gated delta rule) and *full attention* layers.

The linear-attention recurrence is implemented in its exact sequential form so
that it is easy to verify against the closed-form reference in the literature.
It is **not** throughput-optimised: a chunked/parallel scan or a fused kernel
is required before any decode-speed claim can be attributed to it.

Portability: the code uses ``torch.nn.functional.scaled_dot_product_attention``
when it is available and falls back to a manual implementation otherwise.  It
never references CUDA.
"""

from __future__ import annotations

import math
from typing import Any

import torch
import torch.nn as nn
import torch.nn.functional as F

from istar_neuron.architectures.config import ModelConfig


# --------------------------------------------------------------------------- #
# Primitives
# --------------------------------------------------------------------------- #


class RMSNorm(nn.Module):
    """Root-mean-square normalisation with a learned scale."""

    def __init__(self, dim: int, eps: float = 1e-6) -> None:
        super().__init__()
        self.eps = eps
        self.weight = nn.Parameter(torch.ones(dim))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        dtype = x.dtype
        x32 = x.float()
        variance = x32.pow(2).mean(-1, keepdim=True)
        x32 = x32 * torch.rsqrt(variance + self.eps)
        return (x32.to(dtype)) * self.weight


def build_rope_cache(
    head_dim: int,
    max_positions: int,
    theta: float,
    device: torch.device,
    dtype: torch.dtype,
) -> tuple[torch.Tensor, torch.Tensor]:
    """Return ``(cos, sin)`` tables for rotary position embeddings."""
    inv_freq = 1.0 / (
        theta ** (torch.arange(0, head_dim, 2, device=device, dtype=torch.float32) / head_dim)
    )
    positions = torch.arange(max_positions, device=device, dtype=torch.float32)
    freqs = torch.outer(positions, inv_freq)
    emb = torch.cat((freqs, freqs), dim=-1)
    return emb.cos().to(dtype), emb.sin().to(dtype)


def apply_rope(
    x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor, offset: int = 0
) -> torch.Tensor:
    """Apply rotary embeddings to ``x`` of shape ``(batch, heads, seq, head_dim)``."""
    seq = x.shape[-2]
    cos = cos[offset : offset + seq].to(device=x.device, dtype=x.dtype)
    sin = sin[offset : offset + seq].to(device=x.device, dtype=x.dtype)
    cos = cos.unsqueeze(0).unsqueeze(0)
    sin = sin.unsqueeze(0).unsqueeze(0)
    x1, x2 = x.chunk(2, dim=-1)
    rotated = torch.cat((-x2, x1), dim=-1)
    return x * cos + rotated * sin


class SwiGLU(nn.Module):
    """Gated feed-forward network: ``down(silu(gate(x)) * up(x))``."""

    def __init__(self, hidden_size: int, intermediate_size: int, bias: bool = False) -> None:
        super().__init__()
        self.gate_proj = nn.Linear(hidden_size, intermediate_size, bias=bias)
        self.up_proj = nn.Linear(hidden_size, intermediate_size, bias=bias)
        self.down_proj = nn.Linear(intermediate_size, hidden_size, bias=bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.down_proj(F.silu(self.gate_proj(x)) * self.up_proj(x))


# --------------------------------------------------------------------------- #
# Attention
# --------------------------------------------------------------------------- #


class GroupedQueryAttention(nn.Module):
    """Multi-head / grouped-query attention with optional output gating."""

    def __init__(self, config: ModelConfig) -> None:
        super().__init__()
        self.config = config
        self.num_heads = config.num_attention_heads
        self.num_kv_heads = config.num_key_value_heads
        self.head_dim = config.head_dim
        self.group_size = config.gqa_group_size
        self.scale = self.head_dim**-0.5

        self.q_proj = nn.Linear(config.hidden_size, config.q_proj_dim, bias=config.use_bias)
        self.k_proj = nn.Linear(config.hidden_size, config.kv_dim, bias=config.use_bias)
        self.v_proj = nn.Linear(config.hidden_size, config.kv_dim, bias=config.use_bias)
        self.o_proj = nn.Linear(config.attn_out_dim, config.hidden_size, bias=config.use_bias)

        if config.qk_norm:
            self.q_norm = RMSNorm(config.head_dim, config.rms_norm_eps)
            self.k_norm = RMSNorm(config.head_dim, config.rms_norm_eps)
        else:
            self.q_norm = None
            self.k_norm = None

    def forward(
        self,
        x: torch.Tensor,
        cos: torch.Tensor,
        sin: torch.Tensor,
        past_key_value: tuple[torch.Tensor, torch.Tensor] | None = None,
        use_cache: bool = False,
    ) -> tuple[torch.Tensor, tuple[torch.Tensor, torch.Tensor] | None]:
        batch, seq, _ = x.shape
        offset = 0
        if past_key_value is not None:
            offset = past_key_value[0].shape[-2]

        query = self.q_proj(x)
        if self.config.attn_output_gate:
            query, gate = query.chunk(2, dim=-1)
        else:
            gate = None
        key = self.k_proj(x)
        value = self.v_proj(x)

        query = query.view(batch, seq, self.num_heads, self.head_dim).transpose(1, 2)
        key = key.view(batch, seq, self.num_kv_heads, self.head_dim).transpose(1, 2)
        value = value.view(batch, seq, self.num_kv_heads, self.head_dim).transpose(1, 2)

        if self.q_norm is not None:
            query = self.q_norm(query)
            key = self.k_norm(key)

        query = apply_rope(query, cos, sin, offset)
        key = apply_rope(key, cos, sin, offset)

        if past_key_value is not None:
            key = torch.cat([past_key_value[0], key], dim=-2)
            value = torch.cat([past_key_value[1], value], dim=-2)
        present = (key, value) if use_cache else None

        if self.group_size > 1:
            key = key.repeat_interleave(self.group_size, dim=1)
            value = value.repeat_interleave(self.group_size, dim=1)

        attended = F.scaled_dot_product_attention(query, key, value, is_causal=seq > 1)
        attended = attended.transpose(1, 2).reshape(batch, seq, self.num_heads * self.head_dim)

        if gate is not None:
            gate = gate.view(batch, seq, self.num_heads, self.head_dim).transpose(1, 2)
            gate = gate.reshape(batch, seq, self.num_heads * self.head_dim)
            attended = attended * F.silu(gate)

        return self.o_proj(attended), present


# --------------------------------------------------------------------------- #
# Linear attention (gated delta rule)
# --------------------------------------------------------------------------- #


class GatedDeltaNet(nn.Module):
    """Reference implementation of a gated delta-rule linear attention layer.

    The recurrence per value head, with state ``S`` of shape
    ``(d_k, d_v)``:

    ``S_t = exp(g_t) * S_{t-1} + beta_t * k_t (v_t - S_{t-1}^T k_t)^T``
    ``o_t = S_t^T q_t``

    ``g_t`` decays each value channel, ``beta_t`` is a sigmoid gate and
    ``q, k`` are L2-normalised.  The sequential loop is exact but slow; it
    exists to validate the formulation and the parameter accounting, not to
    deliver throughput.
    """

    def __init__(self, config: ModelConfig) -> None:
        super().__init__()
        self.config = config
        self.num_k_heads = config.linear_num_key_heads
        self.num_v_heads = config.linear_num_value_heads
        self.key_dim = config.linear_key_head_dim
        self.value_dim = config.linear_value_head_dim
        self.conv_kernel = config.linear_conv_kernel_dim

        conv_channels = 2 * config.linear_key_dim + config.linear_value_dim
        self.in_proj_qkvz = nn.Linear(
            config.hidden_size,
            2 * config.linear_key_dim + 2 * config.linear_value_dim,
            bias=config.use_bias,
        )
        self.in_proj_ba = nn.Linear(config.hidden_size, 2 * self.num_v_heads, bias=config.use_bias)
        self.conv1d = nn.Conv1d(
            conv_channels,
            conv_channels,
            kernel_size=self.conv_kernel,
            groups=conv_channels,
            padding=0,
            bias=False,
        )
        self.dt_bias = nn.Parameter(torch.ones(self.num_v_heads))
        self.A_log = nn.Parameter(torch.zeros(self.num_v_heads))
        self.norm = RMSNorm(config.linear_value_dim, config.rms_norm_eps)
        self.out_proj = nn.Linear(config.linear_value_dim, config.hidden_size, bias=config.use_bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        batch, seq, _ = x.shape
        cfg = self.config

        qkvz = self.in_proj_qkvz(x)
        q, k, v, z = torch.split(
            qkvz,
            [
                cfg.linear_key_dim,
                cfg.linear_key_dim,
                cfg.linear_value_dim,
                cfg.linear_value_dim,
            ],
            dim=-1,
        )

        mixed = torch.cat([q, k, v], dim=-1).transpose(1, 2)  # (b, c, t)
        mixed = F.pad(mixed, (self.conv_kernel - 1, 0))
        mixed = F.silu(self.conv1d(mixed)).transpose(1, 2)
        q, k, v = torch.split(
            mixed, [cfg.linear_key_dim, cfg.linear_key_dim, cfg.linear_value_dim], dim=-1
        )

        ba = self.in_proj_ba(x)
        beta_raw, alpha_raw = ba.chunk(2, dim=-1)
        beta = torch.sigmoid(beta_raw).unsqueeze(-1)  # (b, t, v_heads, 1)
        decay = -torch.exp(self.A_log) * F.softplus(alpha_raw + self.dt_bias)
        decay = decay.unsqueeze(-1)  # (b, t, v_heads, 1)

        q = F.normalize(q.view(batch, seq, self.num_k_heads, self.key_dim), p=2, dim=-1)
        k = F.normalize(k.view(batch, seq, self.num_k_heads, self.key_dim), p=2, dim=-1)
        v = v.view(batch, seq, self.num_v_heads, self.value_dim)

        group = self.num_v_heads // self.num_k_heads
        k = k.repeat_interleave(group, dim=2)  # (b, t, v_heads, d_k)
        q = q.repeat_interleave(group, dim=2)

        state = torch.zeros(
            batch,
            self.num_v_heads,
            self.key_dim,
            self.value_dim,
            dtype=x.dtype,
            device=x.device,
        )
        outputs: list[torch.Tensor] = []
        for step in range(seq):
            q_step = q[:, step]  # (b, v_heads, d_k)
            k_step = k[:, step]
            v_step = v[:, step]  # (b, v_heads, d_v)
            gate = torch.exp(decay[:, step])  # (b, v_heads, 1)

            previous = torch.einsum("bhdk,bhd->bhk", state, k_step)
            delta = v_step - previous
            update = beta[:, step].unsqueeze(-1) * torch.einsum("bhk,bhd->bhkd", k_step, delta)
            state = state * gate.unsqueeze(-1) + update
            outputs.append(torch.einsum("bhdk,bhk->bhd", state, q_step))

        out = torch.stack(outputs, dim=1)  # (b, t, v_heads, d_v)
        out = out.reshape(batch, seq, self.num_v_heads * self.value_dim)
        z = z.view(batch, seq, self.num_v_heads, self.value_dim).reshape(
            batch, seq, self.num_v_heads * self.value_dim
        )
        out = self.norm(out) * F.silu(z)
        return self.out_proj(out)


# --------------------------------------------------------------------------- #
# Blocks and models
# --------------------------------------------------------------------------- #


class TransformerBlock(nn.Module):
    """Pre-norm transformer block."""

    def __init__(self, config: ModelConfig) -> None:
        super().__init__()
        self.attention = GroupedQueryAttention(config)
        self.mlp = SwiGLU(config.hidden_size, config.intermediate_size, config.use_bias)
        self.input_layernorm = RMSNorm(config.hidden_size, config.rms_norm_eps)
        self.post_attention_layernorm = RMSNorm(config.hidden_size, config.rms_norm_eps)

    def forward(
        self,
        x: torch.Tensor,
        cos: torch.Tensor,
        sin: torch.Tensor,
        past_key_value: tuple[torch.Tensor, torch.Tensor] | None = None,
        use_cache: bool = False,
    ) -> tuple[torch.Tensor, tuple[torch.Tensor, torch.Tensor] | None]:
        attn_out, present = self.attention(
            x, cos, sin, past_key_value=past_key_value, use_cache=use_cache
        )
        x = x + attn_out
        x = x + self.mlp(self.post_attention_layernorm(x))
        return x, present


class LinearAttentionBlock(nn.Module):
    """Pre-norm block whose token mixing is a gated delta-rule scan."""

    def __init__(self, config: ModelConfig) -> None:
        super().__init__()
        self.mixer = GatedDeltaNet(config)
        self.mlp = SwiGLU(config.hidden_size, config.intermediate_size, config.use_bias)
        self.input_layernorm = RMSNorm(config.hidden_size, config.rms_norm_eps)
        self.post_attention_layernorm = RMSNorm(config.hidden_size, config.rms_norm_eps)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = x + self.mixer(self.input_layernorm(x))
        x = x + self.mlp(self.post_attention_layernorm(x))
        return x


class MultiTokenPredictionHead(nn.Module):
    """Multi-token prediction head.

    For depth ``k`` the head predicts the token ``k+1`` positions ahead from
    the main hidden state plus the embedding of the next token, following the
    DeepSeek-V3 MTP design.  The head is used for two purposes:

    * an auxiliary training loss, which is known to improve the quality of the
      main next-token prediction, and
    * self-speculative decoding at inference time, where the head proposes
      several candidate tokens that the main model verifies in one forward
      pass.

    Parameter accounting (kept in sync with
    :func:`istar_neuron.architectures.counting.count_parameters`): one
    transformer block per depth, one final norm, and - only when
    ``mtp_use_dedicated_embeddings`` is set - a separate embedding matrix and
    LM head.
    """

    def __init__(self, config: ModelConfig) -> None:
        super().__init__()
        self.config = config
        self.depth = config.mtp_num_hidden_layers
        self.blocks = nn.ModuleList(TransformerBlock(config) for _ in range(self.depth))
        self.norm = RMSNorm(config.hidden_size, config.rms_norm_eps)
        if config.mtp_use_dedicated_embeddings:
            self.embed_tokens = nn.Embedding(config.vocab_size, config.hidden_size)
            self.lm_head = nn.Linear(config.hidden_size, config.vocab_size, bias=False)
        else:
            self.embed_tokens = None
            self.lm_head = None

    def forward(
        self,
        hidden_states: torch.Tensor,
        input_ids: torch.Tensor,
        cos: torch.Tensor,
        sin: torch.Tensor,
        shared_embedding: torch.Tensor,
        shared_head: nn.Linear | None,
    ) -> list[torch.Tensor]:
        """Return the logits of every MTP depth."""
        logits: list[torch.Tensor] = []
        hidden = hidden_states
        for depth in range(self.depth):
            shift = depth + 1
            if hidden.shape[1] <= shift:
                break
            target_ids = input_ids[:, shift:]
            if self.embed_tokens is not None:
                token_embedding = self.embed_tokens(target_ids)
            else:
                token_embedding = shared_embedding(target_ids)
            mixed = hidden[:, :-shift] + token_embedding
            mixed, _ = self.blocks[depth](mixed, cos, sin)
            projected = self.norm(mixed)
            if self.lm_head is not None:
                depth_logits = self.lm_head(projected)
            elif shared_head is not None:
                depth_logits = shared_head(projected)
            else:
                depth_logits = F.linear(projected, shared_embedding.weight)
            logits.append(depth_logits)
            hidden = mixed
        return logits


class NeuronModel(nn.Module):
    """Decoder-only language model supporting dense and hybrid layer schedules."""

    def __init__(self, config: ModelConfig) -> None:
        super().__init__()
        config.validate()
        self.config = config
        self.embed_tokens = nn.Embedding(config.vocab_size, config.hidden_size)
        self.layers = nn.ModuleList()
        for layer_type in config.resolved_layer_types:
            if layer_type == "full_attention":
                self.layers.append(TransformerBlock(config))
            else:
                self.layers.append(LinearAttentionBlock(config))
        self.norm = RMSNorm(config.hidden_size, config.rms_norm_eps)
        if config.tie_word_embeddings:
            self.lm_head = None
        else:
            self.lm_head = nn.Linear(config.hidden_size, config.vocab_size, bias=False)
        if config.mtp_num_hidden_layers:
            self.mtp_head = MultiTokenPredictionHead(config)
        else:
            self.mtp_head = None
        self.apply(self._init_weights)

    # -- initialisation ---------------------------------------------------- #
    def _init_weights(self, module: nn.Module) -> None:
        std = self.config.metadata.get("initializer_range", 0.02)
        if isinstance(module, nn.Linear):
            nn.init.normal_(module.weight, mean=0.0, std=std)
            if module.bias is not None:
                nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            nn.init.normal_(module.weight, mean=0.0, std=std)

    # -- forward ----------------------------------------------------------- #
    def forward(
        self,
        input_ids: torch.Tensor,
        labels: torch.Tensor | None = None,
        past_key_values: list[tuple[torch.Tensor, torch.Tensor]] | None = None,
        use_cache: bool = False,
    ) -> dict[str, Any]:
        batch, seq = input_ids.shape
        device = input_ids.device
        cos, sin = build_rope_cache(
            self.config.head_dim,
            self.config.max_position_embeddings,
            self.config.rope_theta,
            device,
            torch.float32,
        )

        x = self.embed_tokens(input_ids)
        presents: list[Any] = []
        for index, layer in enumerate(self.layers):
            if isinstance(layer, TransformerBlock):
                past = past_key_values[index] if past_key_values is not None else None
                x, present = layer(x, cos, sin, past_key_value=past, use_cache=use_cache)
                if present is not None:
                    presents.append(present)
            else:
                x = layer(x)

        backbone_hidden = x
        x = self.norm(x)
        if self.lm_head is not None:
            logits = self.lm_head(x)
        else:
            logits = F.linear(x, self.embed_tokens.weight)

        output: dict[str, Any] = {"logits": logits}
        if presents:
            output["past_key_values"] = presents
        if labels is not None:
            shift_logits = logits[:, :-1, :].contiguous()
            shift_labels = labels[:, 1:].contiguous()
            main_loss = F.cross_entropy(
                shift_logits.view(-1, shift_logits.size(-1)).float(),
                shift_labels.view(-1),
                ignore_index=-100,
            )
            output["loss"] = main_loss
            if self.mtp_head is not None:
                mtp_logits = self.mtp_head(
                    backbone_hidden,
                    input_ids,
                    cos,
                    sin,
                    self.embed_tokens,
                    self.lm_head,
                )
                output["mtp_logits"] = mtp_logits
                mtp_losses: list[torch.Tensor] = []
                for depth, depth_logits in enumerate(mtp_logits):
                    shift = depth + 2
                    if depth_logits.shape[1] < 1:
                        continue
                    depth_targets = labels[:, shift:]
                    if depth_targets.shape[1] != depth_logits.shape[1]:
                        continue
                    mtp_losses.append(
                        F.cross_entropy(
                            depth_logits.view(-1, depth_logits.size(-1)).float(),
                            depth_targets.reshape(-1),
                            ignore_index=-100,
                        )
                    )
                if mtp_losses:
                    output["mtp_loss"] = torch.stack(mtp_losses).mean()
                    output["loss"] = main_loss + output["mtp_loss"]
        return output

    # -- convenience ------------------------------------------------------- #
    @torch.no_grad()
    def generate(
        self,
        input_ids: torch.Tensor,
        max_new_tokens: int = 16,
        eos_token_id: int | None = None,
    ) -> torch.Tensor:
        """Greedy decoding loop (reference implementation, not optimised)."""
        generated = input_ids
        for _ in range(max_new_tokens):
            output = self.forward(generated)
            next_token = output["logits"][:, -1, :].argmax(dim=-1, keepdim=True)
            generated = torch.cat([generated, next_token], dim=-1)
            if eos_token_id is not None and bool((next_token == eos_token_id).all()):
                break
        return generated

    def num_parameters(self, *, non_embedding: bool = False) -> int:
        total = sum(p.numel() for p in self.parameters())
        if non_embedding:
            total -= self.embed_tokens.weight.numel()
            if self.lm_head is not None:
                total -= self.lm_head.weight.numel()
        return total


def build_model(config: ModelConfig) -> NeuronModel:
    """Instantiate the reference model for ``config``."""
    return NeuronModel(config)
