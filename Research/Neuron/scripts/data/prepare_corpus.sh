#!/bin/bash
# Corpus preparation wrapper. Template — never run without review.
#
# Stages JSONL inputs through the reproducible pipeline (normalise -> dedup ->
# split -> tokenise -> pack -> shard), writing little-endian uint16/uint32
# shards plus a prepare-report.json with per-shard SHA-256 and licences.
#
# Prerequisites (see scripts/setup/README.md and configs/datasets/nano-mix-v1.yaml):
#   * downloaded source shards under ${DATA_IN} (Lustre, not home),
#   * a trained tokenizer at ${TOKENIZER_PATH} (or --tokenizer bytes for tests),
#   * enough scratch on the node-local tmpfs for the packing step.
#
# Example:
#   DATA_IN=/lustre/ireyes/corpus/nano out=/lustre/ireyes/shards/nano \
#     ./scripts/data/prepare_corpus.sh
set -euo pipefail

DATA_IN="${DATA_IN:-./data/input}"
OUT="${OUT:-./data/prepared}"
MANIFEST="${MANIFEST:-configs/datasets/nano-mix-v1.yaml}"
TOKENIZER="${TOKENIZER:-bytes}"           # bytes | hf
TOKENIZER_PATH="${TOKENIZER_PATH:-}"
SEQ_LEN="${SEQ_LEN:-2048}"
VAL_FRACTION="${VAL_FRACTION:-0.005}"
WORKERS="${WORKERS:-${SLURM_CPUS_ON_NODE:-16}}"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"

echo "[prepare] repo=$REPO_ROOT in=$DATA_IN out=$OUT tokenizer=$TOKENIZER seq=$SEQ_LEN"

PYTHONPATH="$REPO_ROOT/src" python3 -m istar_neuron.data.prepare \
  --manifest "$MANIFEST" \
  --input-dir "$DATA_IN" \
  --output-dir "$OUT" \
  --workers "$WORKERS" \
  ${TOKENIZER_PATH:+--tokenizer-path "$TOKENIZER_PATH"} \
  --tokenizer "$TOKENIZER" \
  --sequence-length "$SEQ_LEN" \
  --val-fraction "$VAL_FRACTION"

echo "[prepare] wrote $OUT/prepare-report.json and shards"
