#!/bin/bash
#SBATCH --job-name=neuron-train-2gpu
#SBATCH -A p079
#SBATCH -p gpu
#SBATCH --nodes=1
#SBATCH --ntasks=2
#SBATCH --cpus-per-task=16
#SBATCH --gres=gpu:2
#SBATCH --time=06:00:00
#SBATCH --output=logs/train2-%j.out
#SBATCH --error=logs/train2-%j.err
#
# Two-MI210 training in a single node (one task per GPU).
#
# IMPORTANT (measured on this cluster, job 2111540, 2026-10-22): the two
# MI210 of a node sit on different PCIe roots (23:00.0 and E3:00.0) and have
# NO P2P path, so they communicate through host memory.  For *decode* this
# made 2 GPUs only 2.2 % faster than 1 GPU (memory-bandwidth bound).  For
# *training* with DDP the gradient all-reduce also crosses PCIe, so expect a
# scaling efficiency well below 2x.  Measure before assuming.
#
# Submission:  sbatch scripts/cluster/slurm/train_2gpu.sh
# Environment:  NEURON_CONFIG, NEURON_STEPS, NEURON_OUTPUT_DIR

set -euo pipefail
# shellcheck disable=SC1091
source "$(dirname "$0")/common.sh"

neuron_env

CONFIG="${NEURON_CONFIG:-${NEURON_REPO}/configs/models/neuron-nano.yaml}"
STEPS="${NEURON_STEPS:-100}"
OUTPUT_DIR="${NEURON_OUTPUT_DIR:-${NEURON_ROOT}/runs/train-2gpu}"

[ -f "${CONFIG}" ] || die "model config not found: ${CONFIG}"
mkdir -p "${OUTPUT_DIR}"
neuron_report_env

log "config=${CONFIG} steps=${STEPS} tasks=${SLURM_NTASKS} output=${OUTPUT_DIR}"
log "note: no P2P between the two MI210 of this node; DDP traffic crosses PCIe"

# One process per GPU, rendezvous through the node-local interface.
MASTER_ADDR="${MASTER_ADDR:-127.0.0.1}"
MASTER_PORT="${MASTER_PORT:-29500}"
export MASTER_ADDR MASTER_PORT
export NCCL_DEBUG="${NCCL_DEBUG:-WARN}"
export RCCL_DEBUG="${RCCL_DEBUG:-WARN}"
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-8}"

srun --ntasks "${SLURM_NTASKS}" --ntasks-per-node "${SLURM_NTASKS}" \
  bash -c '
    set -euo pipefail
    LOCAL_RANK="${SLURM_LOCALID:-${SLURM_PROCID:-0}}"
    export LOCAL_RANK RANK="${SLURM_PROCID:-0}" WORLD_SIZE="${SLURM_NTASKS:-1}"
    export RANK WORLD_SIZE
    python3 -m istar_neuron.training.trainer_distributed \
      --config "'"${CONFIG}"'" \
      --steps "'"${STEPS}"'" \
      --output-dir "'"${OUTPUT_DIR}"'" \
      --device cuda
  '

log "2-GPU training finished"
