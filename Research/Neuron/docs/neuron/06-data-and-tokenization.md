# 06 — Data and tokenization

Depth: `research/notes/04-datasets.md`. Decisions: ADR-006, ADR-007.
Manifest example: `configs/datasets/nano-mix-v1.yaml` (the canonical mixture).

## 1. Quality evidence summary

Nemotron-CC (ACL 2025), 8B/1T tokens, MMLU: **HQ 59.0 > DCLM 53.4 > CC 53.0 >
FineWeb-Edu 42.9**. Independent confirmation (GneissWeb 1.4B/350B):
**DCLM 61.36 > FineWeb-Edu 58.44 > RefineWeb 57.77 > Dolma 54.18**. Both agree:
aggressive model-based filtering + synthetic rephrasing beats heuristic rules,
and ~90% of the crawl is discarded by strong filters.

## 2. Nano mixture (30B tokens, target; nothing downloaded yet)

| Component | Share | Tokens | Role |
|---|---:|---:|---|
| DCLM-baseline | 45% | 13.5B | English quality backbone |
| FineWeb-Edu | 25% | 7.5B | clean, permissive, streamed |
| Nemotron-CC-HQ | 15% | 4.5B | synthetic-rephrase diversity (private licence) |
| CulturaX es/en | 10% | 3.0B | Spanish first-class; sample stratified es-rich |
| FineMath / OpenWebMath | 3% | 0.9B | cheapest reasoning transfer |
| The Stack v2 (Apache/MIT/BSD) | 2% | 0.6B | licence-filtered code |

Format: JSONL shards → `scripts/cluster/slurm/tokenize_cpu.sh` (SLURM) or
`python -m istar_neuron.data.prepare` → little-endian uint16/uint32 shards with
per-shard SHA-256, an `prepare-report.json` with document/token counts and
licences, and train/val split (`--val-fraction`). The byte-level encoder is for
pipeline testing; **the 32K BPE must be trained on the actual mixture** before
any real run.

## 3. Deduplication

Exact SHA-256 on NFKC-normalised text; near-duplicates with MinHash 65
permutations / LSH 13 bands × 5 rows, 13-word shingles (`data/pipeline.py`,
unit-tested). Paragraph-level dedup and language-ID/PII/benchmark
decontamination are **NOT_STARTED** — they are Phase-D-blocking for any
benchmark claim.

## 4. Tokenization decision (ADR-007)

| Vocab | Embedding (H=1024, tied) | Share of model |
|---:|---:|---:|
| 32K | 33.5M | 11% |
| 64K | 67.1M | 22% |
| 128K | 134.2M | 44% |

Nano ships 32K (target), Spark+ ships 64K. Optimal vocabulary grows with model
size (NeurIPS 2024); 128K-class vocabularies make sense at ≥7B and are rejected
here. Fertility ≈1.3 for English with a good 32K BPE; **must be measured for
Spanish before freezing the vocabulary** (target ≤1.6).

## 5. Storage and IO

30B tokens uint16 = 60 GB raw + index; fits Lustre (2 TB quota) with room for
checkpoints. Never store shards in home (100 GB). For a single run, staging
shards on `/dev/shm` (504 GB/GPU node, volatile) follows the measured ×7.8
inference-side finding — **but that was an IO-bound inference case and must not
be generalised to training** without measurement (Phase B/C).

## 6. Provenance and lineage

Every shard records: source id, licence, URL, SHA-256, token count (train/val).
`Manifest` validates the mixture; the run manifest records the config hash,
seed and data version. Derived data publishes `prepare-report.json`.
