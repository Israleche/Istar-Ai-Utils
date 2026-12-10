# 03 — Training: scaling, schedules, optimizers, post-training

## 1. Compute model used throughout the project

Training FLOPs (forward + backward, dense, no recomputation):

    C ≈ 6 · N · D          N = non-embedding parameters, D = tokens

Two honest caveats, both relevant here:
- the factor 6 ignores attention's sequence-length term
  (`12 · L · d · s` per layer-token at sequence length `s`), which at s=2048 and
  d=1024 adds roughly 8–12% on a 300M model — we therefore treat 6ND as a
  *lower bound* and apply an efficiency factor, not a fudge term;
- embedding parameters do not get gradients on most tokens but still cost
  compute in the LM head; tying them keeps the estimate conservative.

Inference FLOPs per token ≈ `2 · N_active`; decode is bandwidth-bound, so the
roofline in `inference/roofline.py` is the operative model there, not FLOPs.

## 2. Compute-optimal data

Chinchilla: `D* ≈ 20 · N`. **Every small-model lab in 2024–2026 deliberately
overtrains**: MiniCPM derived a much higher compute-optimal data:model ratio and
trained 1.2B/2.4B far past it (EXTERNAL, arXiv 2404.06395). SmolLM3: 3B on
11.2T tokens (~3700 tokens/param). OLMo 3: 7B on 5.93T (~850/param). Qwen3-4B:
36T (⚠️ per card).

Consequence for Nano (ANALYTICAL): at 30B tokens a 300M model is trained at
~100 tokens/param — 5× Chinchilla, still 10× below what a competitive SLM gets.
30B is the *stack validation* budget, not a competitive budget. The roadmap says
so explicitly rather than pretending 30B yields a good model.

## 3. Learning-rate schedules

| Schedule | Evidence | Verdict |
|---|---|---|
| Cosine | legacy default, requires knowing total steps | baseline only |
| WSD (warmup-stable-decay) | MiniCPM 2024; Wen et al. ICLR 2025 "river valley" | **adopt** |
| WSD-S | reuses decay checkpoints, beats WSD and cyclic-cosine for multi-budget | adopt for the experimental ladder |
| Constant | fine for tiny runs | not used |

Why WSD matters *for this project specifically*: with a 4-GPU quota and 7-day
jobs, every long run must be resumable and restartable at an arbitrary budget.
Cosine forces a decision on total steps up front; WSD keeps a main branch that
can be branched into a decay at any time. DeepSeek-V3 ran ~97% stable / 3% decay
at peak 2.2e-4; Qwen2.5-72B ~85/15 (EXTERNAL/secondary).

Cooldown details with evidence (EXTERNAL, Dremov et al. TMLR 2025,
arXiv 2508.01483): the cooldown shape is a bias–variance trade-off, and
**higher AdamW β₂ during cooldown consistently helps**. Our configs keep
β₂=0.95 as a starting point and expose it as an ablation axis.

## 4. Optimizers

| Optimizer | VRAM (states/param) | Evidence | ROCm status | Verdict |
|---|---|---|---|---|
| AdamW | 8 bytes (fp32 m,v) + 4 master | universal | mature | **default** |
| Muon | 4 bytes + orth. overhead | **52% of AdamW FLOPs** for equal loss; 1.92× sample efficiency, dense ≤1.5B (EXTERNAL arXiv 2502.16982) | pure PyTorch Newton-Schulz; distributed ZeRO-1 impl open | **experiment** |
| Lion | 4 bytes | mixed results, sensitive to LR | fine | rejected (no clear win) |
| Adafactor | 4–8 bytes, factored | memory win at large N | fine | fallback if VRAM-limited |
| SOAP/Shampoo | high | promising, more state | unverified on gfx90a | not now |
| 8-bit Adam | 2 bytes | needs bitsandbytes; ROCm wheel availability ⚠️ | risky | not now |

Muon caveats that decide its status: (a) weight decay is **mandatory** or weights
drift out of bf16 range; (b) per-parameter update-scale adjustment is required so
RMS matches AdamW across matrix shapes; (c) **pretraining and fine-tuning must
use the same optimizer** to keep the advantage. That last point means adopting
Muon is a commitment, not a knob — which is exactly why it is an ADR with a
defined experiment (Phase D) rather than a default.

## 5. Precision and memory

- BF16 everywhere on MI210 (no FP8, no MXFP4: `docs/39-hardware-actual.md`).
- fp32 master weights for AdamW; bf16 for compute; loss in fp32.
- Gradient checkpointing: recompute per layer, ~30% slower, ~5–8× less activation
  memory. At 300M/s=2048 it is unnecessary; at 1.1B/s=4096 it is on.
- Optimizer state for 300M AdamW = 300M × 12 bytes ≈ 3.6 GB; weights 0.6 GB;
  gradients 0.6 GB; activations ~1–2 GB at micro-batch 8192 tokens. **Peak well
  under 8 GB of the 64 GiB available.** (ANALYTICAL)

## 6. Batch size and accumulation

Token-based batching, not sample-based: `global_batch_tokens / micro_batch_tokens
= accumulation_steps`, enforced by `TrainConfig.validate()`. Nano config:
524288 / 8192 = 64 accumulation steps. Critical batch size grows with loss, so
the value is a starting point subject to a Phase D sweep, not a law.

## 7. Post-training ladder (kept strictly separate)

| Stage | What it does | Evidence at small scale |
|---|---|---|
| Continued pretraining | domain/language shift on 1–10% of budget | reliable |
| SFT | instruction following, format | reliable |
| DPO / APO | preference alignment without a reward model | SmolLM3 used APO |
| GRPO / RLVR | verifiable rewards (math, code) | **weak below ~1B**; needs a verifier and many rollouts |
| Distillation | logit/sequence KD from a teacher | strongest lever for us (§8) |

`RLVR` at 300M is `SPECULATIVE`: the policy is too weak to generate a
non-degenerate reward signal, and rollout cost on 4 GPUs is prohibitive. Deferred.

## 8. Build methods A–I (the actual decision)

| Method | Cost | Quality ceiling | Legal risk | Verdict |
|---|---|---|---|---|
| A. From scratch | high compute, high learning | ours to define | none | **Phase 1 (stack validation)** |
| B. Continued pretraining of an open base | low | inherited | licence-dependent | fallback |
| C. Full fine-tune | low | inherited | licence-dependent | not a product strategy |
| D. LoRA/QLoRA | lowest | limited | licence-dependent | experiments only |
| E. Multi-teacher distillation | medium | high for size | **teacher licences must permit derivative use** | **Phase 2 (quality)** |
| F. Prune + recovery | medium | high | derivative of base | later, for Atlas |
| G. Architecture transfer from a larger model | research-heavy | unknown | depends | `SPECULATIVE` |
| H. Model merging | low | unpredictable | derivative | rejected as a strategy |
| I. Staged combination (A → E → C) | high | highest | manageable if documented | **recommended** |

Rationale: A is the only way to own an architecture and to have a defensible
claim of original training. E is the cheapest way to make a 300M model actually
good, because a strong teacher's soft targets carry far more signal per token
than raw text. Combining them, with strict provenance records, satisfies both
"original research" and "useful product" without misrepresenting either.

**Hard rule:** if a model is distilled or fine-tuned from another, its model card
says so, in the first paragraph. No exceptions.

## 9. Stability checklist for our runs

1. Loss spike → check LR, then data shard, then optimizer state; keep the last
   two checkpoints (WSD-S makes this cheap).
2. bf16 overflow → clip at 1.0, QK-norm on, log per-layer grad norms.
3. Divergence at ~1500 steps with small batches → raise warmup, not LR.
4. Reproducibility: seed everything (`utils/seeding.py`), record the manifest
   hash and the config hash in `CheckpointMeta`.
