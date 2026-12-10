# 08 — Cost model and feasibility

Formulas (`src/istar_neuron/resources/estimator.py`, runnable):

```
C(F-train)  = 6 · N (non-emb) · D   (plus attention term 12·L·d·s per layer-token)
memory      = weights + grads + optimizer states + activations
roof (dec)  = HBM_BW / weight_bytes ; t ≈ max(mem, flops) + launch_overhead
```

**All figures are ANALYTICAL unless marked otherwise.** The controlling
assumption is 25% MFU at Nano scale; Phase B1 replaces it with a measurement.

## 1. Training cost per family (45 TFLOPS effective)

| Family | Tokens | FLOPs | GPU-days | 4-GPU days | Memory driver |
|---|---:|---:|---:|---:|---|
| Nano base | 30B | 5.5e19 | 14 | 3.5 | trivially fits |
| Nano full | 100B | 1.8e20 | 46 | 11.6 | trivially fits |
| Spark prototype | 20B | 1.3e20 | 34 | 8.5 | fits one GPU (fp32, ~18 GB) |
| Spark release | 100B | 6.6e20 | 170 | 42 | fits one GPU (~18–22 GB) |
| Neuron | 300B | 5.4e21 | 1389 | 347 | ~45 GB/GPU (fp32, checkpointing) |
| Atlas | 1T | 4.8e22 | 12345 | 3086 | external compute required |

Sensitivity of Nano base: 15% MFU → 23 d; 25% → 17 d (incl. attention); 40% → 10.9 d. All are
affordable; the decision is insensitive to the assumption.

## 2. Peak VRAM (Nano, AdamW, fp32 params + autocast bf16)

| Component | Size |
|---|---:|
| fp32 params | 1.22 GB |
| fp32 grads | 1.22 GB |
| AdamW m + v (fp32) | 2.43 GB |
| activations (micro 8192 tokens, no ckpt) | ~1–2 GB |
| **total (ANALYTICAL)** | **≈6–7 GB / 64 GB** |

Spark (1.1B): ≈16–22 GB — fits on one GPU without sharding.
Neuron (3B): ≈42–48 GB — fits on one GPU only with gradient checkpointing;
DDP on 2 GPUs is the default.

## 3. Checkpoint and storage

Nano checkpoint (model+optimizer, safetensors/torch) ≈ 3.7–4.9 GB; two retained
copies plus RNG state; total run storage ≈ 15 GB — well under the 2 TB Lustre
quota. Dataset shards (30B uint16) ≈ 60 GB raw. Nothing in this project should
approach the quotas.

## 4. Inference (Nano, batch 1, 1.3 TB/s)

| Precision | Weights | Mem floor/token | Ceiling |
|---|---:|---:|---:|
| BF16 | 0.60 GB | 0.46 ms | 2167 tok/s |
| INT8 | 0.30 GB | 0.23 ms | 4333 tok/s |
| INT4-g128 (≈4.25 b/w + scales) | 0.17 GB | 0.13 ms | 7700 tok/s |

Real dispatch: launch overhead ≈0.75 ms/token (assumption; ~180–200 launches)
→ **≈830 tok/s best-case fused runtime, 200–350 from PyTorch eager**. (The
estimator CLI, which ignores launch overhead, reports ~1389 tok/s at its
default 0.65 achievable fraction — a third, optimistic analytic figure. Phase
B2 replaces all three with one measured number.) INT4 only shaves 0.13 ms from
the non-binding term; MTP (fewer sequential steps) is the bigger lever (up to
~2.8× at α=0.8).

Prefill (1024 tokens, 30% MFU): ≈11 ms → TTFT ≈ negligible vs decode, and
aggregate-throughput × concurrency is a different metric entirely.

## 5. What this model cannot answer

- Actual step time, actual tokens/s, actual memory during a real run.
- Actual collective bandwidth for 2/4-GPU runs.
- Whether attention at 8K/16K is still free on our torch build.

All four are set by Phase A–C. Until then, do not quote a number from this
document as a result.
