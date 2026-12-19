---
name: slurm-hpc
description: 'SLURM on ACARUS (UNISON): connection with 2FA and SSH tunnels, sbatch/squeue/scancel/sinfo workflows, job script anatomy, AMD MI210 (gfx90a) constraints, project p079 quotas, failed-job debugging and data transfer. Use for any cluster job, GPU allocation, model serving or file transfer on Yuca.'
---

# SLURM HPC (ACARUS)

## Cluster facts (snapshot — verify before relying)

| Item | Value |
|---|---|
| Login host | `yuca.unison.mx` (`148.225.111.153`) |
| Account | user `ireyes`, project/account **`p079`** |
| Auth | user → 2FA (Google Authenticator) → password |
| Web | `http://yucaood.acarus.unison.mx` (Open OnDemand) |
| Quotas | 500 CPU cores · 4 GPUs · 7-day walltime · 100 GB `$HOME` |
| GPU | AMD Instinct MI210, 64 GB each. `gfx90a` / CDNA2 — **no FP8, no MXFP4** |
| Quota extensions | email `carmen.heras@unison.mx` |
| Local repo | `$env:ACARUS_DEPLOY_DIR` (IstarDeploy-ACARUS checkout; if unset, ask/locate, never guess) — `README.md`, `docs/09-mi-acceso-yuca.md`, `docs/10-resumen-acceso-y-capacidades.md`, `docs/05-uso-hpc-slurm.md`, `bitacora/uso-p079.md` |

Snapshot: verify before relying — recheck with `sinfo -s`, `module avail`, `squeue -A p079`, `rocminfo`/`rocm-smi` and `du -sh ~` first (partitions, modules, quotas and GPU visibility drift; never guess a partition or module name, stale guesses cost a queue wait).

## Job script anatomy

```bash
#!/bin/bash
#SBATCH -A p079                    # ALWAYS. No exceptions.
#SBATCH -J train-qwen
#SBATCH -p <partition>             # from `sinfo -s`
#SBATCH -N 1
#SBATCH -c 8
#SBATCH --gres=gpu:mi210:1         # only while computing
#SBATCH -t 04:00:00                # fitted to the real experiment, not the max
#SBATCH -o logs/%x-%j.out
#SBATCH -e logs/%x-%j.err

set -euo pipefail
module purge
module load <toolchain>            # explicit; never rely on the interactive env

cd "$SLURM_SUBMIT_DIR"
srun <command>
```

Rules that avoid most wasted GPU hours:

- `#SBATCH -A p079` on every `sbatch`, `srun` and `salloc`.
- Walltime == expected runtime + margin. A 7-day request for a 2-hour job blocks
  the queue and burns the project's good will.
- `module purge` before loading: interactive shells and batch jobs do not share
  environments.
- `set -euo pipefail` in the script body; without it a failed download feeds a
  broken model into the next step.
- `mkdir -p logs` before submitting, or SLURM silently writes to the submit dir.

## Daily commands

```bash
sbatch job.sh                       # submit
squeue -u $USER -o "%.10i %.9P %.20j %.8T %.10M %.6D %R"
squeue -A p079                      # everything the project is running
scancel <jobid>                     # release the GPU when done
scontrol show job <jobid>           # full detail: reason, exit code, node
sinfo -s                            # partitions and their state
sacct -j <jobid> --format=JobID,State,Elapsed,MaxRSS,ExitCode
seff <jobid>                        # CPU/memory efficiency after it ends
```

`squeue` state `PD` with reason `Resources` means waiting; `QOSMaxGRESPerUser` or
`AssocGrpGRES` means the p079 GPU quota is saturated — cancel something, do not
resubmit.

## Debugging failed jobs

Work in this order; each step narrows the search.

1. `scontrol show job <id>` → `Reason` and `ExitCode`.
2. `sacct -j <id> --format=JobID,State,ExitCode,Elapsed,MaxRSS,ReqMem`.
3. Read the `.err` file **first**, then `.out`. Most failures are in `.err`.
4. Exit code 137 → OOM (killed) or timeout; 1 → the script's own error; 127 →
   command not found (module not loaded); 143 → SIGTERM from `scancel` or walltime.
5. Job vanished from `squeue` and never ran → check the mail from SLURM, usually a
   quota or a malformed `#SBATCH` directive.
6. Interactive reproduction: `srun -A p079 -p <partition> --gres=gpu:mi210:1 -t 00:30:00 --pty bash`.

## AMD MI210 constraints

- Architecture `gfx90a`. PyTorch/ROCm wheels must target it; CUDA wheels will not run.
- No FP8/MXFP4. Use BF16, FP16, INT4 or GGUF.
- 1 GPU = 64 GB HBM, 4 GPUs = 256 GB. A model that needs more does not fit, and
  sharding across 4 GPUs only works with `llama.cpp` split mode (experimental here).
- Check `rocm-smi` on the node before assuming the GPU is visible; `rocminfo`
  confirms `gfx90a` is detected.

## Serving models (Ollama / vLLM)

- Bind to `127.0.0.1` inside the job, then `ssh -L <port>:localhost:<port>` from
  the laptop. Never `0.0.0.0`, never a public port.
- `ollama serve` runs in the foreground: start it with output redirected inside the
  batch script, never in the login shell.
- One model at a time per GPU; warm it and smoke-test before declaring the deploy
  done.
- Keep the tunnel port stable across sessions (document it) so the OpenAI-compatible
  provider config in OpenCode does not need editing each time.

## Data transfer

```bash
rsync -avP --exclude 'logs/' ./ user@yuca.unison.mx:~/project/     # push
rsync -avP user@yuca.unison.mx:~/project/results/ ./results/       # pull
scp model.gguf user@yuca.unison.mx:~/models/
du -sh ~                                                            # 100 GB cap
```

- `$HOME` is 100 GB and shared across everything: large model weights belong in
  the project/scratch area if one exists, not in `~`.
- Pull logs and metrics back, not the weights.
- A transfer over the login node is fine; a transfer *from* a compute node needs
  `srun` or a reverse tunnel.

## Account shield (non-negotiable)

1. Never write the Yuca password into chat, docs, logs, scripts or commits. It
   lives only in the private `origen-correos/` folder; if pasted anywhere, move it
   to Windows Credential Manager (`cmdkey`) and rotate.
2. `-A p079` on every submission.
3. Respect the quotas; request extensions by email, never by oversubscribing.
4. No idle GPU holds: `scancel` the moment the work is done.
5. Every experiment leaves a row in `bitacora/uso-p079.md` (date, JobID,
   GPU-hours, model, result). No row means it did not happen.

