#!/bin/bash
#SBATCH --job-name=neuron-tokenize
#SBATCH -A p079
#SBATCH -p cpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --time=02:00:00
#SBATCH --output=logs/tokenize-%j.out
#SBATCH --error=logs/tokenize-%j.err
#
# CPU-only data preparation: normalisation, deduplication and tokenisation of
# a corpus shard.  Uses the CPU partition, so it does not consume any of the
# 4 GPU quota.
#
# Submission:  sbatch scripts/cluster/slurm/tokenize_cpu.sh
# Environment:  NEURON_MANIFEST, NEURON_INPUT_DIR, NEURON_OUTPUT_DIR

set -euo pipefail
# shellcheck disable=SC1091
source "$(dirname "$0")/common.sh"

neuron_env

MANIFEST="${NEURON_MANIFEST:-}"
INPUT_DIR="${NEURON_INPUT_DIR:-}"
OUTPUT_DIR="${NEURON_OUTPUT_DIR:-${NEURON_ROOT}/data}"

if [ -z "${MANIFEST}" ] || [ -z "${INPUT_DIR}" ]; then
  die "NEURON_MANIFEST and NEURON_INPUT_DIR must be set"
fi
[ -f "${MANIFEST}" ] || die "manifest not found: ${MANIFEST}"
[ -d "${INPUT_DIR}" ] || die "input directory not found: ${INPUT_DIR}"

mkdir -p "${OUTPUT_DIR}"
log "manifest=${MANIFEST}"
log "input=${INPUT_DIR}"
log "output=${OUTPUT_DIR}"

# The corpus preparation itself is driven by the data pipeline module.  The
# default invocation prepares a *sample* only; the full-corpus run must be
# requested explicitly with NEURON_FULL=1 because it can consume the whole
# Lustre quota.
if [ "${NEURON_FULL:-0}" != "1" ]; then
  log "sample mode (NEURON_FULL!=1): only the first 1000 documents are processed"
  LIMIT=1000
else
  LIMIT=0
fi

python3 -m istar_neuron.data.prepare \
  --manifest "${MANIFEST}" \
  --input-dir "${INPUT_DIR}" \
  --output-dir "${OUTPUT_DIR}" \
  --workers "${SLURM_CPUS_ON_NODE:-16}" \
  ${LIMIT:+--limit "${LIMIT}"}

log "tokenisation complete"
