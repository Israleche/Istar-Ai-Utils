"""Inference-side analytical models.

The roofline model lives in :mod:`istar_neuron.resources.estimator`; this
module adds the inference-specific helpers that do not depend on a model
configuration: the speculative-decoding speed-up model and the
kernel-overhead floor for small models.
"""

from __future__ import annotations

from dataclasses import dataclass

from istar_neuron.resources.estimator import speculative_speedup


@dataclass
class DecodeBudget:
    """Per-token cost model for single-stream decoding."""

    layers: int
    hidden_size: int
    kv_dim: int
    full_attention_layers: int
    bytes_per_element: int = 2
    kernel_launch_overhead_us: float = 4.0

    def kernel_count(self) -> int:
        """Approximate number of GPU kernels launched per generated token.

        Each transformer block issues roughly: 4 projections, 1-2 normalisation
        kernels, 1 attention kernel, 3 MLP kernels and 2 residual adds - about
        12 kernels per block, plus the LM head.
        """
        return 12 * self.layers + 3

    def launch_overhead_seconds(self) -> float:
        """Time lost to kernel launches per generated token."""
        return self.kernel_count() * self.kernel_launch_overhead_us * 1e-6

    def max_tok_s_from_overhead(self) -> float:
        """Upper bound on tokens/s imposed purely by launch overhead."""
        overhead = self.launch_overhead_seconds()
        return 1.0 / overhead if overhead > 0 else float("inf")


def decode_cost_table(
    *,
    layers: int,
    hidden_size: int,
    kv_dim: int,
    full_attention_layers: int,
    weights_bytes: float,
    context_length: int,
    bytes_per_element: int = 2,
    bandwidth_gb_s: float = 1300.0,
) -> dict[str, float]:
    """Break the per-token decode cost into its components."""
    kv_bytes = 2 * full_attention_layers * kv_dim * bytes_per_element
    weights = weights_bytes
    kv_read = kv_bytes  # the whole cache is streamed once per generated token
    total = weights + kv_read
    bandwidth_bytes_s = bandwidth_gb_s * 1e9
    return {
        "weight_bytes": weights,
        "kv_bytes_per_token_step": kv_read,
        "total_bytes_per_token": total,
        "roofline_tok_s": bandwidth_bytes_s / total if total > 0 else float("inf"),
        "context_length": float(context_length),
    }


__all__ = ["DecodeBudget", "decode_cost_table", "speculative_speedup"]
