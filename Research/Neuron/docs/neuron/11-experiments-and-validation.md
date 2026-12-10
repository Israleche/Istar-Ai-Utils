# 11 — Experiments and validation

Full phase definitions (items, budgets, success/abandon criteria, optimal order):
`research/experiments/experiment-plan.md`. Ablation matrix: hold tokens, data
order and seed constant; vary exactly one axis. This document records the
*validation* side: what exists, what is verified, and the acceptance gates.

## Acceptance gates (un-bypassable)

| Gate | Check | Tool |
|---|---|---|
| G0 | package imports; unit+smoke suite green | `pytest tests -q` |
| G1 | model dims match analytic count | `tests/integration/test_param_count_matches_torch.py` |
| G2 | configs load via `load_run_config` | `tests/unit/test_run_config.py` |
| G3 | end-to-end prepare on synthetic data | manual, done 2026-11-11 |
| G4 | every benchmark table carries runtime/precision/context | manual review |
| G5 | contamination check passes for any reported score | harness config |

## Test suite status

`69 passed` (unit 55: test_core 44 + test_muon 7 + test_run_config 4; integration 12; smoke 2) as of 2026-11-12.
Any regression blocks marking a phase complete.

## Phase A commands (paste-ready)

```bash
wsl -e bash -lc "cd /mnt/s/Proyectos/Istar-AI/Neuron && PYTHONPATH=src \
  /home/isra/neuron-venv/bin/python -m pytest tests -q"
```

## Phase B dispatch (only after authorisation)

Scripts exist for `diag_node.sh` (smoke, `<5 min`) and the measurement kernels.
They are templates; do not `sbatch` without explicit approval. Success replaces
25% MFU with a measured tokens/s in ADR-008 and re-derives the roadmap tables.

## How results enter the repository

1. Raw logs → `runs/<id>/` (git-ignored).
2. Summarised metrics → `research/reports/<date>-<phase>.md` with commit hash.
3. ADR status updated if the finding overturns a decision.
4. `PROJECT_STATE.md` / `NEXT_ACTIONS.md` updated.

## Failure policy

A failed experiment is recorded with the same rigour as a success: budget spent,
what was learned, and the resulting change (or non-change) to the decision. No
silent retries with tuned seeds.

## Open experimental questions (ranked by information per GPU-hour)

1. Does the hybrid win at equal tokens? (D3 — needs B6 first)
2. Is Muon actually better wall-clock-adjusted? (C3/D2 — needs B1 first)
3. What is real MFU on MI210 for our loop? (B1)
4. Is SDPA fused or falling back to math on our build? (B3)
5. NoPE ratio — is 3:1 better than 4:1 on Spanish at 100M? (D4)
