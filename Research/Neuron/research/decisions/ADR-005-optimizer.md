# ADR-005 — Optimizer selection

- **Status:** ACCEPTED (AdamW default) / PROPOSED (Muon experiment)
- **Date:** 2026-11-11
- **Evidence:** EXTERNAL (Muon paper, WSD papers) + ANALYTICAL

## Context

Optimizer choice is the cheapest large win available in pretraining: same data,
same compute, different update rule. It is also a commitment, because mixing
optimizers between pretraining and fine-tuning destroys the advantage.

## Alternatives

| Optimizer | State/param | Claimed win | ROCm | Risk |
|---|---|---|---|---|
| AdamW | 8 B (fp32 m,v) + 4 B master | baseline | native | none |
| Muon | 4 B + orthogonalisation | **52% of AdamW FLOPs for equal loss** (1.92× sample efficiency, ≤1.5B dense) | pure PyTorch Newton–Schulz | must match at fine-tune time |
| Lion | 4 B | mixed | native | LR sensitivity |
| Adafactor | 4–8 B factored | memory only | native | quality at small scale |
| SOAP / Shampoo | much higher | promising | unverified | complexity |
| 8-bit Adam | 2 B | memory only | bitsandbytes-on-ROCm ⚠️ | dependency risk |

## Evidence

`muon` (arXiv 2502.16982) is the only optimizer paper with a *scaling law* in our
size range: two fixes (weight decay, per-parameter update scale so RMS matches
AdamW across shapes) make Muon trainable, and the measured result is ~52% of
AdamW's FLOPs for equal loss up to 1.5B. The paper is explicit that the
advantage requires the same optimizer in pretraining and fine-tuning.

WSD evidence (`minicpm`, `wsd-river-valley`, `cooldown-shape`): schedule and
optimizer interact — a higher β₂ during cooldown helps, and the decay phase is
where the final loss is decided. So optimizer experiments must be run with the
final schedule, not with a short cosine proxy.

## Quantitative analysis (ANALYTICAL)

For Nano at 30B tokens, AdamW states are `0.3e9 × 12 B ≈ 3.6 GB`. At 1.1B:
13.2 GB — still fits in 64 GiB with bf16 weights and activations. **Memory is
not the reason to change optimizer.** Speed of convergence is: 48% fewer FLOPs
would cut the 30B-token run from ~17 GPU-days to ~9. That is the entire value
proposition, and it is worth one controlled experiment.

## Decision

1. **AdamW is the default** in every committed config
   (`beta1=0.9, beta2=0.95, eps=1e-8, wd=0.1, grad_clip=1.0`).
2. **Muon is a Phase D experiment** with a fixed protocol: identical tokens,
   identical schedule (WSD), identical data order, three seeds, compare final
   validation loss and loss-at-equal-wall-clock.
3. **Adoption criterion:** Muon must beat AdamW by ≥0.02 nats at equal tokens
   **and** not require a change to the checkpoint format or the fine-tuning path.
4. If adopted, it is adopted everywhere at once (pretraining + SFT + distillation
   student), and recorded in the checkpoint metadata.

## Justification

AdamW is the safe default with overwhelming evidence; Muon has the single
strongest efficiency claim available and is implementable in ~200 lines of
PyTorch with no custom kernel. Running one experiment costs ~7 GPU-days and can
halve every future run — a clearly positive expected value, but not a decision
to take on faith.

## Risks

- Muon's Newton–Schulz iterations add compute per step; the win is in *steps to
  target loss*, which may not translate to *wall-clock* on a small cluster.
  Mitigated by measuring both.
- bf16 instability without weight decay → weight decay is mandatory, not optional.

## Consequences

- `TrainConfig.optimizer` accepts `adamw` and `muon`; only `adamw` is exercised
  by the committed configs and the smoke tests.
- Checkpoints record the optimizer name so a mismatch is detectable at resume.

## Reconsideration triggers

1. Phase D shows <0.01 nats improvement → stay on AdamW permanently.
2. A ROCm-specific fused Muon implementation appears.
