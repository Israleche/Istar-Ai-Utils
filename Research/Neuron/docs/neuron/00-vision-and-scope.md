# 00 — Vision and scope

## What Istar Neuron is

Istar Neuron is a family of open-weight language models by **Istar AI**, built to
maximise *intelligence per unit of compute*: the best model that fits a given
VRAM/latency budget, not the largest model. Five categories ship independently:
Nano (speed), Spark (efficiency), Neuron (balanced generalist), Atlas
(advanced reasoning), Apex (flagship). Technical ids are normalised
(`istar-neuron-spark-1`, …); trade names are independent.

## What this repository is

The **technical foundation**: architecture definitions, training/inference
tooling, data pipeline, estimates, SLURM scripts, research notes, decisions and
an experimental plan. **It is not a trained model** and no model weights are or
will be committed here.

## In scope

- Research and architecture decision record (evidence-levelled).
- Repo engineering foundation (code, configs, tests, SLURM).
- Readiness report and roadmap to first training run.

## Explicitly out of scope (this phase)

- Training any production model.
- Submitting jobs to the cluster.
- Publishing weights, model cards or benchmarks.
- Legal trademark clearance for "Istar Neuron" (pending).

## Non-negotiable constraints

- No GPU occupancy on ACARUS/Yuca without explicit authorisation.
- SLURM scripts are templates and never auto-submit.
- Every number in this repo is labelled measured / ANALYTICAL / NOT_MEASURED.
- Spanish and English are both first-class targets.
- Licences are tracked per source; no silent derivation from restricted models.

## Evidence base

All claims trace to `research/sources/sources.yaml` (42 entries; counts produced
by `scripts/research/source_stats.py`). See 01-executive-summary.md and 12.
