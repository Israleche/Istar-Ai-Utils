# ADR-008 — Model scaling per family

- **Status:** ACCEPTED
- **Date:** 2026-11-11
- **Evidence:** ANALYTICAL (FLOPs model) + EXTERNAL (published size/quality anchors)

## Context

Five families, one cluster of 4 MI210 with a 7-day job limit. The sizes must be
chosen so that each family is *trainable*, not merely runnable, and so that the
small ones are not starved of tokens.

## Method

`C = 6·N·D` FLOPs; MI210 = 181 TFLOPS bf16 peak; assume **25% MFU** (45 TFLOPS
effective) for a small dense model with bf16 and no FP8 — this is an assumption,
not a measurement, and it is the single largest source of error in the table.
The estimator is the authority: `python -m istar_neuron.resources.estimator train`.
Numerical note: the raw 6ND shortcut gives 14 GPU-days for Nano-base; the
estimator adds the attention term (s=2048) and yields 410 GPU-hours ≈ **17
GPU-days**. The table uses the shortcut; both are ANALYTICAL and both are
replaced by Phase-B measurement.

## Sizes and budgets

| Family | Params | Tokens | FLOPs | GPU-days @45 TF | Days on 4 GPU | Verdict |
|---|---:|---:|---:|---:|---:|---|
| Nano (base) | 305M | 30B | 5.5e19 | 14 | 3.5 | **do it** |
| Nano (full recipe) | 305M | 100B | 1.8e20 | 46 | 11.6 | planned Phase D |
| Spark (prototype) | 1.1B | 20B | 1.3e20 | 34 | 8.5 | stack validation |
| Spark (release) | 1.1B | 100B | 6.6e20 | 170 | 42 | needs multiple windows |
| Neuron | 3B | 300B | 5.4e21 | 1389 | 347 | not with current quota |
| Atlas | 8B | 1T | 4.8e22 | 12345 | 3086 | external compute required |
| Apex | 32B | 3T | 5.8e23 | 148148 | 37037 | not in this decade locally |

A "Window" is one 7-day allocation. The quota allows 4 concurrent GPUs, so
`days on 4 GPU` is the real calendar cost, ignoring queueing.

## Decision

1. **Nano = 305M dense** (24 layers, H=1024, 16 Q/4 KV, head_dim 64, inter 2816,
   V=32768 tied). Config: `configs/models/neuron-nano.yaml`.
2. **Spark = 1.1B dense** (24 layers, H=1536, 16 Q/4 KV, head_dim 128, inter 4096,
   V=65536 later). Prototype first at 20B tokens.
3. **Neuron = 3B dense** (28 layers, H=2048, 16 Q/4 KV, head_dim 128, inter 5632).
   Config exists; **training is out of scope** under the current quota — it is a
   target for a future allocation or a distillation-from-a-larger-model path.
4. **Atlas and Apex are architecture targets only.** No pretraining plan is
   claimed. Their roadmaps describe what would be required (hardware, funding,
   collaboration) rather than pretending feasibility.
5. **Exit criterion for Nano:** if the 305M model at 100B tokens cannot follow
   simple instructions at an acceptable rate on our own harness, the product moves
   to Spark and Nano becomes a latency demonstrator.

## Justification

The 300M point is the largest model we can train *well* (multiple restarts,
ablations, a real data budget) within one quota window. Training a 3B model on
4 GPUs would consume the entire project budget for a single run with no room for
ablations — the worst possible use of scarce compute.

## Risks

- MFU assumption: if the real number is 15%, all figures inflate by 1.7×.
  Phase B measures actual tokens/s on a tiny model and replaces this constant.
- Checkpoint/resume overhead over 7-day windows is unmeasured.

## Consequences

- Every roadmap is written in "windows", not in vague phases.
- The estimator CLI is the single source for these numbers; no table is edited by
  hand.

## Reconsideration triggers

1. Measured MFU differs from 25% by more than 30% → recompute all roadmaps.
2. Access to ≥32 GPUs → revisit Neuron.
