# 09 — Final technical decision

Status: **recommended architecture and construction method, with explicit
uncertainties**. Not a validated decision; validation comes from the experiment
plan (`11-experiments-and-validation.md`). Evidence levels per claim.

## Recommendation

> **Build Istar Neuron on a dense, modern GQA transformer (Phase 1 for Nano and
> Spark), trained first from scratch at 300M to validate the stack, then raised
> in quality by multi-teacher distillation into the same architecture, then
> aligned by SFT + APO. Keep a 3:1 linear-attention hybrid as a measured,
> abandonable branch — not as the default.**

## Decision components

| # | Decision | ADR | Level |
|---|---|---|---|
| 1 | Construction: A (from scratch) → E (multi-teacher distill) → C (SFT/APO); E8 staged | ADR-001 | ANALYTICAL/EXTERNAL |
| 2 | Backbone: dense GQA, QK-norm, SwiGLU, RMSNorm, tied embeddings at Nano | ADR-002, 003 | EXTERNAL/ANALYTICAL |
| 3 | Hybrid branch stays EXPERIMENTAL | ADR-002 | PROMISING |
| 4 | Vocabulary 32K (Nano) / 64K (Spark+) | ADR-007 | ANALYTICAL |
| 5 | Recipe: bf16, WSD, AdamW now / Muon experiment | ADR-005 | EXTERNAL |
| 6 | Data: DCLM/Edu/Nemotron-HQ/CulturaX es+en mix | ADR-006 | EXTERNAL |
| 7 | Inference: transformers (reference) · vLLM (serving) · llama.cpp (latency) | ADR-010 | EXTERNAL/ANALYTICAL |
| 8 | Quantisation: BF16 reference; INT8/INT4 serving variants, measured deltas | ADR-011 | EXTERNAL |
| 9 | MTP depth 1, post-hoc trained | ADR-011 | EXTERNAL |
| 10 | Nano target: ≥500 tok/s batch-1 fused runtime, ≤2K, BF16 | ADR-012 | ANALYTICAL |

## Backup

**Continued pretraining from an Apache-2.0 base (Qwen3.5-0.8B / OLMo-3-7B-scale)**
if Phase C/D shows Nano 1 will not follow instructions at all, or if distillation
is ruled impractical by teacher licences. This is method B of ADR-001, chosen
because it keeps the family legal and cheap. The fallback is documented, not
triggered.

## Rejected (for this stage)

| Rejected | Reason |
|---|---|
| MoE at Nano/Spark | routing tax per token; no P2P; no benefit at 300M |
| BitNet ternary | no gfx90a kernel; requires from-scratch ternary recipe |
| MLA at Nano | cache is already small; adds kernel risk |
| 4-GPU 4-node runs as default | interconnect unmeasured |
| Hybrid as default | MiniMax evidence + gate-granularity risk (GDN ≈60% palindrome) |
| Aggregate throughput as "500 tok/s" | forbidden metric substitution |

## Confidence and what would change it

Confidence: **medium-high** for the construction method (multiple independent
precedents), **medium** for the backbone (hybrid counter-evidence is real), and
**low** for every latency number until Phase B runs.

Reversal triggers are listed in every ADR; the three that matter most:
1. Hybrid beats dense by ≥0.02 nats at equal tokens on gfx90a (→ backbone swap).
2. 4-GPU scaling ≥3.4× (→ rebudget Spark/Neuron).
3. Nano at 100B tokens still cannot follow instructions (→ method B fallback).

## Candidate configuration (Nano)

24 layers · H 1024 · 16 Q / 4 KV heads · head_dim 64 · inter 2816 · vocab 32768
tied · RoPE θ=10k · QK-norm · no bias · norm-eps 1e-6 · ctx 8k · **304,140,288
params (measured by the estimator)** · WSD · AdamW lr 1.2e-3 · 30B tokens.

## Spark candidate

24 layers · H 1536 · 16 Q / 4 KV · head_dim 128 · inter 4096 · vocab 32768 → 64K
when the tokenizer is frozen (49M→98M embedding, 4.5→8.9% of model) · 1.1B
declared · ctx 8k · bf16 + gradient checkpointing if needed.

No claim is made about Atlas/Apex viability beyond the ADR-008 budget table.
