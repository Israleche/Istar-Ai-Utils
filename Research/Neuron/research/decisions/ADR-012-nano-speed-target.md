# ADR-012 — Neuron Nano speed target

- **Status:** ACCEPTED
- **Date:** 2026-11-11
- **Evidence:** ANALYTICAL (roofline) + EXTERNAL (own 2-GPU decode measurement)

## Context

The aspiration is 500 tokens/s for Neuron Nano on "appropriate hardware". An
aspiration without a physical bound is marketing. This ADR states the bound, the
conditions under which the number is reachable, and the number we will actually
report.

## The bound

Decode at batch 1 reads all weights once per token:

    tok/s ≤ HBM_bandwidth / weight_bytes

MI210: ~1.3 TB/s, 64 GiB (`acarus39`).

| Precision | Weights (305M) | Memory floor | Ceiling |
|---|---:|---:|---:|
| BF16 | 0.60 GB | 0.46 ms | 2167 tok/s |
| INT8 | 0.30 GB | 0.23 ms | 4333 tok/s |
| INT4-g128 | 0.17 GB | 0.13 ms | 7700 tok/s |

A ceiling is not a result. Real per-token time is

    t ≈ max(memory, compute) + kernel_launch_overhead

Nano needs ~180–200 kernel launches per token. At 4 µs each that is 0.75 ms,
which combined with the 0.46 ms memory floor gives **≈1.2 ms → ≈830 tok/s** in
the best case. A PyTorch eager loop pays 3–5 ms per token → **200–350 tok/s**.

## Notes on the estimator's defaults

Numerical note (2026-11-12): the estimator CLI reports **~1389 tok/s** for Nano
BF16 at 2K context with its `--achievable-fraction 0.65` default, because it does
not model kernel-launch overhead. The launch-inclusive bound here is **≈830**.
Neither figure is a measurement; Phase B2 replaces the constant with a measured
launch cost. Do not quote either as a result.

## Conditions required to reach 500 tok/s (2.0 ms/token)

1. 305M parameters, BF16 (or INT8 with a fused dequant path), resident on one GPU.
2. Graph capture / replay so Python is not executed per token.
3. Fused operations: RMSNorm+residual, RoPE inside attention, SwiGLU, lm_head+sampling.
4. Batch 1, context ≤2048, greedy/top-k sampling.
5. llama.cpp-style graph runtime (ADR-010).
6. Optionally MTP depth 1, which reduces the number of sequential steps.

Failure of any one of 1–5 makes 500 tok/s unreachable regardless of model quality.

## Decision

1. The target is written as: **"≥500 tok/s, batch 1, ≤2K context, BF16, fused
   runtime, MI210"**. Never as "the model does 500 tok/s".
2. **Three numbers are always reported together**: PyTorch eager (reference),
   fused runtime without speculation, fused runtime with MTP.
3. Aggregate throughput (batch >1, concurrent users) is a *different metric* and
   is never used to justify the phrase "500 tok/s".
4. If the fused runtime cannot be built for gfx90a, the claim is withdrawn and
   the roadmap says so.
5. Spark (1.1B) targets **≥130 tok/s** (BF16 ceiling 590, expect ~25% of ceiling),
   and does not inherit Nano's target.

## Justification

The arithmetic shows the number is physically possible and that the binding
constraint is software overhead, not the memory system. Stating both the physical
ceiling and the realistic result prevents the project from either overclaiming or
giving up on a reachable target.

## Risks

- Kernel-launch cost on ROCm may exceed the 4 µs assumption (HIP launch overhead
  is historically higher than CUDA's) → Phase B measures it directly.
- A 305M model may be too weak to be useful even at 500 tok/s → ADR-008's exit
  criterion decides.

## Consequences

- `scripts/benchmarks/` must implement the three-number protocol.
- Any future marketing text quotes the full qualified sentence, not the number.

## Reconsideration triggers

1. Measured launch overhead >10 µs → target revised downward with the arithmetic.
2. MTP acceptance ≥0.8 → the effective rate can exceed 500 tok/s and the target
   moves to the next bottleneck.
