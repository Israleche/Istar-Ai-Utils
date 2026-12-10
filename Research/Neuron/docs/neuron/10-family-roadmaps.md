# 10 — Family roadmaps

All costs are ANALYTICAL (25% MFU assumption); all “trained/ready” statuses are
currently `NOT_STARTED`. A row marked *blocked* is waiting on a decision, not on
compute.

## Neuron Nano 1 (priority)

| Stage | Deliverable | Budget | Status |
|---|---|---|---|
| Phase A | Environment + numerical correctness (CPU) | <1 h | READY (run next) |
| Phase B | MI210 microbenchmarks (B1–B6) | 2 h, 1 GPU, needs authorisation | BLOCKED (permission) |
| Phase C | Tiny runs C1–C4 (10–50M) | 4 GPU-h | BLOCKED (after B) |
| Phase D1 | 305M pretrain, 30B tokens | ~17 GPU-days | BLOCKED |
| Phase D4 | NoPE ablation | 5 GPU-h | BLOCKED |
| Phase F | SFT + APO on D1 | 2–4 GPU-days | BLOCKED |
| Phase G | GGUF + llama.cpp HIP; MTP head | 1–2 GPU-days | BLOCKED |
| Phase H | Eval + release artefacts | 2 days | BLOCKED |

**Finish line:** `≥500 tok/s` batch-1 ≤2K BF16 fused runtime (or the measured
best with the protocol filled in), instruction-following on IFEval-class tasks,
contamination-checked benchmarks, Spanish-aware eval.

## Neuron Spark 1

| Stage | Deliverable | Budget |
|---|---|---:|
| Prototype | 1.1B / 20B tokens, WSD | ~34 GPU-days |
| Release | 1.1B / 100B tokens | ~170 GPU-days (42 days on 4 GPU) |
| Tokenizer | 64K BPE trained on the mixture | CPU weeks |
| Alignment | SFT + preference on top | weeks |

**Finish line:** ≥130 tok/s batch-1 BF16; MMLU-Pro ≥ Qwen3-1.7B-class (external
anchor, not a promise); strong Spanish slice; 64K tokenizer.

## Neuron 1 (generalist, 3B)

Feasibility: **not trainable with current quota** (ADR-008: ~347 days on 4 GPU at
300B tokens). Options: (a) multi-window allocation, (b) distil from a larger open
Apache-2.0 model, (c) deprioritise. Config `configs/models/neuron.yaml` exists as
a target; no training claim is made.

## Neuron Atlas 1 (8–32B)

Architecture target only. Requires ≥256 GPUs for any serious run (roughly
10³–10⁴ GPU-days) or a partnership/foundation-model consortium. Intermediate
deliverable: **distilled 8B** (if legal) or **fine-tune of an open 8–32B model
with a Neuron-branded instruction stack**. MoE is the right shape at this size —
but only after Phase E measurements.

## Neuron Apex 1 (flagship)

Not viable locally, now or this year. Requires multi-node, funding, and probably
a consortium. Do not schedule; record target architecture and revisit on hardware
or funding events.

## Cross-family dependencies

```
Nano ──► Spark (tokenizer frozen, pipeline proven, ablation recipe transferred)
Spark ──► Neuron (distillation protocol, FSDP validated, data mix v2)
Neuron ──► Atlas (MoE measurements, bigger corpus rights)
Apex ──► (external compute)
```

## What we will not do

- No “we trained Apex” claims of any kind.
- No parallel training of all five sizes with our quota.
- No benchmark number before Phase H's contamination gate passes.
