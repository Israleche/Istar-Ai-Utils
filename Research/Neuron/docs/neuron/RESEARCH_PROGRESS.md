# RESEARCH PROGRESS — Istar Neuron

Log of what has been researched, verified and what remains. Dates are the date
of reading, not of publication. Status: COMPLETE / PARTIAL / NOT STARTED.

## Completed (this and the previous run)

| Area | Note/file | Status | Key finding |
|---|---|---|---|
| Open model landscape (25 families) | `research/notes/01-open-model-landscape.md` | COMPLETE | Qwen3.5 hybrids lead sub-1B; MiniMax reverted to full attention at scale |
| Attention & token mixing | `research/notes/02-architectures.md` | COMPLETE | Dense GQA default; hybrid = measured experiment |
| Training, schedules, optimizers | `research/notes/03-training.md` | COMPLETE | WSD adopted; Muon marked EXPERIMENTAL |
| Datasets & tokenization | `research/notes/04-datasets.md`, ADR-006/007 | COMPLETE | DCLM/Edu mixture; 32K for Nano |
| ROCm/gfx90a stack | `research/notes/05-rocm-stack.md` | COMPLETE (inherited, preserved) | AITER is CDNA3/4-focused; SDPA default; GDN kernels unverified |
| Inference & speculative decoding | `research/notes/06-inference-specdec.md` | COMPLETE (all ANALYTICAL) | 500 tok/s = fused runtime + graph capture |
| Eval, licensing, reproducibility | `research/notes/07-evaluation-licensing-repro.md`, ADR-010 | COMPLETE | Apache-2.0 teachers only for releases; contamination gate |
| Multi-objective strategy choice | `research/comparisons/*` | COMPLETE | E2 dense (Nano), E8 staged (Spark/Atlas); sensitivity-tested |
| Cost model & feasibility | `docs/neuron/08-cost-model-and-feasibility.md` | COMPLETE (ANALYTICAL) | Nano 30B ≈ 17 GPU-days at assumed 25% MFU |
| Experiment plan | `research/experiments/experiment-plan.md` | COMPLETE (not executed) | Phases A–H; B requires authorisation |
| Source registry | `research/sources/sources.yaml` | COMPLETE | 42 entries, 36 primary, 33 high-confidence |
| ADRs | `research/decisions/ADR-001..012` | COMPLETE | principal + backup + rejected documented |

## Explicitly NOT researched / NOT verified

- Independent replication of any cited benchmark (none exists in our registry).
- Full licence texts for: DeepSeek-V3 models, Kimi/K2, GLM-4.5 variants,
  Nemotron weights, BitNet weights (all marked ⚠️ in the registry).
- 2026 releases after 2026-11-11.
- Any behaviour of AITER/FLASH-LINEAR-ATTENTION **on gfx90a** (unverified).
- Real memory/throughput of our trainer on MI210 (B1).

## Partially done

- Spanish tokenizer fertility: literature reviewed; **no measurement yet** (C4).
- Data pipeline: components built and unit-tested; no corpus prepared; no
  decontamination; no language-ID/PII filter.
- MTP: implementation present in `torch_model.py` + counter; acceptance rate
  unknown (G2).
- Muon: reference implementation + mechanic tests; **no wall-clock comparison**.

## Next research milestones

1. B1–B6 measurements (replace every ANALYTICAL figure with EXPERIMENTAL).
2. C3/C4 (Muon wall-clock; Spanish fertility).
3. D3 (hybrid ablation) — only if B6 green.
