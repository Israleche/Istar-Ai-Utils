# 06 — Inference: roofline, kernels, quantization, speculative decoding

All numbers in this note are **ANALYTICAL** unless marked otherwise. The
calculator that produces them is `src/istar_neuron/inference/roofline.py` and
`src/istar_neuron/resources/estimator.py`; anyone can re-run them.

## 1. The bound that matters

Decode of one sequence at batch 1 must read every weight once per token:

    t_token ≥ bytes_of_weights / HBM_bandwidth
    tok/s ≤ HBM_bandwidth / bytes_of_weights

MI210: 64 GiB HBM2e, **~1.3 TB/s** (measured, `docs/39-hardware-actual.md`),
181 TFLOPS BF16. It is a bandwidth machine; FLOPs are never the limit at these
model sizes.

| Model | BF16 weights | Roof (tok/s) | INT8 (0.5×) | INT4-g128 (~0.56 B/param) |
|---|---:|---:|---:|---:|
| 300M (Nano) | 0.60 GB | 2167 | 4333 | 7700 |
| 1.1B (Spark) | 2.20 GB | 590 | 1180 | 2100 |
| 3B (Neuron) | 6.00 GB | 217 | 433 | 770 |

**A theoretical roof is not a benchmark.** Real decode adds: kernel launch
overhead, the lm_head over a 32K vocabulary (a 32768×1024 matmul = 67 MFLOP and
67 MB of reads if untied), sampling, KV-cache reads, and framework Python.

## 2. Why Nano at 300M is launch-bound, not bandwidth-bound

Kernel count per token for a 24-layer dense model with separate ops:
~6–8 launches per layer (qkv, rope, attention, o_proj, 2–3 FFN matmuls, norms)
plus head and sampling ⇒ **~180–200 launches**. At ~4 µs per launch (conservative
for HIP on this stack) that is 0.7–0.8 ms of pure overhead.

    t_token ≈ max(mem_time, compute_time) + kernel_overhead
    0.46 ms (0.6 GB @1.3 TB/s) + 0.75 ms ≈ 1.2 ms  →  ~830 tok/s

With a non-fused PyTorch eager loop the overhead grows to 3–5 ms per token and
throughput collapses to 200–330 tok/s. **This is the whole story of small-model
speed**: the number is set by the runtime's launch and Python overhead, not by
the GPU's bandwidth. It also matches the only measured data point we have: a
54.48 tok/s single-GPU decode on a *much larger* model in the ACARUS bake-off
(`docs/21-experimento-multi-gpu.md`, job 2111540), where 2 GPUs gave only +2.2%
because the bottleneck was per-token synchronisation, not compute.

## 3. What 500 tok/s requires (the honest answer)

500 tok/s = 2.0 ms per token, of which the memory floor at BF16 is 0.46 ms.
So **1.54 ms of everything else**, i.e. ~250 kernel launches at 4 µs or ~150 at
10 µs. Conditions, all necessary:

1. weights in BF16 (or INT8 with a good dequant path) and resident on one GPU;
2. a **captured/replayed graph** (HIP graphs / CUDA-graph equivalent) so Python
   does not run per token;
3. fused operators: RMSNorm+residual, RoPE in the attention kernel,
   SwiGLU fused, lm_head fused with sampling;
4. batch 1, short context (≤2K), greedy or top-k sampling;
5. a runtime that does not re-plan per token (llama.cpp-style `ggml` graph, or
   vLLM with CUDA graphs and a small max-num-seqs).

With speculative decoding (MTP depth 1, acceptance α≈0.8) the effective rate can
be multiplied by up to `1/(1−α²) ≈ 2.8×`, but only if verification is batched —
which is exactly what makes it attractive: fewer sequential steps, so fewer
launch-overhead payments.

**Verdict:** 500 tok/s at 300M BF16 batch-1 is physically possible on MI210 and
is reached only by an optimised runtime. With PyTorch eager it will be 200–350.
Both numbers must be reported; the second is what a naive benchmark would show.
This is why ADR-012 states the target as "≥500 tok/s with a fused runtime at
batch 1", never as "the model does 500 tok/s".

## 4. Quantization

| Scheme | Bits/weight (effective) | Quality at 300M | ROCm path |
|---|---|---|---|
| BF16 | 16 | reference | native |
| FP8 | 8 | not supported on MI210 (CDNA2) | **not available** |
| INT8 per-channel | 8 | near-lossless, standard | llama.cpp Q8_0, torch.ao |
| INT4 group-128 (Q4_K_M-like) | ~4.5 | usable, measurable degradation | llama.cpp Q4_K_M |
| Ternary (BitNet) | 1.58 | requires from-scratch training | no optimised gfx90a GEMM ⚠️ |

Group quantization overhead is real: with group size 128 and fp16 scales/zeros,
effective size is `4 + 32/128 ≈ 4.25` bits/weight, ~0.53 bytes/param. Always
report the effective number.

**Policy:** ship BF16 as the reference, INT8/INT4 as serving variants, and publish
the accuracy delta on our own eval harness — never the vendor's.

## 5. Speculative decoding

Accepted tokens for block size γ at per-token acceptance α:

    E[accepted] = (1 − α^(γ+1)) / (1 − α)

| α | γ=1 | γ=2 | γ=3 | γ=4 |
|---:|---:|---:|---:|---:|
| 0.6 | 1.60 | 1.96 | 2.18 | 2.31 |
| 0.7 | 1.70 | 2.19 | 2.53 | 2.77 |
| 0.8 | 1.80 | 2.44 | 2.95 | 3.36 |
| 0.9 | 1.90 | 2.71 | 3.44 | 4.10 |

Evidence for the draft methods (EXTERNAL):

- **MTP (DeepSeek-V3, D=1)**: second-token acceptance 85–90%, **1.8× tokens/s**
  single stream. Cost: one extra block (+3.7% params at Nano size).
- **EAGLE-3** (arXiv 2503.01840): up to 6.5× on some workloads, ≈1.4× over
  EAGLE-2, 1.38× throughput at batch 64; supported in vLLM/SGLang/TensorRT-LLM
  and on **AMD ROCm**; acceptance decays gracefully with depth.
- **Medusa**: multiple heads, simpler than EAGLE, weaker acceptance.
- **N-gram / lookahead**: free, helps only on repetitive text (code, edits).

**Decision for Nano:** MTP depth 1, trained *after* the base model. It needs no
extra model, no extra VRAM beyond one block, and its acceptance can be measured
with our own harness. EAGLE-3 is the fallback if MTP acceptance < 0.6 on our
data, because EAGLE-3 needs a separate draft model and a training pipeline we do
not have yet.

**Warning from `02-architectures.md`:** speculative decoding on linear-attention
models is reported as unsolved (MiniMax). Another reason the hybrid path is an
experiment, not the default.

## 6. Batching and TTFT

- Aggregate throughput ≠ user-visible speed. All Nano numbers are **batch 1,
  single stream**; all serving numbers state batch and concurrency.
- Prefill is compute-bound: for 1024 tokens at 300M, `2·N·T ≈ 6.1e11` FLOPs →
  at 30% MFU of 181 TFLOPS ≈ 11 ms. TTFT at 8K input ≈ 90 ms (ANALYTICAL).
- 2-GPU decode on this node gives ~+2% (measured). Tensor parallelism is not a
  speed lever here; it is a capacity lever for models that do not fit.

## 7. Benchmark protocol we must follow

Every reported number must state: GPU model and count, ROCm/HIP version,
runtime and version, precision, quantization, batch size, concurrency, input
length, output length, sampling parameters, warmup, and whether graphs were
captured. Without those fields the number is not comparable and must be
labelled `NOT_MEASURED`.
