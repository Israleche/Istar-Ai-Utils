#!/bin/bash
#SBATCH --job-name=neuron-diag
#SBATCH -A p079
#SBATCH -p gpu
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --gres=gpu:1
#SBATCH --time=00:10:00
#SBATCH --output=logs/diag-%j.out
#SBATCH --error=logs/diag-%j.err
#
# Light, read-only diagnostic of a GPU node.  Consumes at most 10 minutes of
# one GPU and writes nothing outside the job's own scratch directory.
#
# Submission:  sbatch scripts/cluster/slurm/diag_node.sh

set -euo pipefail
# shellcheck disable=SC1091
source "$(dirname "$0")/common.sh"

neuron_env
neuron_report_env

log "--- python / torch ---"
python3 - <<'PY' || log "torch not available in this environment"
import sys
print("python:", sys.version.split()[0])
try:
    import torch
except Exception as exc:
    print("torch import failed:", exc)
    raise SystemExit(0)
print("torch:", torch.__version__)
print("hip:", getattr(torch.version, "hip", None))
print("cuda_available:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("device:", torch.cuda.get_device_name(0))
    print("capability:", torch.cuda.get_device_capability(0))
    free, total = torch.cuda.mem_get_info()
    print(f"vram_free_gib: {free / 1024**3:.1f} / {total / 1024**3:.1f}")
PY

log "--- ROCm toolchain ---"
rocminfo 2>/dev/null | sed -n '1,40p' || log "rocminfo unavailable"
amdclang --version 2>/dev/null | head -3 || log "amdclang unavailable"

log "--- interconnect probe (read-only, 5 s, single stream) ---"
# This is a measurement, not a stress test: 5 seconds of one TCP stream.
if command -v iperf3 >/dev/null 2>&1; then
  log "iperf3 present; a cross-node measurement requires a second host (see docs/neuron/22-distributed-training.md)"
else
  log "iperf3 not installed; the cross-node interconnect remains UNVERIFIED"
fi

log "--- storage ---"
df -h /lustre /dev/shm "${TMPDIR}" 2>/dev/null || true

log "diagnostic complete"
