# 04 — Datasets, deduplication, tokenization

## 1. Candidate corpora (sizes as published; organisations' own numbers)

| Dataset | Tokens (published) | Unique | Licence / access | Notes |
|---|---:|---:|---|---|
| FineWeb | 15T | — | ODC-By | CommonCrawl English, WET→text |
| FineWeb-Edu | 1.3T | 0.2T | ODC-By | classifier-filtered "educational" |
| FineWeb-Edu-2 | 5.4T | 1.1T | ODC-By | 2025 refresh, much larger |
| DCLM-Pool / DCLM-baseline | 3.8T | 1.0T | CC-BY-4.0 (pool) | model-based quality filter (fastText/ResFormer) |
| Nemotron-CC | 6.3T | 4.4T + 1.9T synthetic | NVIDIA Open Data Licence (⚠️ check redistribution) | synthetic rephrasing recovers filtered crawl |
| Nemotron-CC-HQ | 1.1T | 0.6T + 0.5T synthetic | same | highest MMLU at 8B/1T |
| Dolma / Dolma 3 | 3T / 5.9T | — | ODC-By | OLMo 3's corpus, fully documented |
| SmolLM Corpus | 0.6T / 1.1T | — | ODC-By | web+code+math, small-model oriented |
| CulturaX | 6.3T | — | CC-BY-4.0 (mixed) | 167 languages, **best open Spanish source** |
| RedPajama-1/2 | 1.2T / 30T | — | Apache-2.0 (v2 subset) | v2 uses a permissive-only filter |
| SlimPajama | 627B | — | Apache-2.0 | deduped RedPajama |
| The Stack v2 | 67.5T (files) | 32T | mixed per-repo, opt-out | code; must respect per-repo licences |
| StarCoderData | 250B | — | per-repo | code subset with licence metadata |
| FineMath | 54B | — | ODC-By | maths, classifier-filtered |
| OpenWebMath | 14B | — | ODC-By | maths from web |
| Proof-Pile-2 | 55B | — | mixed | maths + arXiv + code |
| peS2o / arXiv | 40B / — | — | ODC-By / arXiv terms | scientific |
| Spanish: ALIA / Salamandra corpus | ~2T (⚠️) | — | open (⚠️ verify) | Spanish/co-official languages |
| OpenThoughts-3 | 1.2M samples | — | Apache-2.0 (⚠️) | reasoning SFT traces |

Benchmark evidence for corpus quality (EXTERNAL, Nemotron-CC ACL 2025,
arXiv 2412.02595), 8B model trained on 1T tokens, MMLU:

    Nemotron-CC-HQ 59.0 > DCLM 53.4 > Nemotron-CC 53.0 > FineWeb-Edu 42.9

Second, independent comparison (GneissWeb, arXiv 2502.14907), 1.4B model /
350B tokens, high-signal average:

    DCLM 61.36 > FineWeb-Edu 58.44 > RefineWeb 57.77 > FW-Edu-Score-2 57.36 > Dolma 54.18

**Reading:** model-based filtering plus synthetic rewriting beats "filter harder
and keep less"; ~90% of the crawl is discarded by aggressive filtering and
rephrasing recovers much of that signal. For a 30B-token budget we cannot afford
to throw away 90% of anything, so we mix a strongly filtered corpus with a
synthetic-augmented one rather than maximising purity.

## 2. Recommended mixture (Nano, 30B tokens)

| Component | Share | Tokens | Why |
|---|---:|---:|---|
| DCLM-baseline | 45% | 13.5B | best quality-per-token at small scale |
| FineWeb-Edu | 25% | 7.5B | educational, clean, cheap to stream |
| Nemotron-CC-HQ (synthetic-included) | 15% | 4.5B | diversity + rewriting |
| CulturaX (es + en) | 10% | 3.0B | Spanish is a first-class target, not an afterthought |
| FineMath + OpenWebMath | 3% | 0.9B | maths is the cheapest reasoning transfer |
| The Stack v2 (permissive subset) | 2% | 0.6B | code, licence-filtered |

Stage-2 (annealing) replaces the tail with higher-quality and instruction-like
data. The numeric mix lives in `configs/datasets/` and is hashed into the run
manifest, so a run can always be reproduced from its mixture.

## 3. Deduplication

| Level | Method | Parameters |
|---|---|---|
| Exact | SHA-256 of normalised text | `pipeline.exact_dedup_key` |
| Near | MinHash + LSH | **65 permutations, 13 bands × 5 rows** (RefinedWeb/FineWeb convention) |
| At scale | Bloom filter for exact keys | not implemented; recommended above ~10B docs |

Why 65/13×5: the false-positive/false-negative balance at 0.8 Jaccard is what the
public corpus pipelines converged on; deviating without a measurement is churn.
Shingle size 13 words. `NearDeduper` in `data/pipeline.py` implements exactly
this and is unit-tested.

Document-level dedup is not enough for web text: paragraph-level and line-level
dedup are what remove the "same boilerplate on 10M pages" problem. Not
implemented yet; flagged in `NEXT_ACTIONS.md`.

## 4. Tokenizer decision

Facts behind the choice:
- fertility ≈1.3 for English with a good 32K BPE, 3–5 for under-represented
  scripts; a 3× fertility ratio means 3× decode cost and up to 9× prefill
  attention cost for the same content (EXTERNAL, tokenizer literature);
- embedding cost is `V · d_model` per matrix, ×2 if untied. At V=128K, d=8192
  untied that is 2.1B parameters;
- arXiv 2508.06533 found 128K the most balanced of 32K/64K/128K/256K
  multilingual; 256K doubles the embedding matrix for marginal gains;
- "Scaling Laws with Vocabulary" (NeurIPS 2024): optimal vocabulary grows with
  model size and most LLMs are *under*-vocabularised — true at 7B+, not at 300M;
- Coling 2025 industrial study: 128K→32K costs accuracy on domain tasks
  (PubMedQA 0.780→0.746) while cutting memory materially.

At 300M with H=1024:

| Vocab | Tied embedding | % of 300M |
|---:|---:|---:|
| 32K | 33.5M | 11% |
| 64K | 67.1M | 22% |
| 128K | 134.2M | 44% |

**Decision:** 32K for Nano (byte-level BPE, trained on the *actual* mixture, with
a Spanish-aware sample), 64K for Spark and above. A 128K vocabulary would spend
44% of Nano's parameters on the embedding table — indefensible.

## 5. Pipeline stages (implemented vs planned)

| Stage | Implementation | Status |
|---|---|---|
| manifest validation | `data/manifest.py` | implemented |
| normalisation (NFKC) | `pipeline.normalize_text` | implemented |
| exact + MinHash dedup | `pipeline.NearDeduper` | implemented |
| packing with EOS | `pipeline.pack_sequences` | implemented |
| sharding / split | `pipeline.shard_documents`, `data/prepare.py` | implemented |
| byte-level tokenisation | `data/prepare.py` | implemented, tested |
| BPE tokenisation | `--tokenizer hf` path | implemented, needs a trained vocab |
| language ID, PII, benchmark decontamination | — | **NOT_STARTED** |
| paragraph-level dedup | — | **NOT_STARTED** |

Decontamination is mandatory before publishing any benchmark number: n-gram
overlap (13-gram) against the eval sets, reported as a percentage removed.

## 6. Storage budget (ANALYTICAL)

30B tokens at uint16 = 60 GB raw, ~65 GB with index. Lustre quota is 2 TB, so
the Nano corpus fits with room for checkpoints (~3 GB each at 300M). Home quota
(100 GB) must not hold shards. `/dev/shm` (504 GB) is the right place to stage a
shard during a job — the ×7.8 throughput observation in
`docs/38-bakeoff...md` came from exactly this, but it was an *inference* result
and must not be generalised to training without measurement.
