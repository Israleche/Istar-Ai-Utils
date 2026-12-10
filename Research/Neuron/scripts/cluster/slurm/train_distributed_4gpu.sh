#!/bin/bash
#SBATCH --job-name=neuron-train-4gpu
#SBATCH -A p079
#SBATCH -p gpu
#SBATCH --nodes=2
#SBATCH --ntasks=4
#SBATCH --ntasks-per-node=2
#SBATCH --cpus-per-task=16
#SBATCH --gres=gpu:4
#SBATCH --time=12:00:00
#SBATCH --output=logs/train4-%j.out
#SBATCH --error=logs/train4-%j.err
#
# CONDITIONAL 4-GPU training across two nodes.
#
# THIS JOB IS DISABLED BY DEFAULT AND MUST NOT BE SUBMITTED WITHOUT AN
# EXPLICIT AUTHORISATION, because:
#
#   1. The interconnect between the GPU nodes of Yuca has NEVER been
#      measured.  The login node exposes Broadcom RoCE devices, but the
#      topology between amdgpu-hpc-01..06 is undocumented.  If the fabric is
#      1 GbE, a 4-way FSDP run would be *slower* than a 1-GPU run.
#   2. The p079 quota is 4 GPUs; this job consumes all of them, which blocks
#      every other experiment (including the ones the project needs next).
#   3. With 7-day walltime and no P2P inside a node either, the risk of
#      burning the quota for a negative result is real.
#
# GATE: run scripts/cluster/slurm/diag_node.sh and the bandwidth probe
# described in docs/neuron/22-distributed-training.md, and record the result
# in research/reports/ before removing the guard below.
#
# Submission (after the gate):  sbatch scripts/cluster/slurm/train_distributed_4gpu.sh

set -euo pipefail
# shellcheck disable=SC1091
source "$(dirname "$0")/common.sh"

if [ "${NEURON_ALLOW_4GPU:-0}" != "1" ]; then
  die "4-GPU job refused: set NEURON_ALLOW_4GPU=1 only after the interconnect measurement is recorded"
fi

neuron_env

CONFIG="${NEURON_CONFIG:-${NEURON_REPO}/configs/models/neuron-spark.yaml}"
STEPS="${NEURON_STEPS:-1000}"
OUTPUT_DIR="${NEURON_OUTPUT_DIR:-${NEURON_ROOT}/runs/train-4gpu}"

[ -f "${CONFIG}" ] || die "model config not found: ${CONFIG}"
mkdir -p "${OUTPUT_DIR}"
neuron_report_env

MASTER_ADDR="${MASTER_ADDR:-$(scontrol show hostnames "${SLURM_JOB_NODELIST}" | head -1)}"
MASTER_PORT="${MASTER_PORT:-29500}"
export MASTER_ADDR MASTER_PORT
export NCCL_DEBUG="${NCCL_DEBUG:-INFO}"
export RCCL_DEBUG="${RCCL_DEBUG:-INFO}"

log "master=${MASTER_ADDR}:${MASTER_PORT} nodes=${SLURM_JOB_NODELIST} tasks=${SLURM_NTASKS}"

srun --ntasks "${SLURM_NTASKS}" --ntasks-per-node 2 \
  bash -c '
    set -euo pipefail
    export LOCAL_RANK="${SLURM_LOCALID:-${SLURM_PROCID:-0}}"
    export RANK="${SLURM_PROCID:-0}" WORLD_SIZE="${SLURM_NTASKS:-1}"
    python3 -m istar_neuron.training.trainer_distributed \
      --config "'"${CONFIG}"'" \
      --steps "'"${STEPS}"'" \
      --output-dir "'"${OUTPUT_DIR}"'" \
      --device cuda
  '

log "4-GPU training finished"
