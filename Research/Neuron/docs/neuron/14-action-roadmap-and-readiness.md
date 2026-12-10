# 14 — Action roadmap and readiness report

**Date:** 2026-11-11 · **Scope:** Istar Neuron technical foundation (this repo).
No cluster run has been executed from this repository.

## Readiness scorecard

| Domain | State | Score |
|---|---|---:|
| Research depth | 42 sources, 6 notes + 1 preserved ROCm note, 12 ADRs, adversarial counter-evidence included | 70% |
| Architecture decision | dense GQA recommended; hybrid branch implemented; uncertainty explicit | 75% |
| Repository foundation | package, 4 model configs, trainer (1/2/4-GPU), Muon, prepare CLI, estimator, 69 tests green | 80% |
| Data pipeline | dedup/tokenise/shard/split verified end-to-end on synthetic docs; BPE not trained; decontamination missing | 50% |
| Experimental plan | Phases A–H with budgets/criteria; nothing executed | 65% |
| Cluster feasibility | inventory verified (read-only); communication path unknown; no job submitted | 35% |
| Documentation | 14 substantive docs + 4 state files; sources/ADRs linked | 85% |
| Publication/legal | nothing submitted to HF; trademark unchecked | 10% |
| **Overall readiness** | | **≈60%** |

Readiness is **not** linear: the missing 35–40% (cluster measurements, real
data, one full Nano run) is precisely the part that costs compute and
authorisation, not engineering effort.

## The 25 executables before any training run

1. Phase A: full `pytest` suite (CPU). → 5 min.
2. Phase B1–B3: MI210 microbenchmarks (1 GPU, ≤2 h, **needs authorisation**).
3. Phase B4: 2-GPU all-reduce measurement (same allocation).
4. Fix any failure; re-run the row of the table above.
5. Train 32K BPE on a stratified (English+Spanish) sample; measure fertility.
6. Decide vocabulary size (ADR-007 gate).
7. Download/clean the DCLM/Edu sample (<10 GB) on a CPU node; prepare shards.
8. Decontaminate against MMLU/GSM8K/IFEval; record report.
9. Phase C1–C4 (4 GPU-hours).
10. Decide Muon adoption (ADR-005 criterion).
11. Phase D1 (30B tokens) in multiple 7-day windows with checkpoints.
12. Phase D3 hybrid ablation (only if B6 green).
13. Phase F1 SFT on synthetic tool-use pairs.
14. Phase F2 distillation (Apache-2.0 teacher only — e.g. Qwen3.5-2B/OLMo-3).
15. Phase G: GGUF conversion; llama.cpp HIP build on the cluster module.
16. Phase G: MTP head post-hoc training.
17. Phase H: three-protocol benchmark; full harness; contamination report.
18. Model card + provenance manifest; legal check of the name.
19. Release Nano 1.0.0 (only after all of the above).

## Decisions pending / blocked

| Item | Blocked by |
|---|---|
| Cluster measurements (Phase B) | authorisation to run ≤2 h on one MI210 |
| Any 4-GPU run | same + Phase B5 result |
| Vocabulary freeze | Phase C4 fertility measurement |
| Documentation of real benchmark numbers | Phase G/H (do not fabricate) |
| Git initialisation | owner decision (`git init` intentionally deferred) |
| Trademark clearance | legal action outside repo |

## Known gaps in this repository

- No git history / no remote (nothing to commit to).
- No CI workflow.
- `scripts/setup/` contains notes, not an idempotent installer.
- No tokenizer trained; no corpus downloaded (deliberate for this phase).
- All cost figures provisional pending Phase B.

## Suggested next milestones

| Window | Milestone | Exit criterion |
|---|---|---|
| Week 1 (CPU) | Phase A green; BPE sample; fertility report | fertility ≤1.6 es; 69/69 tests |
| Week 1 (1 GPU, 2 h authorised) | Phase B done | measured tokens/s + SDPA backend in 07/ADR-008 |
| Weeks 2–3 (2 GPU) | C1–C4, D1 start | 30B-token run resumable across windows |
| Week 4–6 | D1 complete; F1; G | Nano 1.0 candidate artefacts |

## First concrete action

```bash
wsl -e bash -lc "cd /mnt/s/Proyectos/Istar-AI/Neuron && \
  PYTHONPATH=src /home/isra/neuron-venv/bin/python -m pytest tests -q"
```

Then request authorisation for Phase B1–B3 (see `NEXT_ACTIONS.md`).
