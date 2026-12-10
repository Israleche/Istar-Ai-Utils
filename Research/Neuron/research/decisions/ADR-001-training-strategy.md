# ADR-001 — Training from scratch vs adaptation vs distillation

- **Status:** ACCEPTED
- **Date:** 2026-11-11
- **Evidence:** EXTERNAL (OLMo 3, SmolLM3, Nemotron Nano 2) + ANALYTICAL
- **Supersedes:** —
- **Deciders:** project lead (single-agent mission)

## Context

Istar Neuron needs two things that pull in opposite directions: a model family
whose architecture and training we can defend as our own, and a useful model
within a budget of 4 MI210 GPUs and 7-day jobs. Fine-tuning someone else's
weights takes days; pretraining a 3B model from scratch on this hardware takes
years (see ADR-008).

## Problem

Which construction method do we use first, and which do we use to make the
result actually good?

## Constraints

- 4 MI210 (gfx90a), 64 GiB each, no P2P, no FP8.
- 2 TB Lustre, 100 GB home, 7-day maximum job.
- No paid data, no paid annotation, no external cluster.
- Must be legally clean: no silent derivation from restricted licences.
- Must produce a model card that states honestly how the model was built.

## Alternatives

| # | Method | Compute | Ownership | Quality at 300M | Legal |
|---|---|---|---|---|---|
| A | Pretrain from scratch | high | full | limited by budget | clean |
| B | Continued pretraining of an open base | low | partial | inherited | licence-dependent |
| C | Full fine-tune | low | none | inherited | licence-dependent |
| D | LoRA/QLoRA | lowest | none | inherited | licence-dependent |
| E | Multi-teacher distillation | medium | partial | **highest per token** | teacher-dependent |
| F | Prune + recovery (Minitron style) | medium | partial | high | derivative |
| G | Architecture transfer from a larger model | research | partial | unknown | depends |
| H | Model merging | low | none | unpredictable | derivative |
| I | Staged: A → E → C | high | full for the base, partial for the tuning | highest overall | manageable |

## Evidence

- OLMo 3 publishes the complete recipe and all checkpoints under Apache-2.0
  (`olmo3`): a small team *can* run an open pretraining pipeline end to end.
- SmolLM3 trained 3B on 11.2T tokens with 384 H100 (`smollm3-blog`). We have
  ~1/100th of that compute. That number is the reason "from scratch at 3B" is
  not on the table for Phase 1.
- Nemotron Nano 2 reaches 9B from a 12B base by pruning + distillation
  (`nemotron-nano2`), which is the cheapest documented route from a strong
  teacher to a small deployable model.

## Quantitative analysis

For a 300M model at 30B tokens: `6 · 0.3e9 · 30e9 = 5.4e19` FLOPs. At an
optimistic 25% MFU of 181 TFLOPS on one MI210 → 45 TFLOPS effective →
`1.2e6` s ≈ **17 GPU-days ≈ 4.3 days on 4 GPUs (estimator) / ~14 by 6ND-only**. Feasible. The same sum at 3B
and 1T tokens is `1.8e22` FLOPs → at the same 45 TFLOPS effective that is
≈ **4,600 GPU-days** (3.2 years on 4 GPUs) → **not feasible**
(calculation reproduced in `python -m istar_neuron.resources.estimator train`).

Distillation does not change the student's FLOPs, only the data efficiency: KD
typically reaches a given loss in 30–60% of the tokens of next-token training
(ANALYTICAL, from published KD results at small scale; not measured by us).

## Decision

**Phase 1 (stack validation): A — pretrain from scratch at 300M / ~30B tokens.**
**Phase 2 (quality): E — multi-teacher distillation from Apache-2.0 teachers
into the same architecture.**
**Phase 3 (product): C/I — SFT and preference tuning on the distilled base.**

Adaptation of a third-party base model (B) remains the fallback if Phase 2
distillation shows the 300M floor is unusable.

## Justification

A is the only path that yields a model we can describe as trained by us, and at
300M it is affordable. E is the only path that makes a 300M model good, because
soft targets carry more signal per token than raw text. Doing A and then E keeps
the architecture ours while borrowing teacher quality.

## Risks

- Distillation teachers may forbid derivative use → mitigated by preferring
  Apache-2.0 teachers and recording licence hashes.
- A 300M model may simply be too weak for the intended product → exit criterion
  defined in ADR-008 (move to 1.1B Spark).
- Provenance confusion (presenting a distilled model as from-scratch) → model
  card template mandates an explicit statement, see `07-evaluation-licensing-repro.md`.

## Consequences

- We must build a real pretraining loop (done) and a distillation loop
  (`distillation/kd.py` exists; teacher integration pending).
- Every checkpoint carries `CheckpointMeta` with the method used.

## Reconsideration triggers

1. Phase D ablations show the 300M dense floor cannot follow instructions at all.
2. A permissive teacher with a documented derivative grant changes the calculus.
3. Compute access grows by ≥10× (then reconsider from-scratch at 1.1B).
