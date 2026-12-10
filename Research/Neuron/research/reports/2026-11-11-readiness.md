# Readiness report — 2026-11-11

Compact persisted copy of the engineering state; authoritative live state is
`docs/neuron/PROJECT_STATE.md` / `NEXT_ACTIONS.md`.

## Verification evidence (all executed)

| Check | Command | Result |
|---|---|---|
| Test suite | `PYTHONPATH=src pytest tests -q` | **69 passed** |
| Architecture↔counter equivalence | `tests/integration/test_param_count_matches_torch.py` | 5 tests pass |
| Repo YAML loader | `tests/unit/test_run_config.py` | 4 tests pass |
| Muon mechanics | `tests/unit/test_muon.py` | 7 tests pass |
| Estimator | `python -m istar_neuron.resources.estimator count --config configs/models/neuron-nano.yaml` | total **304,140,288** |
| Hybrid estimator | same on `neuron-nano-hybrid.yaml` | total **323,168,416** |
| End-to-end prepare | synthetic 65 JSONL docs | 21,216 tokens, 2 shards, train 20,877 / val 339, `prepare-report.json` written |
| Source registry | `scripts/research/source_stats.py` | 42 sources, 36 primary, 20 papers, confidence 33 high / 9 medium |
| Strategy comparison | `scripts/research/build_pareto.py` | ranking + Pareto + sensitivity (E2 wins Nano; E8 Spark/Atlas) |
| SLURM scripts | `bash -n` on all | 6/6 clean (after fixing `common.sh` bad expansion) |

## Not done (explicit)

- No cluster measurement (Phase B) — **authorisation required**.
- No benchmark numbers exist anywhere in this repository.
- `Git initialisation` deferred by owner decision; no history yet.
- Tokenizer not trained; no corpus downloaded.
- Trademark not cleared; nothing published.

## Confidence in the written recommendation

Construction method (A→E→C): high. Backbone (dense GQA): medium-high with a
defined experimental branch. All speed targets: low until Phase B/G run.
