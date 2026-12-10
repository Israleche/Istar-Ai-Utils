# ADR-007 — Tokenizer and vocabulary

- **Status:** ACCEPTED
- **Date:** 2026-11-11
- **Evidence:** EXTERNAL (vocabulary scaling studies) + ANALYTICAL

## Context

Vocabulary size trades embedding parameters against sequence length. The
published guidance is written for 7B+ models and pushes towards 128K–256K; at
300M that guidance inverts.

## Alternatives

| Option | Embedding (H=1024, tied) | % of model | Sequence cost |
|---|---:|---:|---|
| 32K BPE | 33.5M | 11% | baseline |
| 64K BPE | 67.1M | 22% | ~5% shorter sequences |
| 128K BPE | 134.2M | 44% | ~8% shorter |
| byte-level | 0.26M | 0.1% | 3–4× longer sequences |

## Evidence

- `vocab-scaling` (NeurIPS 2024): optimal vocabulary grows with model size; most
  LLMs are under-vocabularised **at their scale**. The law is size-dependent, so
  it does not license 128K at 300M.
- `vocab-study`: 128K was the most balanced of 32K/64K/128K/256K for multilingual
  models, but those models are far larger than Nano.
- Coling 2025 industrial study: 128K→32K costs accuracy on domain tasks
  (PubMedQA 0.780→0.746) while cutting memory materially — a real but modest cost.
- Fertility: ≈1.3 English with a good 32K BPE; 3–5 for under-represented scripts.
  A 3× fertility ratio means 3× decode cost and up to 9× prefill attention cost
  for the same content, which is why the tokenizer must be trained on the actual
  mixture including Spanish.

## Quantitative analysis (ANALYTICAL)

At 300M, moving 32K→128K adds 100.7M parameters (+33%). To break even, the
shorter sequences would have to buy back more than a third of the model's
capacity in quality — implausible at 30B tokens, where the model is
undertrained rather than under-capacity.

At 1.1B (Spark, H=1536): 32K = 49M (4.5%), 64K = 98M (8.9%),
128K = 197M (18%). 64K is defensible there; 128K still is not.

## Decision

1. **Nano: 32K vocabulary**, trained with a byte-level BPE on a stratified sample
   of the actual mixture (English + Spanish + code + maths), `byte_fallback=True`.
2. **Spark and above: 64K.**
3. **128K/256K rejected** for the whole family at current scales.
4. The byte-level encoder in `data/prepare.py` exists for pipeline testing only —
   it is not the production tokenizer.
5. Special tokens: `<|pad|>`, `<|bos|>`, `<|eos|>`, `<|unk|>`, plus chat-format
   markers; they are reserved in the tokenizer, not improvised at training time.

## Justification

At 300M every parameter spent on the embedding table is a parameter not spent on
reasoning. 32K keeps the table at 11% of the model while an English+Spanish BPE
keeps fertility near 1.3–1.6 for both languages.

## Risks

- A 32K vocabulary trained mostly on English will be wasteful on Spanish →
  stratify the training sample and measure fertility per language before
  freezing the vocab (this is a gate, not a hope).
- Changing the vocabulary later invalidates every tokenized shard → decide before
  the first real corpus is prepared.

## Consequences

- `configs/models/*.yaml` carry `vocab_size`; the tokenizer must be frozen and
  its SHA-256 recorded in the manifest.
- Token counting in the estimator uses `vocab_size` only for the embedding term.

## Reconsideration triggers

1. Measured fertility on Spanish > 2.0 with a 32K vocab → revisit the sample, not
   the size, then reconsider 48K.
2. Product requires multilingual beyond es/en.
