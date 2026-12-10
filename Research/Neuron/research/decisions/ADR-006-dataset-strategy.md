# ADR-006 — Dataset strategy

- **Status:** ACCEPTED
- **Date:** 2026-11-11
- **Evidence:** EXTERNAL (Nemotron-CC, GneissWeb, DCLM, FineWeb, Dolma 3) + ANALYTICAL

## Context

For a 30B-token budget the mixture matters more than the architecture. Published
comparisons agree on the ranking of the major English web corpora but disagree on
*why*, and every one of them is English-centric while Spanish is a first-class
requirement for Istar Neuron.

## Alternatives

| Option | Quality evidence | Licence | Fit |
|---|---|---|---|
| FineWeb-Edu only | MMLU 42.9 at 8B/1T | ODC-By | clean but narrow |
| DCLM-baseline only | MMLU 53.4 | CC-BY-4.0 | best single source, English |
| Nemotron-CC-HQ only | MMLU **59.0** | NVIDIA Open Data ⚠️ redistribution | best score, licence friction |
| Dolma 3 | not benchmarked head-to-head | ODC-By | fully documented, English-heavy |
| **Mixture (recommended)** | between DCLM and NCC-HQ expected | mixed, all recorded per shard | covers Spanish + code + maths |

## Evidence

1. `nemotron-cc`: at 8B/1T tokens, Nemotron-CC-HQ 59.0 > DCLM 53.4 >
   Nemotron-CC 53.0 > FineWeb-Edu 42.9. Their key methodological finding is that
   synthetic rephrasing *recovers* text that aggressive filtering discards —
   roughly 90% of the crawl is dropped by a strong quality classifier.
2. `gneissweb`: independent 1.4B/350B comparison confirms the order
   (DCLM 61.36 > FineWeb-Edu 58.44 > RefineWeb 57.77 > Dolma 54.18).
3. `fineweb` supplies the dedup configuration the ecosystem converged on.
4. `dolma3` proves a fully documented mixture is reproducible — the property we
   need to defend our own training runs.

## Quantitative analysis (ANALYTICAL)

Mixture for Nano, 30B tokens: DCLM 45%, FineWeb-Edu 25%, Nemotron-CC-HQ 15%,
CulturaX (es+en) 10%, FineMath+OpenWebMath 3%, The Stack v2 permissive 2%.
Storage at uint16: 60 GB raw.

Expected effect of the 10% Spanish share on English benchmarks: none measurable
at this budget (the share is below the noise floor of an 8B-scale comparison);
the benefit is that Spanish exists at all in the model. This is a deliberate
trade, not a free lunch.

## Decision

1. Ship `configs/datasets/nano-mix-v1.yaml` as the canonical mixture, with every
   component's licence, URL and target token count.
2. Every prepared shard records its source id and licence in
   `prepare-report.json` (`PrepareReport.licenses`).
3. **Decontamination against the eval sets is mandatory before any benchmark
   number is published.**
4. No NVIDIA-licence data enters a redistributable artefact without a licence
   review.
5. Datasets are never committed to git; only manifests and hashes.

## Justification

The mixture captures the best-scoring source (DCLM), the cleanest cheap source
(FineWeb-Edu), the synthetic-augmented diversity that Nemotron-CC demonstrated
matters, and the Spanish coverage no English corpus provides — while keeping
every licence traceable per shard.

## Risks

- Licence drift on NVIDIA/CC-BY sources → re-verify at download time, record hash.
- Mixing sources changes dedup statistics (cross-source duplicates) → run dedup
  *after* mixing, not before.
- Spanish quality in CulturaX is uneven across registers → a Spanish eval slice
  is in the harness; if it underperforms, add ALIA/Salamandra.

## Consequences

- The pipeline must be able to stream from multiple sources into one shard set
  (implemented in `data/prepare.py` via `--manifest` + `--input-dir`).
- `RESEARCH_PROGRESS.md` tracks which components have actually been inspected on
  disk (currently: none downloaded, by design).

## Reconsideration triggers

1. A public, permissively licensed corpus beats DCLM in an independent 1B-scale
   comparison.
2. Spanish eval shows the 10% share is insufficient → raise to 15–20% and accept
   the English cost.
