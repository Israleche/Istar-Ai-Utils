# PROJECT STATE — Istar Neuron

> Authoritative resume point. Any agent must read this file first.
> Last update: 2026-11-11 (recovery session).

## 1. What this repository is

`S:\Proyectos\Istar-Ai-Utils\Research\Neuron` — the technical foundation of the **Istar Neuron**
open-weight LLM family (Nano / Spark / Neuron / Atlas / Apex). It is *not* a
training run. It contains code, configs, SLURM templates, research notes,
decisions and documentation sufficient to start the experimental programme.

The parent directory `Istar-AI` is **not** a git repository; `Neuron` is a
self-contained subproject and is not initialised as a git repo yet (see §7).

## 2. Hard constraints (do not violate)

- Do not train the definitive model, occupy cluster GPUs, download large
  datasets or models, install software globally, delete files, rewrite git
  history, push, or publish weights, during preparation phases.
- SLURM scripts must never auto-submit. `sbatch` is always a manual human step.
- Never report an estimated number as a measured one. Anything not executed on
  ACARUS is `ANALYTICAL` or `EXTERNAL`, never `MEASURED`.
- Cluster quota p079: 4 GPUs, 500 CPUs, 7-day walltime, 100 GB home, 2 TB Lustre.

## 3. Verified facts about the environment

| Fact | Value | Evidence |
|---|---|---|
| Python (dev) | 3.14.4 in `/home/isra/neuron-venv` (WSL Ubuntu) | executed |
| torch (dev) | 2.15.0+cpu | executed |
| pytest | 69 passed, 0 failed | `pytest tests -q` (2026-11-11) |
| GPU node | 2× MI210 64 GiB, gfx90a, CDNA2, no P2P | `IstarDeploy-ACARUS/docs/39-hardware-actual.md` |
| ROCm | 7.2.2 default, 6.4.3 also available | same |
| OS | AlmaLinux 9.4, kernel 5.14, glibc 2.34 | same |
| 2-GPU decode scaling | +2.2% (54.48 → 62.20 tok/s) | `docs/21-experimento-multi-gpu.md` (job 2111540) |
| tmpfs vs Lustre serving | 28.69 vs 3.68 tok/s (×7.8) | `docs/38-bakeoff...md` |

## 4. Engineering state

Core package `src/istar_neuron` is pure-stdlib where possible so the analytic
layer runs on a login node without torch:

| Module | Status |
|---|---|
| `architectures/config.py` | COMPLETED |
| `architectures/counting.py` (analytic oracle) | COMPLETED |
| `architectures/torch_model.py` | COMPLETED (gated attention, GDN, MTP) |
| `resources/hardware.py` | COMPLETED |
| `resources/estimator.py` (CLI) | COMPLETED |
| `data/manifest.py`, `pipeline.py`, `synth.py` | COMPLETED |
| `data/prepare.py` | COMPLETED (added in recovery) |
| `training/trainer.py` | COMPLETED |
| `training/trainer_distributed.py` | COMPLETED (added in recovery; loads `configs/models/*.yaml` correctly) |
| `training/muon.py` | COMPLETED (added after recovery; mechanics tested, not yet used for training) |
| `training/{schedules,checkpoint}.py` | COMPLETED |
| `tokenization/byte_tokenizer.py` | COMPLETED |
| `evaluation/harness.py` | COMPLETED |
| `inference/roofline.py` | COMPLETED |
| `distillation/kd.py` | COMPLETED |

Invariant enforced by `tests/integration/test_param_count_matches_torch.py`:
the analytic parameter counter and the torch model must agree **exactly**.
The counter is the oracle; the model is what must adapt.

## 5. Decisions in force

See `research/decisions/ADR-001..012`. Summary:

- **ADR-001** Staged path: from-scratch first (stack validation), distillation
  as the quality lever, never presenting a fine-tune as original training.
- **ADR-002** Dense decoder is the default for Nano/Spark/Neuron. Hybrid
  Gated-DeltaNet is a *measured experiment*, not the baseline.
- **ADR-003** GQA with explicit `head_dim`, QK-norm, RoPE, SwiGLU, RMSNorm,
  pre-norm. FlashAttention only if it builds for gfx90a; SDPA fallback.
- **ADR-004** PyTorch ROCm + FSDP, **no tensor parallelism** (RCCL multi-
  communicator deadlock on gfx90a, see `research/notes/05-rocm-stack.md` §7.1).
- **ADR-005** AdamW for the baseline; Muon as a controlled Phase-C/D experiment
  (implementation exists in `training/muon.py`; not yet run).
- **ADR-006** DCLM-baseline 45% / FineWeb-Edu 25% / Nemotron-CC-HQ 15% /
  CulturaX es+en 10% / maths 3% / permissive code 2%.
- **ADR-007** 32K vocabulary for Nano, 64K for Spark upwards (Nano embedding
  33.5M = 11% of params; 128K would spend 44%).
- **ADR-008** Family sizes set by an explicit trainable budget (Nano 305M @
  30B tokens ≈ 17 GPU-days at 25% MFU (estimator); Atlas/Apex need external compute).
- **ADR-009** 1 GPU → 2 GPU same node → 4 GPU only after a measured
  communication micro-benchmark (`train_distributed_4gpu.sh` refuses otherwise).
- **ADR-010** transformers = correctness reference; vLLM = serving;
  llama.cpp/HIP = single-stream latency target.
- **ADR-011** BF16 reference; INT8/INT4 serving variants with measured deltas;
  MTP depth 1 post-hoc; EAGLE-3 fallback.
- **ADR-012** 500 tok/s = "≥500 tok/s, batch 1, ≤2K, BF16, fused runtime, MI210", never a blanket claim.

## 6. Documentation map

`docs/neuron/` is consolidated into 14 substantive documents plus 4 state files
(the master prompt allowed consolidation to avoid duplication):

| File | Supersedes (original numbering) |
|---|---|
| `00-vision-and-scope.md` | 00 |
| `01-executive-summary.md` | 01 |
| `02-research-methodology-and-evidence.md` | 02, 24 |
| `03-state-of-the-art-open-models.md` | 03, 04 |
| `04-architectures.md` | 05, 06, 07, 08 |
| `05-training-and-optimizers.md` | 09, 10, 11, 14, 15, 16 |
| `06-data-and-tokenization.md` | 12, 13 |
| `07-rocm-and-acarus.md` | 20, 21, 22, 23 |
| `08-cost-model-and-feasibility.md` | 17, 18, 19, 23 |
| `09-final-technical-decision.md` | 26, 27 |
| `10-family-roadmaps.md` | 28, 29, 30, 31, 32 |
| `11-experiments-and-validation.md` | 33, 25 |
| `12-licensing-reproducibility-risks.md` | 35, 36, 37, 38 |
| `13-repository-architecture.md` | 34 |
| `14-action-roadmap-and-readiness.md` | 39, 40 |

## 7. Open items

- Repository is not a git repo. `git init` is intentional and deferred to the
  owner; nothing in the repo requires git to run.
- No SLURM job has ever been submitted from this repository.
- All cluster numbers in `08-cost-model-and-feasibility.md` are ANALYTICAL
  (25% MFU assumption); Phase B1 must replace them with a measurement.
- `research/notes/05-rocm-stack.md` is the only note produced by the previous
  (cancelled) subagent run; it was preserved verbatim and is cited as-is.
- Tokenizer vocabulary not frozen (needs C4 fertility measurement).
- Corpus not downloaded (deliberate); licences on NVIDIA sources need review
  before any redistributable artefact.
- The `neuron-nano-hybrid` config counts 323,168,416 params (verified); dense
  Nano is 304,140,288.
- The `.env` file is not created (only `.env.example`); no secrets anywhere.
- 14 docs + 4 state files now exist; `RESEARCH_PROGRESS.md` and
  `NEXT_ACTIONS.md` are the live resume log.
- "Istar Neuron" trademark not cleared.

## 8. How to resume

1. Read `RECOVERY_STATUS.md` for the task classification table.
2. Read `NEXT_ACTIONS.md` for the exact next command.
3. `wsl -e bash -lc "cd /mnt/s/Proyectos/Istar-AI/Neuron && PYTHONPATH=src /home/isra/neuron-venv/bin/python -m pytest tests -q"`
