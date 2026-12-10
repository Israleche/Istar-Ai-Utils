# ADR-003 — Attention implementation and kernels

- **Status:** ACCEPTED
- **Date:** 2026-11-11
- **Evidence:** EXTERNAL (SmolLM3 ablation, Kimi, ROCm docs) + ANALYTICAL

## Context

The attention kernel is where correctness, speed and ROCm portability collide.
PyTorch's `scaled_dot_product_attention` dispatches to a fused backend when one
is available; on ROCm the available path differs from CUDA and has changed
across releases.

## Alternatives

| Option | Correctness | Speed on gfx90a | Portability | Notes |
|---|---|---|---|---|
| Manual `matmul` + `softmax` | reference | slow, materialises L×L | universal | our fallback and test oracle |
| `F.scaled_dot_product_attention` | high | fused where available | good | **default** |
| FlashAttention (Dao-AILab) ROCm fork | high | good on CDNA2 | fork required | extra build dependency |
| `flash-linear-attention` Triton kernels (GDN/KDA) | medium | unvalidated by us | Triton-on-ROCm | only for the hybrid branch |
| AITER fused attention | high | tuned for CDNA3/4 | ⚠️ gfx90a not the target | rejected for now |

## Evidence

- SmolLM3's ablation at 3B/100B tokens shows **GQA matches MHA quality while
  cutting KV cache** (`smollm3-card`), so the grouping is free. This is what
  justifies G=4 at Nano and Spark.
- `flash-linear-attention` ships Gated DeltaNet and KDA kernels
  (`flash-linear-attention`), and Kimi open-sourced the KDA kernel — but neither
  publishes gfx90a validation. Triton's ROCm backend is functional; per-op
  performance varies.
- AITER's kernels target CDNA3/CDNA4 (`aiter`). MI210 is CDNA2. Mentioning AMD
  in a README is not support.

## Decision

1. **Default: `F.scaled_dot_product_attention`** with an explicit manual
   implementation kept as the numerical reference and unit-test oracle.
2. **GQA with `num_key_value_heads=4`** at Nano (16 Q heads, head_dim 64) and
   Spark/Neuron (16 Q heads, head_dim 128 → 4 KV heads).
3. **QK-norm enabled** at all sizes (cheap, stabilises bf16 and higher LR).
4. **`attn_output_gate` supported but off by default**: it costs
   `2·H·q_dim` parameters and only pays off in the hybrid recipe where Qwen uses
   it. Enabled in `neuron-nano-hybrid.yaml` only.
5. **GDN/KDA kernels enter only via Phase B measurement.** If the Triton kernel
   is not within 20% of the dense attention path on gfx90a, the hybrid branch is
   closed regardless of its loss.

## Justification

SDPA gives us a correct, maintained, portable kernel today and keeps the
dependency surface at zero beyond torch. Every exotic option trades that away for
a speed claim measured on someone else's GPU.

## Risks

- SDPA's ROCm backend selection can silently change between torch builds →
  record the torch version in every benchmark, and add a numerical equivalence
  test (already in `tests/integration/test_param_count_matches_torch.py`'s
  sibling attention tests).
- Long-context performance of SDPA on gfx90a is unmeasured → Phase B includes a
  4K/8K/16K sweep.

## Consequences

- No CUDA-specific build steps anywhere in the repo.
- The hybrid experiment costs one flag (`layer_types`) plus a kernel check.

## Reconsideration triggers

1. SDPA on our torch build falls back to the math path (visible in profiler) →
   adopt the FlashAttention ROCm fork.
2. Phase B shows GDN kernels competitive → hybrid branch proceeds.
