# 05 — Training methods and optimizers

Depth: `research/notes/03-training.md`. Decisions: ADR-001, ADR-005.

## 1. From-scratch feasibility (ANALYTICAL)

`C = 6·N·D`, MI210 181 TFLOPS bf16, assume 25% MFU → 45 TFLOPS effective
(**assumption, to be replaced by Phase B measurement**).

| Family | Params | Tokens | FLOPs | GPU-days | 4-GPU days |
|---|---:|---:|---:|---:|---:|
| Nano base | 305M | 30B | 5.5e19 | 14 | 3.5 |
| Nano full | 305M | 100B | 1.8e20 | 46 | 11.6 |
| Spark prototype | 1.1B | 20B | 1.3e20 | 34 | 8.5 |
| Spark release | 1.1B | 100B | 6.6e20 | 170 | 42 |
| Neuron | 3B | 300B | 5.4e21 | 1389 | 347 |
| Atlas | 8B | 1T | 4.8e22 | 12345 | 3086 |

**Verdict:** Nano and the Spark prototype are affordable. Neuron is not with
current quotas. Atlas/Apex require external compute and are planning documents.

## 2. Data budget

Chinchilla `D*≈20·N` is the wrong target for SLMs; the 2024–2026 frontier trains
10–1000× beyond it (MiniCPM; SmolLM3 11.2T for 3B; OLMo 3 5.9T for 7B). Nano at
30B tokens is a *stack-validation* budget; a serious Nano needs ≥100B tokens.

## 3. Schedule: WSD

Cosine was rejected: WSD (warmup-stable-decay) keeps the stable phase indefinitely
resumable and supports WSD-S checkpoint reuse, which matches our 7-day job limit.
DeepSeek-V3 ran ~97% stable with ~3% decay; MiniCPM derived a much higher
compute-optimal data:model ratio. Evidence: arXiv 2404.06395, 2410.05192
(ICLR 2025), 2508.01483 (TMLR 2025).

Nano config (`configs/training/nano-pretrain.yaml`): warmup 400 → stable → 2000
decay steps, WSD, β₂=0.95, grad clip 1.0, min_lr_ratio 0.

## 4. Precision

BF16 compute, fp32 master weights (AdamW), fp32 loss. FP8 is unavailable on MI210
and must not be configured. Gradient checkpointing off at Nano size; on at Spark.

## 5. Optimizers

| Optimizer | Evidence | Verdict |
|---|---|---|
| AdamW | Default in every frontier release | **default** (`peak_lr 1.2e-3` Nano) |
| Muon | ~52% of AdamW FLOPs to equal loss, ≤1.5B dense; requires matching optimizer at fine-tune | EXPERIMENTAL — `--optimizer muon`, see ADR-005; config `configs/training/nano-muon-wsd.yaml` |
| Lion / Adafactor / 8-bit | no demonstrated win in our size | rejected |
| SOAP/Shampoo | unverified on gfx90a | not now |

The Muon reference implementation lives in `src/istar_neuron/training/muon.py`
(unit-tested for mechanics only). Adopting Muon requires Phase C3/D2.

## 6. Post-training ladder

| Stage | Method | Evidence at small scale |
|---|---|---|
| Continued pretrain | 1–10% of budget on domain/Spanish | reliable |
| SFT | instruction following + tool use | reliable; main lever for Nano |
| APO/DPO | preference, no reward model | SmolLM3 used APO |
| GRPO / RLVR | verifiable rewards | **SPECULATIVE below ~1B**; needs a verifier and rollouts we cannot afford |
| Distillation | multi-teacher logits | highest quality per token; see ADR-001 |

## 7. Stability playbook

1. Loss spike → LR first, data shard second, optimizer state third.
2. bf16 overflow → clip 1.0, verify QK-norm is on, inspect per-layer grad norms.
3.  divergence with small batches → raise warmup, not LR.
4. Resume semantics: WSD + `checkpoint_every` + `resume_from` (tested by smoke tests).

## 8. Seed/manifest reproducibility contract

Fixed seed per run; manifest hash + config hash in `CheckpointMeta`; no
wall-clock logic in the train path; deterministic mode available. See
`12-licensing-reproducibility-risks.md` §reproducibility.
