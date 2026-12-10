# Setup notes for Yuca / ACARUS

This repository does not install anything globally. Recommended bring-up:

```bash
# 1. Create the project venv in your home (quota: 100 GB — venv is < 3 GB)
python3.11 -m venv "$HOME/venvs/neuron"          # any Python >= 3.10 works
source "$HOME/venvs/neuron/bin/activate"

# 2. Install torch built for ROCm 7.2.x (get wheels from the official
#    pytorch.org index page for your platform — URLs change, check first)
pip install --index-url https://download.pytorch.org/whl/rocm7.2.0 torch torchvision

# 3. Editable install of this repository
pip install -e ".[dev]"

# 4. Verify (read-only probes)
bash scripts/setup/verify_env.sh
```

## Verification (`verify_env.sh`)

Prints interpreter, torch version, HIP version, visible GPUs via `rocm-smi`,
whether SDPA reports a fused backend, and the resident NUMA policy. **It
allocates no GPU tensors and submits no SLURM job.**

## What "working" looks like

- `import torch; torch.version.hip` is non-empty (e.g. `7.2.x`).
- `torch.cuda.is_available()` → True on a GPU node.
- `torch.cuda.get_device_name(0)` contains `MI210`.
- SDPA backend: `math` fallback ⇒ switch to the FlashAttention HIP fork (ADR-003).

## What not to do

- No `sudo`, no `module purge` of system modules, no edits to ROCm.
- No global `pip install`.
- No smoke training on the login node.
