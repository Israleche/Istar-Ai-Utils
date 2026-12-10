#!/bin/bash
#SBATCH --job-name=neuron-train-1gpu
#SBATCH -A p079
#SBATCH -p gpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --gres=gpu:1
#SBATCH --time=06:00:00
#SBATCH --output=logs/train1-%j.out
#SBATCH --error=logs/train1-%j.err
#
# Single-MI210 training job.  The reference trainer runs here; the distributed
# trainer takes over once its design is validated.
#
# Submission:  sbatch scripts/cluster/slurm/train_1gpu.sh
# Environment:  NEURON_CONFIG, NEURON_STEPS, NEURON_OUTPUT_DIR, NEURON_RESUME

set -euo pipefail
# shellcheck disable=SC1091
source "$(dirname "$0")/common.sh"

neuron_env

CONFIG="${NEURON_CONFIG:-${NEURON_REPO}/configs/models/neuron-nano.yaml}"
STEPS="${NEURON_STEPS:-100}"
OUTPUT_DIR="${NEURON_OUTPUT_DIR:-${NEURON_ROOT}/runs/train-1gpu}"

if [ ! -f "${CONFIG}" ]; then
  die "model config not found: ${CONFIG}"
fi

mkdir -p "${OUTPUT_DIR}"
neuron_report_env

# Checkpoint on SIGTERM so that a walltime kill does not lose the run.
on_term() {
  log "SIGTERM received: the trainer checkpoints every NEURON_CHECKPOINT_EVERY steps"
  exit 143
}
trap on_term TERM

RESUME_ARGS=()
if [ -n "${NEURON_RESUME:-}" ]; then
  RESUME_ARGS=(--resume-from "${NEURON_RESUME}")
  log "resuming from ${NEURON_RESUME}"
fi

log "config=${CONFIG} steps=${STEPS} output=${OUTPUT_DIR}"
${NEURON_NUMA_PREFIX} python3 -m istar_neuron.training.trainer \
  --config "${CONFIG}" \
  --steps "${STEPS}" \
  --output-dir "${OUTPUT_DIR}" \
  --device cuda \
  "${RESUME_ARGS[@]}"

log "training finished; checkpoints are in ${OUTPUT_DIR}/checkpoints"
