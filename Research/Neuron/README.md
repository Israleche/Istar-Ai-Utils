# Istar Neuron

**The technical foundation of the Istar Neuron family** — open-weight language
models by Istar AI, designed for maximum intelligence per unit of compute: the
best model per VRAM/latency budget, not the largest model.

> **Status (2026-11-11):** research complete for architecture selection, full
> repository foundation implemented, **no model has been trained or benchmarked
> yet**. Every performance number in this repository is labelled `ANALYTICAL`,
> `NOT_MEASURED` or `EXTERNAL (citation)`. Nothing here is a benchmark result.

## The family

| Model | Target | Status |
|---|---|---|
| Neuron Nano 1 | extreme single-stream speed (aspirational ≥500 tok/s, batch 1, fused runtime) | design + tooling ready |
| Neuron Spark 1 | speed/capability balance (~1.1B) | config ready, untrained |
| Neuron 1 | balanced generalist (~3B) | target only |
| Neuron Atlas 1 | advanced reasoning (8B+) | architecture target only |
| Neuron Apex 1 | maximum capacity | not scheduled (requires external compute) |

## What is in this repository

- Architecture definitions with an **exact analytic parameter counter**
  (`src/istar_neuron/architectures/counting.py`, torch parity enforced by tests).
- A reference trainer (single GPU and DDP), checkpointing, resume, WSD/cosine
  schedules, a reference Muon implementation, and a tiny synthetic smoke test.
- A data pipeline: manifest validation, NFKC normalisation, exact + MinHash/LSH
  near-deduplication, tokenisation, packing, sharding, with hashes and a
  reproducible `prepare-report.json`.
- A resource estimator: FLOPs, memory, GPU-hours, inference roofline (`neuron-estimate`).
- SLURM job templates for Yuca/ACARUS (MI210): diagnostic, tokenisation,
  1/2/4-GPU training (4-GPU is quota-gated). **Scripts never auto-submit.**
- Research artefacts: source registry (42 sources), deep-dive notes, a
  sensitivity-tested multi-objective strategy comparison, 12 ADRs, and a phased,
  budget-aware experiment plan.

## Quick start

```bash
# install into a venv (no global installs)
python -m venv ~/venvs/neuron && source ~/venvs/neuron/bin/activate
pip install -e ".[dev]"            # or: pip install torch --index-url https://download.pytorch.org/whl/cpu

# verify
PYTHONPATH=src pytest tests -q     # 69 passed

# parameter counts (exact, analytic)
PYTHONPATH=src python examples/count_params.py configs/models/neuron-nano.yaml
python -m istar_neuron.resources.estimator count --config configs/models/neuron-nano.yaml

# estimate a run (ANALYTICAL, not a measurement)
PYTHONPATH=src python -m istar_neuron.resources.estimator train \
  --config configs/models/neuron-nano.yaml --tokens 30000000000 \
  --gpus 1 --mfu 0.25 --checkpointing full

# end-to-end tiny run (CPU, no downloads)
python -m istar_neuron.training.trainer --config <tiny-config> --steps 10
```

## Reading the docs

Start with [`docs/neuron/01-executive-summary.md`](docs/neuron/01-executive-summary.md),
then `04-architectures.md`, `09-final-technical-decision.md`,
`14-action-roadmap-and-readiness.md`. For teammates joining later,
`docs/neuron/PROJECT_STATE.md` / `NEXT_ACTIONS.md` are the live state.

## Licence

Apache-2.0 (this repository). Data and teacher-model licences are tracked in
`configs/datasets/nano-mix-v1.yaml` and `research/sources/sources.yaml`; model
artefacts will state their provenance in their model cards.

## Safety / scope

No cluster job is submitted from this repository; `scripts/cluster/slurm/` are
templates. No large downloads happen during setup. No credentials are stored.
"Istar Neuron" trademark status has not been cleared.
