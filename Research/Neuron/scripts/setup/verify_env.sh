#!/bin/bash
# Read-only environment probe for the Istar Neuron venv.
# Allocates NO GPU tensors, submits NO SLURM job, modifies nothing.
set -euo pipefail

echo "host        : $(hostname)"
echo "date (UTC)  : $(date -u +%Y-%m-%dT%H:%M:%SZ)"
python3 --version

python3 - <<'PY'
try:
    import torch
    print("torch       :", torch.__version__)
    print("torch.hip   :", torch.version.hip)
    print("cuda(avail) :", torch.cuda.is_available())
    if torch.cuda.is_available():
        print("device[0]   :", torch.cuda.get_device_name(0))
        print("capability  :", torch.cuda.get_device_capability(0))
        try:
            from torch.nn.functional import scaled_dot_product_attention  # noqa: F401
            print("sdpa        : importable")
        except Exception as exc:  # noqa: BLE001 - we want the message
            print("sdpa        : NOT importable ->", exc)
    else:
        print("NOTE        : no GPU visible; this is expected on the login node")
except ImportError:
    print("torch       : NOT INSTALLED")
PY

if command -v rocm-smi >/dev/null 2>&1; then
  rocm-smi --showproductname --showmeminfo vram 2>/dev/null | head -30 || true
else
  echo "rocm-smi    : not present"
fi

if command -v numactl >/dev/null 2>&1; then
  numactl -H 2>/dev/null | head -12 || true
else
  echo "numactl     : not present"
fi

echo "done. If sdpa/math backend appeared, see docs/neuron/07-rocm-and-acarus.md §1."
