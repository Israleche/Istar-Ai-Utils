"""Analytic parameter counting.

The counter is *closed form*: no model is instantiated, no tensor is
allocated.  Its purpose is twofold:

1. to size a run before any GPU is touched, and
2. to provide an independent oracle that the reference PyTorch implementation
   must match exactly (see ``tests/integration/test_param_count_matches_torch``).

Every term is attributed to a category so that the breakdown is auditable.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from istar_neuron.architectures.config import ModelConfig


@dataclass
class ParamBreakdown:
    """Parameter counts split by category."""

    embedding: int = 0
    lm_head: int = 0
    attention: int = 0
    mlp: int = 0
    norms: int = 0
    linear_attention: int = 0
    mtp: int = 0

    @property
    def total(self) -> int:
        return (
            self.embedding
            + self.lm_head
            + self.attention
            + self.mlp
            + self.norms
            + self.linear_attention
            + self.mtp
        )

    def sum(self) -> int:
        return self.total

    def as_dict(self) -> dict[str, int]:
        return {
            "embedding": self.embedding,
            "lm_head": self.lm_head,
            "attention": self.attention,
            "mlp": self.mlp,
            "norms": self.norms,
            "linear_attention": self.linear_attention,
            "mtp": self.mtp,
            "total": self.total,
        }


def _matrix(rows: int, cols: int, *, bias: bool) -> int:
    return rows * cols + (cols if bias else 0)


def count_parameters(config: ModelConfig) -> ParamBreakdown:
    """Return the exact parameter breakdown of ``config``.

    Conventions (documented so that the torch model can match them):

    * Token embedding is ``vocab_size x hidden_size``.  When
      ``tie_word_embeddings`` is true the LM head reuses it and is not counted
      twice.
    * The LM head is a plain linear layer (``hidden_size -> vocab_size``).
    * SwiGLU / GeGLU feed-forward blocks have three matrices.
    * A full-attention layer projects queries to ``q_dim`` (or ``2*q_dim`` when
      the attention output is gated, which emits the gate alongside the
      queries) and the output projection always maps ``q_dim -> hidden_size``.
    * QK-Norm adds one scale vector of ``head_dim`` per query and per key.
    * A linear-attention layer follows the gated delta-rule layout: a fused
      ``in_proj_qkvz`` producing ``2*key_dim + 2*value_dim`` features, a
      ``in_proj_ba`` producing two gates per value head, a depthwise causal
      convolution, per-head ``dt_bias`` and ``A_log`` vectors, a gated output
      norm and an output projection.
    * Each MTP head is one transformer block plus a final norm; a dedicated
      embedding and head are only counted when
      ``mtp_use_dedicated_embeddings`` is set.
    """
    config.validate()

    breakdown = ParamBreakdown()

    embedding_matrix = config.vocab_size * config.hidden_size
    if config.tie_word_embeddings:
        breakdown.embedding += embedding_matrix
    else:
        breakdown.embedding += embedding_matrix
        breakdown.lm_head += _matrix(config.hidden_size, config.vocab_size, bias=False)

    layer_types = config.resolved_layer_types
    n_full = sum(1 for layer in layer_types if layer == "full_attention")
    n_linear = sum(1 for layer in layer_types if layer == "linear_attention")

    # ---- full attention layers ----------------------------------------- #
    attn_per_layer = (
        _matrix(config.hidden_size, config.q_proj_dim, bias=config.use_bias)
        + _matrix(config.hidden_size, config.kv_dim, bias=config.use_bias)
        + _matrix(config.hidden_size, config.kv_dim, bias=config.use_bias)
        + _matrix(config.attn_out_dim, config.hidden_size, bias=config.use_bias)
    )
    qk_norm_per_layer = 2 * config.head_dim if config.qk_norm else 0
    norms_per_layer = 2 * config.hidden_size
    mlp_per_layer = (
        _matrix(config.hidden_size, config.intermediate_size, bias=config.use_bias)
        + _matrix(config.hidden_size, config.intermediate_size, bias=config.use_bias)
        + _matrix(config.intermediate_size, config.hidden_size, bias=config.use_bias)
    )
    breakdown.attention += n_full * attn_per_layer
    breakdown.mlp += (n_full + n_linear) * mlp_per_layer
    breakdown.norms += (n_full + n_linear) * norms_per_layer
    breakdown.norms += n_full * qk_norm_per_layer
    breakdown.norms += config.hidden_size  # final norm before the LM head

    # ---- linear attention layers ---------------------------------------- #
    if n_linear:
        conv_channels = 2 * config.linear_key_dim + config.linear_value_dim
        linear_per_layer = (
            _matrix(
                config.hidden_size,
                2 * config.linear_key_dim + 2 * config.linear_value_dim,
                bias=config.use_bias,
            )
            + _matrix(config.hidden_size, 2 * config.linear_num_value_heads, bias=config.use_bias)
            + config.linear_conv_kernel_dim * conv_channels
            + 2 * config.linear_num_value_heads  # dt_bias + A_log
            + config.linear_value_dim  # gated output norm
            + _matrix(config.linear_value_dim, config.hidden_size, bias=config.use_bias)
        )
        breakdown.linear_attention += n_linear * linear_per_layer

    # ---- multi-token prediction heads ----------------------------------- #
    if config.mtp_num_hidden_layers:
        mtp_block = (
            _matrix(config.hidden_size, config.q_proj_dim, bias=config.use_bias)
            + _matrix(config.hidden_size, config.kv_dim, bias=config.use_bias)
            + _matrix(config.hidden_size, config.kv_dim, bias=config.use_bias)
            + _matrix(config.attn_out_dim, config.hidden_size, bias=config.use_bias)
            + (2 * config.head_dim if config.qk_norm else 0)
            + 2 * config.hidden_size
            + mlp_per_layer
        )
        breakdown.mtp += config.mtp_num_hidden_layers * mtp_block
        breakdown.mtp += config.hidden_size  # final norm of the MTP head
        if config.mtp_use_dedicated_embeddings:
            breakdown.mtp += embedding_matrix
            breakdown.mtp += _matrix(config.hidden_size, config.vocab_size, bias=False)

    return breakdown


def count_parameters_total(config: ModelConfig) -> int:
    """Convenience wrapper returning only the total parameter count."""
    return count_parameters(config).total


def non_embedding_parameters(config: ModelConfig) -> int:
    """Parameters excluding embeddings and the LM head.

    This is the ``N`` used by the Chinchilla-style compute model
    (``FLOPs ~= 6 * N * D``).  Using non-embedding parameters avoids
    over-counting for models with a large vocabulary, where the embedding
    matrix dominates the parameter count but contributes proportionally little
    to the per-token compute of the transformer body.
    """
    breakdown = count_parameters(config)
    return breakdown.total - breakdown.embedding - breakdown.lm_head
