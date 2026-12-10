# SLURM templates for Yuca / ACARUS (partition: GPU, account: p079)

These scripts are **templates**, never executed from CI or by the setup flow.
They do not contain `sbatch` calls to themselves; you submit them manually.

## Quota contract

| Limit | Value | Consequence |
|---|---|---|
| Concurrent GPUs | 4 | `train_distributed_4gpu.sh` demands `NEURON_ALLOW_4GPU=1` |
| CPUs | 500 | `cpus_per_task` conservative (≤47) |
| Max job time | 7 days | all jobs declare `--time` far below; override at dispatch time |
| Home quota | 100 GB | outputs go to `$NEURON_ROOT` (Lustre), never `$HOME` |
| Lustre quota | 2 TB | corpora + checkpoints fit easily; do not replicate crawl dumps |

## Inventory snapshot (2026-11-11)

`amdgpu-hpc-01` idle (2 GPU); `02/03/04` mixed (≈1 GPU each); `05` drain; `06` down.
Node states are volatile — **re-check before dispatching**:

```bash
sinfo -o "%P %N %T %G"
squeue -u "$USER"
```

## Files

| Script | Purpose | Safety |
|---|---|---|
| `common.sh` | env, cleanup, env report, GPU-hour accounting | no submission |
| `diag_node.sh` | <5 min smoke: topology, torch, SDPA backend, ROCm | no submission |
| `tokenize_cpu.sh` | CPU tokenisation of JSONL shards via `istar_neuron.data.prepare` | no submission |
| `train_1gpu.sh` | single-GPU training | no submission |
| `train_2gpu.sh` | 2-GPU DDP on one node (preferred for real runs) | no submission |
| `train_distributed_4gpu.sh` | 2-node × 2-GPU DDP, **quota-gated** | requires `NEURON_ALLOW_4GPU=1` |

## Submission example (manual)

```bash
# 1) Inspect first
bash -n scripts/cluster/slurm/train_2gpu.sh
sinfo -o "%N %T %G"

# 2) Submit when authorised
sbatch --export=ALL,NEURON_REPO=$PWD \
       --chdir=$PWD scripts/cluster/slurm/train_2gpu.sh

# 3) Watch the run; no jobs should be left unattended
squeue -u "$USER" && tail -f runs/<run_id>/stdout.txt
```

## Rules enforced by `common.sh`

- No CUDA assumptions; `module load rocm/7.2.2` (falls back to whatever ROCm is present).
- `TMPDIR` is node-local (`/dev/shm`/`SLURM_TMPDIR`) and is removed on exit.
- `numactl --cpunodebind=0 --membind=0` (`NEURON_NUMA_PREFIX`) pins host memory
  to the socket of GPU 0; extend per GPU for 2-GPU jobs.
- Every job logs `rocm-smi` and `numactl -H` on start and reports GPU-hours on exit.
- `set -euo pipefail` + a `trap neuron_cleanup EXIT` — any failure still cleans up.

## What you must not do

- Do not add `--constraint`, topology hints, or `pmem` tuning copied from
  MI300X/H100 notes; verify on a 5-minute diagnostic job first.
- Do not raise `--gpus` or `--nodes` above quota without authorisation.
- Do not run `train_distributed_4gpu.sh` until Phase B4/B5 measurements justify it.
- Do not submit anything from an automated agent loop without explicit approval.
