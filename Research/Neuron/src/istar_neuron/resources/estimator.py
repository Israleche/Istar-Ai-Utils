"""Resource estimator: parameters, FLOPs, memory, GPU-hours and storage.

This module is the quantitative backbone of the Istar Neuron feasibility work.
Everything it produces is an **estimate** derived from published specifications
and explicit formulas; the module never claims to have measured anything.

Models
------
Training compute (Kaplan et al. 2020, Hoffmann et al. 2022)::

    FLOPs_total ~= 6 * N * D + attention term

where ``N`` is the number of *non-embedding* parameters, ``D`` the number of
training tokens and the constant 6 accounts for forward (2), backward (4).
The attention term ``12 * L * S * d_attn * D`` becomes dominant when the
sequence length exceeds the hidden dimension, which is exactly the regime where
Chinchilla-style estimates break down.  Both terms are reported separately.

Inference (roofline)
--------------------
Single-stream decode of a transformer is memory-bandwidth bound::

    tok/s <= HBM_bandwidth / bytes_read_per_token

with::

    bytes_read_per_token = weight_bytes
                          + 2 * L_full * kv_dim * bytes_per_elem      (KV re-read)
                          + linear_state_bytes_per_layer               (SSM state)

The estimate is then scaled by an *achievable fraction* that accounts for
kernel launch overhead and imperfect bandwidth utilisation.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import asdict, dataclass, field
from typing import Any

from istar_neuron.architectures.config import ModelConfig
from istar_neuron.architectures.counting import count_parameters, non_embedding_parameters
from istar_neuron.resources.hardware import GPUProfile, get_profile, bytes_for_precision
from istar_neuron.utils.config_io import load_config_file
from istar_neuron.utils.logging import get_logger

LOGGER = get_logger(__name__)

# Analytical constant for the gated delta-rule recurrence: the chunked
# delta-rule update performs a small fixed number of matrix products of
# shape (key_dim x value_dim) per token.  The value 12 counts 6 multiply-add
# matrix products at 2 FLOPs each.  It is an approximation, flagged as such in
# the reports.
DELTA_RULE_MATMULS = 6.0


# --------------------------------------------------------------------------- #
# Training estimate
# --------------------------------------------------------------------------- #


@dataclass
class MemoryBreakdown:
    """Per-GPU memory in GiB."""

    weights: float = 0.0
    gradients: float = 0.0
    optimizer: float = 0.0
    activations: float = 0.0
    kv_cache: float = 0.0
    overhead: float = 0.0

    @property
    def total(self) -> float:
        return (
            self.weights
            + self.gradients
            + self.optimizer
            + self.activations
            + self.kv_cache
            + self.overhead
        )

    def as_dict(self) -> dict[str, float]:
        payload = asdict(self)
        payload["total"] = self.total
        return payload


@dataclass
class TrainEstimate:
    """Result of :func:`estimate_training`."""

    model_name: str
    params_total: int
    params_non_embedding: int
    tokens: float
    sequence_length: int
    global_batch_tokens: int
    micro_batch_tokens: int
    precision: str
    num_gpus: int
    mfu: float
    parallel_efficiency: float
    flops_per_token: float
    flops_total: float
    tokens_per_second_per_gpu: float
    tokens_per_second_total: float
    gpu_hours: float
    walltime_hours: float
    memory: MemoryBreakdown
    storage: dict[str, float]
    notes: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["memory"] = self.memory.as_dict()
        return payload


def flops_per_token(config: ModelConfig, sequence_length: int) -> dict[str, float]:
    """Break down the forward FLOPs per token.

    Returns the transformer-body term, the quadratic-attention term and the
    linear-attention recurrence term separately so that the assumption behind
    the 6*N*D shortcut can be checked.
    """
    body_params = non_embedding_parameters(config)
    body = 2.0 * body_params

    layer_types = config.resolved_layer_types
    n_full = sum(1 for layer in layer_types if layer == "full_attention")
    n_linear = sum(1 for layer in layer_types if layer == "linear_attention")

    # Causal average: each query attends to ~S/2 keys on average.
    attention = 4.0 * n_full * (sequence_length / 2.0) * config.q_dim

    linear = 0.0
    if n_linear:
        linear = (
            DELTA_RULE_MATMULS * 2.0 * n_linear * config.linear_key_dim * config.linear_value_dim
        )

    return {
        "body": body,
        "attention": attention,
        "linear_attention": linear,
        "total": body + attention + linear,
    }


def optimizer_state_bytes_per_param(optimizer: str, precision: str) -> float:
    """Bytes per parameter held by the optimiser (excluding weights/grads)."""
    key = optimizer.lower()
    weight_bytes = bytes_for_precision(precision)
    if key in {"adamw", "adam", "adamw_fused"}:
        # fp32 master copy + fp32 first moment + fp32 second moment
        return 4.0 + 4.0 + 4.0
    if key in {"adamw8bit", "adam8bit", "adamw_bnb_8bit"}:
        # fp32 master copy + two 8-bit moments
        return 4.0 + 1.0 + 1.0
    if key in {"sgd", "sgd_momentum"}:
        return 4.0 if key == "sgd_momentum" else 0.0
    if key in {"adafactor"}:
        # factored second moment: negligible per-parameter state
        return 4.0
    raise ValueError(f"unknown optimizer {optimizer!r}")


def activation_bytes(
    config: ModelConfig,
    *,
    micro_batch_tokens: int,
    precision: str,
    checkpointing: str = "full",
) -> float:
    """Estimate activation memory (bytes) for one micro-batch.

    ``checkpointing`` is one of ``none`` (store everything), ``full``
    (recompute every transformer block) or ``selective`` (checkpoint the MLP
    only).
    """
    elem = bytes_for_precision(precision)
    per_layer_attn = elem * (config.q_dim + 2 * config.kv_dim + config.attn_out_dim)
    per_layer_mlp = elem * 3 * config.intermediate_size
    n_layers = config.num_hidden_layers

    if checkpointing == "none":
        per_token = n_layers * (per_layer_attn + per_layer_mlp)
    elif checkpointing == "selective":
        per_token = n_layers * per_layer_attn + elem * config.hidden_size
    elif checkpointing == "full":
        # Only the block inputs are kept per token, plus the transient peak of
        # recomputing a single block during backward.
        stored_per_token = n_layers * elem * config.hidden_size
        transient_one_block = micro_batch_tokens * (per_layer_attn + per_layer_mlp)
        return micro_batch_tokens * stored_per_token + transient_one_block
    else:
        raise ValueError(f"unknown checkpointing mode {checkpointing!r}")
    return per_token * micro_batch_tokens


def estimate_training(
    config: ModelConfig,
    *,
    tokens: float,
    sequence_length: int = 4096,
    global_batch_tokens: int = 1_048_576,
    micro_batch_tokens: int = 8192,
    precision: str = "bf16",
    num_gpus: int = 1,
    hardware: str = "mi210",
    mfu: float = 0.35,
    parallel_efficiency: float = 1.0,
    optimizer: str = "adamw",
    checkpointing: str = "full",
    num_checkpoints: int = 3,
    dataset_bytes_per_token: float = 2.0,
) -> TrainEstimate:
    """Estimate the cost of a pretraining run.

    Parameters
    ----------
    tokens:
        Number of training tokens (the *actual* budget, not a law-derived one).
    global_batch_tokens:
        Batch size measured in tokens per optimiser step (not sequences).
    micro_batch_tokens:
        Tokens per forward/backward micro-step (per GPU).
    mfu:
        Model FLOPs utilisation, i.e. achieved fraction of the peak matrix
        throughput.  0.30-0.45 is realistic for well-optimised small-model
        training on CDNA2.
    parallel_efficiency:
        Fraction of ideal scaling retained when using ``num_gpus`` GPUs.
    """
    config.validate()
    profile = get_profile(hardware)
    notes: list[str] = []

    breakdown = count_parameters(config)
    n_body = non_embedding_parameters(config)

    flops = flops_per_token(config, sequence_length)
    # Training = forward + backward (2x forward) -> 3x forward.
    flops_per_token_train = 3.0 * flops["total"]
    flops_total = flops_per_token_train * tokens

    peak = profile.bf16_tflops if precision.lower() in {"bf16", "bfloat16"} else profile.fp32_tflops
    if precision.lower() in {"int8", "int4"}:
        peak = profile.int8_tops
    tokens_per_second_per_gpu = peak * 1e12 * mfu / max(flops_per_token_train, 1.0)
    tokens_per_second_total = tokens_per_second_per_gpu * num_gpus * parallel_efficiency

    gpu_seconds = tokens / max(tokens_per_second_total, 1e-9)
    gpu_hours = gpu_seconds / 3600.0
    walltime_hours = gpu_hours / max(num_gpus, 1)

    # ---- memory ---------------------------------------------------------- #
    weight_bytes = breakdown.total * bytes_for_precision(precision)
    grad_bytes = breakdown.total * bytes_for_precision(precision)
    opt_bytes = breakdown.total * optimizer_state_bytes_per_param(optimizer, precision)
    act_bytes = activation_bytes(
        config,
        micro_batch_tokens=micro_batch_tokens,
        precision=precision,
        checkpointing=checkpointing,
    )
    kv_bytes = kv_cache_bytes(config, context_length=sequence_length, precision=precision)
    overhead = 0.06 * (weight_bytes + grad_bytes + opt_bytes + act_bytes)
    gib = 1024**3
    memory = MemoryBreakdown(
        weights=weight_bytes / gib,
        gradients=grad_bytes / gib,
        optimizer=opt_bytes / gib,
        activations=act_bytes / gib,
        kv_cache=kv_bytes / gib,
        overhead=overhead / gib,
    )

    # ---- storage --------------------------------------------------------- #
    dataset_gib = tokens * dataset_bytes_per_token / gib
    checkpoint_gib = num_checkpoints * (weight_bytes + grad_bytes + opt_bytes) / gib
    storage = {
        "tokenized_dataset_gib": dataset_gib,
        "checkpoints_gib": checkpoint_gib,
        "total_gib": dataset_gib + checkpoint_gib,
    }

    if flops["attention"] > 0.5 * flops["body"]:
        notes.append(
            "The quadratic attention term dominates at this sequence length: the "
            "6*N*D shortcut would understate the cost by "
            f"{(flops['total'] / max(flops['body'], 1.0) - 1) * 100:.0f} %."
        )
    if flops["linear_attention"] > 0.5 * flops["body"]:
        notes.append(
            "The linear-attention recurrence term dominates; the DELTA_RULE_MATMULS "
            "constant is an analytical approximation and must be validated by a "
            "micro-benchmark before being trusted for planning."
        )
    if memory.total > profile.vram_gib:
        notes.append(
            f"Estimated peak memory {memory.total:.1f} GiB exceeds the "
            f"{profile.vram_gib:.0f} GiB of {profile.name}: reduce micro-batch, "
            "enable checkpointing or shard with FSDP/ZeRO-3."
        )
    if num_gpus > 2:
        notes.append(
            "Multi-node scaling on Yuca is UNVERIFIED: the interconnect between "
            "GPU nodes has never been measured. Treat the wall-clock figure as "
            "an optimistic bound until a bandwidth test is run."
        )

    return TrainEstimate(
        model_name=config.name,
        params_total=breakdown.total,
        params_non_embedding=n_body,
        tokens=tokens,
        sequence_length=sequence_length,
        global_batch_tokens=global_batch_tokens,
        micro_batch_tokens=micro_batch_tokens,
        precision=precision,
        num_gpus=num_gpus,
        mfu=mfu,
        parallel_efficiency=parallel_efficiency,
        flops_per_token=flops_per_token_train,
        flops_total=flops_total,
        tokens_per_second_per_gpu=tokens_per_second_per_gpu,
        tokens_per_second_total=tokens_per_second_total,
        gpu_hours=gpu_hours,
        walltime_hours=walltime_hours,
        memory=memory,
        storage=storage,
        notes=notes,
    )


# --------------------------------------------------------------------------- #
# Inference estimate
# --------------------------------------------------------------------------- #


def kv_cache_bytes(
    config: ModelConfig,
    *,
    context_length: int,
    precision: str = "bf16",
    batch_size: int = 1,
) -> int:
    """Bytes of KV cache for ``batch_size`` sequences of ``context_length``."""
    elem = bytes_for_precision(precision)
    n_full = config.n_full_attention_layers
    per_token = 2 * n_full * config.kv_dim * elem
    return per_token * context_length * batch_size


def linear_state_bytes(config: ModelConfig, *, batch_size: int = 1) -> int:
    """Bytes of recurrent state held by the linear-attention layers.

    Each gated delta-rule layer keeps, per sequence, a matrix of shape
    ``(num_key_heads * value_head_dim) x num_key_heads`` plus the conv state.
    """
    if config.n_linear_attention_layers == 0:
        return 0
    per_layer = config.linear_num_key_heads * config.linear_value_head_dim * 4
    conv = config.linear_conv_kernel_dim * (2 * config.linear_key_dim + config.linear_value_dim)
    return batch_size * config.n_linear_attention_layers * (per_layer + conv)


def estimate_inference(
    config: ModelConfig,
    *,
    hardware: str = "mi210",
    precision: str = "bf16",
    context_length: int = 4096,
    batch_size: int = 1,
    achievable_fraction: float = 0.65,
    mfu: float = 0.35,
) -> dict[str, Any]:
    """Roofline estimate for decode and prefill.

    ``achievable_fraction`` is the share of peak memory bandwidth that a real
    decoder reaches.  0.6-0.8 is typical for small models where per-token
    kernel launch overhead is not amortised.
    """
    config.validate()
    profile = get_profile(hardware)
    elem = bytes_for_precision(precision)

    weights_bytes = count_parameters(config).total * elem
    kv_bytes = kv_cache_bytes(
        config, context_length=context_length, precision=precision, batch_size=batch_size
    )
    state_bytes = linear_state_bytes(config, batch_size=batch_size)

    # Bytes that must be moved from HBM for each generated token.
    bytes_per_token = weights_bytes + kv_bytes / max(context_length, 1) + state_bytes

    bandwidth_bytes_per_s = profile.memory_bandwidth_gb_s * 1e9
    roofline_tok_s = bandwidth_bytes_per_s / max(bytes_per_token, 1.0)
    decode_tok_s = roofline_tok_s * achievable_fraction

    # Compute-bound limit for decode (rarely binding for small models).
    flops = flops_per_token(config, 1)
    peak = profile.bf16_tflops if precision.lower() in {"bf16", "bfloat16"} else profile.fp32_tflops
    compute_bound_tok_s = peak * 1e12 * mfu / max(flops["total"], 1.0)
    decode_tok_s = min(decode_tok_s, compute_bound_tok_s)

    # Prefill is compute bound: FLOPs per prefill token grow with context.
    prefill_flops = flops_per_token(config, context_length)["total"]
    prefill_tok_s = peak * 1e12 * mfu / max(prefill_flops, 1.0)

    return {
        "model": config.name,
        "hardware": profile.name,
        "precision": precision,
        "batch_size": batch_size,
        "context_length": context_length,
        "weights_gib": weights_bytes / 1024**3,
        "kv_cache_gib": kv_bytes / 1024**3,
        "linear_state_mib": state_bytes / 1024**2,
        "bytes_read_per_token": bytes_per_token,
        "decode_roofline_tok_s": roofline_tok_s,
        "decode_estimated_tok_s": decode_tok_s,
        "decode_compute_bound_tok_s": compute_bound_tok_s,
        "prefill_estimated_tok_s": prefill_tok_s,
        "achieved_fraction": achievable_fraction,
    }


def speculative_speedup(acceptance_rate: float, draft_length: int = 1) -> float:
    """Expected speed-up of speculative decoding.

    With acceptance probability ``a`` and draft length ``gamma`` the expected
    number of committed tokens per iteration is ``(1 - a**gamma) / (1 - a)``
    and the expected cost is ``1 + gamma`` target evaluations.  The classic
    approximation used in the literature is ``(1 - a) + a * gamma``.
    """
    if not 0.0 <= acceptance_rate <= 1.0:
        raise ValueError("acceptance_rate must be in [0, 1]")
    if draft_length < 1:
        raise ValueError("draft_length must be >= 1")
    return (1.0 - acceptance_rate) + acceptance_rate * draft_length


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #


def _model_from_config_file(path: str) -> ModelConfig:
    payload = load_config_file(path)
    model_section = payload.get("model", {})
    params = dict(model_section.get("params", {}))
    params.setdefault("name", model_section.get("name", "unnamed"))
    for key in ("layer_types",):
        if key in params and params[key] is not None:
            params[key] = tuple(params[key])
    if "metadata" in params and params["metadata"] is None:
        params.pop("metadata")
    return ModelConfig.from_dict(params)


def _fmt(value: float, digits: int = 2) -> str:
    if value >= 1e6:
        return f"{value / 1e6:.2f}M"
    if value >= 1e3:
        return f"{value / 1e3:.2f}K"
    return f"{value:.{digits}f}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="neuron-estimate",
        description="Estimate parameters, compute, memory and storage for Neuron models.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    train = sub.add_parser("train", help="estimate a pretraining run")
    train.add_argument("--config", required=True, help="model config YAML")
    train.add_argument("--tokens", type=float, required=True)
    train.add_argument("--seq-len", type=int, default=4096)
    train.add_argument("--global-batch-tokens", type=int, default=1_048_576)
    train.add_argument("--micro-batch-tokens", type=int, default=8192)
    train.add_argument("--precision", default="bf16")
    train.add_argument("--gpus", type=int, default=1)
    train.add_argument("--hardware", default="mi210")
    train.add_argument("--mfu", type=float, default=0.35)
    train.add_argument("--parallel-efficiency", type=float, default=1.0)
    train.add_argument("--optimizer", default="adamw")
    train.add_argument("--checkpointing", default="full", choices=["none", "selective", "full"])
    train.add_argument("--checkpoints", type=int, default=3)
    train.add_argument("--json", action="store_true", help="emit JSON instead of a table")

    infer = sub.add_parser("inference", help="roofline estimate for decode/prefill")
    infer.add_argument("--config", required=True)
    infer.add_argument("--hardware", default="mi210")
    infer.add_argument("--precision", default="bf16")
    infer.add_argument("--context", type=int, default=4096)
    infer.add_argument("--batch-size", type=int, default=1)
    infer.add_argument("--achievable-fraction", type=float, default=0.65)
    infer.add_argument("--json", action="store_true")

    count = sub.add_parser("count", help="count parameters of a model config")
    count.add_argument("--config", required=True)
    count.add_argument("--json", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "count":
        config = _model_from_config_file(args.config)
        breakdown = count_parameters(config)
        if args.json:
            print(json.dumps(breakdown.as_dict(), indent=2))
        else:
            print(f"model: {config.name} ({config.architecture})")
            for key, value in breakdown.as_dict().items():
                print(f"  {key:<18} {value:>14,}")
        return 0

    if args.command == "train":
        config = _model_from_config_file(args.config)
        estimate = estimate_training(
            config,
            tokens=args.tokens,
            sequence_length=args.seq_len,
            global_batch_tokens=args.global_batch_tokens,
            micro_batch_tokens=args.micro_batch_tokens,
            precision=args.precision,
            num_gpus=args.gpus,
            hardware=args.hardware,
            mfu=args.mfu,
            parallel_efficiency=args.parallel_efficiency,
            optimizer=args.optimizer,
            checkpointing=args.checkpointing,
            num_checkpoints=args.checkpoints,
        )
        if args.json:
            print(json.dumps(estimate.as_dict(), indent=2))
            return 0
        memory = estimate.memory
        print(f"=== training estimate: {estimate.model_name} ===")
        print(
            f"parameters        : {estimate.params_total:,} total "
            f"({estimate.params_non_embedding:,} non-embedding)"
        )
        print(f"tokens            : {estimate.tokens:,.0f}")
        print(f"FLOPs/token (fwd+bwd): {_fmt(estimate.flops_per_token)}")
        print(f"FLOPs total       : {_fmt(estimate.flops_total)}")
        print(
            f"throughput/GPU    : {estimate.tokens_per_second_per_gpu:,.0f} tok/s "
            f"(mfu={estimate.mfu})"
        )
        print(f"throughput total  : {estimate.tokens_per_second_total:,.0f} tok/s")
        print(f"GPU-hours         : {estimate.gpu_hours:,.1f}")
        print(f"wall-clock        : {estimate.walltime_hours:,.1f} h on {estimate.num_gpus} GPU")
        print("memory per GPU (GiB):")
        for key in (
            "weights",
            "gradients",
            "optimizer",
            "activations",
            "kv_cache",
            "overhead",
            "total",
        ):
            print(f"  {key:<12} {getattr(memory, key):>10.2f}")
        print("storage (GiB):")
        for key, value in estimate.storage.items():
            print(f"  {key:<24} {value:>12.1f}")
        for note in estimate.notes:
            print(f"NOTE: {note}")
        return 0

    if args.command == "inference":
        config = _model_from_config_file(args.config)
        result = estimate_inference(
            config,
            hardware=args.hardware,
            precision=args.precision,
            context_length=args.context,
            batch_size=args.batch_size,
            achievable_fraction=args.achievable_fraction,
        )
        if args.json:
            print(json.dumps(result, indent=2))
            return 0
        print(f"=== inference estimate: {result['model']} on {result['hardware']} ===")
        print(f"precision         : {result['precision']}   batch: {result['batch_size']}")
        print(f"context            : {result['context_length']:,} tokens")
        print(f"weights            : {result['weights_gib']:.3f} GiB")
        print(f"KV cache           : {result['kv_cache_gib']:.3f} GiB")
        print(f"linear state       : {result['linear_state_mib']:.2f} MiB")
        print(f"bytes read / token : {result['bytes_read_per_token']:,.0f}")
        print(f"decode roofline    : {result['decode_roofline_tok_s']:,.1f} tok/s")
        print(f"decode estimate    : {result['decode_estimated_tok_s']:,.1f} tok/s")
        print(f"prefill estimate   : {result['prefill_estimated_tok_s']:,.1f} tok/s")
        return 0

    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
