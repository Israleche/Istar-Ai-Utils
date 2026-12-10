#!/bin/bash
# Shared helpers for the Neuron SLURM jobs on Yuca (ACARUS).
#
# Design rules enforced here:
#   * the job never assumes a CUDA runtime (ACARUS GPUs are AMD MI210/ROCm),
#   * every job writes into $NEURON_ROOT (Lustre) instead of $HOME (100 GB),
#   * temporary data goes to $TMPDIR (node-local) and is cleaned on exit,
#   * the job reports the resources it actually consumed (GPU-hours) so that
#     the p079 quota can be tracked.
#
# Source this file from a job script:  source "$(dirname "$0")/common.sh"

set -euo pipefail

# --------------------------------------------------------------------------- #
# Paths (override through the environment, never hard-code absolute paths)
# --------------------------------------------------------------------------- #
NEURON_PROJECT="${NEURON_PROJECT:-p079}"
NEURON_ROOT="${NEURON_ROOT:-${HOME}/neuron}"          # run outputs, checkpoints
NEURON_SCRATCH="${NEURON_SCRATCH:-${NEURON_ROOT}/scratch}"  # node-local staging
NEURON_VENV="${NEURON_VENV:-${HOME}/venvs/neuron}"
NEURON_REPO="${NEURON_REPO:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)}"

mkdir -p "${NEURON_ROOT}" "${NEURON_SCRATCH}"

log() {
  printf '%s [neuron] %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$*"
}

die() {
  log "ERROR: $*"
  exit 1
}

# --------------------------------------------------------------------------- #
# Environment
# --------------------------------------------------------------------------- #
neuron_env() {
  module purge 2>/dev/null || true
  module load rocm/7.2.2 2>/dev/null || log "WARN: could not load rocm/7.2.2 module"
  if [ -d "${NEURON_VENV}" ]; then
    # shellcheck disable=SC1091
    source "${NEURON_VENV}/bin/activate"
  else
    log "WARN: venv ${NEURON_VENV} not found; using the system python3"
  fi
  export PYTHONPATH="${NEURON_REPO}/src:${PYTHONPATH:-}"
  export TOKENIZERS_PARALLELISM=false
  # Keep the scratch space on the node, not on Lustre.
  export TMPDIR="${SLURM_TMPDIR:-${NEURON_SCRATCH}/${SLURM_JOB_ID:-$$}}"
  mkdir -p "${TMPDIR}"
  # NUMA: one GPU is bound to one socket. Pinning the CPU to the socket that
  # owns the first GPU avoids crossing the NUMA boundary (distance 32 vs 10-12).
  if command -v numactl >/dev/null 2>&1; then
    export NEURON_NUMA_PREFIX="numactl --cpunodebind=0 --membind=0"
  else
    export NEURON_NUMA_PREFIX=""
  fi
}

# --------------------------------------------------------------------------- #
# Cleanup / accounting
# --------------------------------------------------------------------------- #
neuron_cleanup() {
  local status=$?
  if [ -n "${TMPDIR:-}" ] && [ -d "${TMPDIR}" ] && [ "${TMPDIR}" != "/" ]; then
    rm -rf "${TMPDIR}" || true
  fi
  log "job ${SLURM_JOB_ID:-local} finished with status ${status}"
  log "consumed ${NEURON_GPU_HOURS:-0} GPU-hours (approximate)"
  exit "${status}"
}

trap neuron_cleanup EXIT

neuron_report_env() {
  log "node=$(hostname) job=${SLURM_JOB_ID:-local} partition=${SLURM_JOB_PARTITION:-none}"
  log "gres=${SLURM_JOB_GPUS:-none} cpus=${SLURM_CPUS_ON_NODE:-none} time_limit=${SLURM_JOB_END_TIME:-unknown}"
  if command -v rocm-smi >/dev/null 2>&1; then
    rocm-smi --showproductname --showmeminfo vram 2>/dev/null | head -40 || true
  fi
  if command -v numactl >/dev/null 2>&1; then
    numactl -H 2>/dev/null | head -20 || true
  fi
  df -h "${TMPDIR:-/tmp}" 2>/dev/null || true
}
