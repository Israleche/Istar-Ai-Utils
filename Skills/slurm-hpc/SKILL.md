---
name: slurm-hpc
description: 'SLURM on ACARUS (UNISON): 2FA SSH connection and tunnels, sbatch/squeue/scancel/sinfo/sacct workflows, annotated job-script anatomy, resource requests, array jobs with throttling, dependency chains, checkpoint/requeue, failed-job debugging, AMD MI210 (gfx90a) ROCm constraints, p079 quota hygiene, model serving and data transfer. Use when submitting, debugging or tuning cluster jobs, allocating GPUs, serving models or moving files on Yuca. Not for general shell scripting (shell) or administering the local machine (system-admin).'
---

# SLURM HPC (ACARUS)

Cluster: Yuca (UNISON), project p079, AMD Instinct MI210.

## Cluster facts (snapshot)

| Item | Value |
|---|---|
| Login host | `yuca.unison.mx` (`148.225.111.153`) |
| Account | user `ireyes`, project/account **`p079`** |
| Auth | user → 2FA (Google Authenticator) → password |
| Web | `http://yucaood.acarus.unison.mx` (Open OnDemand: shell, files, Jupyter) |
| Quotas | 500 CPU cores · 4 GPUs · 7-day walltime · 100 GB `$HOME` |
| GPU | AMD Instinct MI210, 64 GB HBM each, `gfx90a` / CDNA2 — no FP8, no MXFP4 |
| Quota extensions | email `carmen.heras@unison.mx` |
| Local checkout | `$env:ACARUS_DEPLOY_DIR` (IstarDeploy-ACARUS; if unset, locate it, never guess). Docs inside: `README.md`, `docs/05-uso-hpc-slurm.md`, `docs/09-mi-acceso-yuca.md`, `docs/10-resumen-acceso-y-capacidades.md`, `bitacora/uso-p079.md` |

Everything above is a snapshot: partition names, gres names, modules, ROCm version, quotas and GPU visibility drift. Recheck before relying on any of it:

```bash
sinfo -s                                 # partitions and state
sinfo -o "%P %G %l %c %m"                 # per partition: gres, max time, CPUs, RAM
scontrol show partition <name>           # DefMemPerCPU, MaxTime, QOS, TRES
module avail 2>&1 | less                  # toolchains and the ROCm version
squeue -A p079                           # what the project is running
sshare -A p079 -l                        # fairshare, shares and limits
du -sh ~                                 # home usage against the 100 GB cap
rocminfo | grep gfx; rocm-smi             # on a compute node, never the login node
```

## Connect (2FA + tunnel)

The 2FA prompt happens once per new SSH connection. A control socket makes every later `ssh`, `scp`, `rsync` and `-L` tunnel reuse it:

```bash
# ~/.ssh/config
Host yuca
    HostName yuca.unison.mx
    User ireyes
    ControlMaster auto
    ControlPersist 10m
    ServerAliveInterval 60
```

```bash
ssh yuca                                  # 2FA once, opens the master
ssh -O check yuca                         # is the master alive?
ssh -O exit yuca                          # close it (ends the 2FA window)
ssh -N -L 11434:localhost:11434 yuca       # tunnel for a served model
```

## Job script anatomy

```bash
#!/bin/bash
#SBATCH -A p079                    # ALWAYS. No exceptions.
#SBATCH -J train-qwen              # job name -> %x in the log paths
#SBATCH -p <partition>             # from `sinfo -s`; never guess
#SBATCH -N 1                      # one node: the 4 MI210s live there
#SBATCH -n 1                      # tasks; 1 for a single training process
#SBATCH -c 8                      # CPUs per task: dataloader workers + tokenizer
#SBATCH --gres=gpu:1               # GPUs only while computing; typed form gpu:mi210:1 if the gres name says so
#SBATCH --mem=64G                 # HOST RAM, not VRAM
#SBATCH -t 04:00:00               # expected runtime + margin, never the 7-day max by inertia
#SBATCH -o logs/%x-%j.out         # mkdir -p logs first
#SBATCH -e logs/%x-%j.err         # most failures are here, not in .out
#SBATCH --requeue                 # preemptible partitions only; pair with checkpointing
#SBATCH --signal=B:USR1@300       # 5 min before walltime: checkpoint, then exit

set -euo pipefail
module purge
module load <toolchain>           # exact name from `module avail`

cd "$SLURM_SUBMIT_DIR"
srun <command>
```

Before submitting: `bash -n job.sh` (syntax) and `sbatch --test-only job.sh` (validates partition, limits and resources without queueing).

## Sizing the request

| Resource | Measure first | Request |
|---|---|---|
| Time (`-t`) | walltime of a smoke run | measured + 20-30%; add `--time-min` if a long wait for backfill |
| Host RAM (`--mem`) | `sacct` `MaxRSS` of the smoke run | ~1.3x MaxRSS; `--mem-per-cpu` if the job scales with `-c` |
| GPUs (`--gres`) | what the engine actually uses | the minimum; 1 unless the model is sharded |
| CPUs (`-c`) | dataloader workers + 2 | 4-8 per GPU is the usual sweet spot |

- Over-requesting delays the start; under-requesting kills the job. After every run compare `seff`/`sacct` with the request and adjust.
- `--mem=0` means all memory on the node: only for an exclusive allocation you really fill.
- GPU requests: `--gpus=1` is shorthand for `--gres=gpu:1` on current Slurm, but a typed gres (`gpu:mi210:1`) may be required. Confirm the exact name with `sinfo -o "%P %G"` and `scontrol show node <node> | grep -i gres`. Requesting a GPU in a CPU-only partition fails at submit.
- Never compute on the login node: it is for submitting, transferring and editing.

## Daily commands

```bash
sbatch job.sh
squeue -u $USER -o "%.10i %.9P %.20j %.8T %.10M %.6D %R"
squeue -A p079                          # everything the project runs
squeue --start -j <jobid>               # scheduler's start estimate
scancel <jobid>; scancel <arrayid>_3; scancel -u $USER
scontrol hold <jobid>; scontrol release <jobid>
sinfo -s
seff <jobid>
```

`squeue` reason codes: `Priority` = waiting its turn; `Resources` = nodes busy; `Dependency` = a parent job is not done; `AssocGrpGRES` / `QOSMaxGRESPerUser` = the p079 GPU quota is saturated → cancel something, do not resubmit.

## Interactive sessions

```bash
salloc -A p079 -p <partition> --gres=gpu:1 -c 8 -t 01:00:00
srun -A p079 -p <partition> --gres=gpu:1 -t 00:30:00 --pty bash   # direct shell on the node
```

Inside the allocation: `rocm-smi`, `python -c "import torch; print(torch.cuda.is_available())"`, a tiny smoke test. `exit` returns the node and the GPU immediately. Use `salloc`/OnDemand for Jupyter, never the login node.

## Array jobs with throttle

```bash
#!/bin/bash
#SBATCH -A p079
#SBATCH --array=1-12%4            # 12 tasks, at most 4 running at once
#SBATCH -o logs/%A_%a.out        # %A array id, %a task id
#SBATCH -p <partition>
#SBATCH -t 01:00:00

set -euo pipefail
SEED=$SLURM_ARRAY_TASK_ID
python train.py --seed "$SEED"
```

Chaining and control:

```bash
jid=$(sbatch --parsable preprocess.sh)
sbatch --array=1-12%4 --dependency=afterok:$jid train.sh   # waits for the whole array
sbatch --dependency=afterany:$jid cleanup.sh              # runs even if the parent failed
sbatch --dependency=afternotok:$jid alert.sh              # only on failure
sbatch --kill-on-invalid-dep=yes ...                      # fail fast instead of waiting forever
squeue -r -j <arrayid>                                     # per-task state
```

The throttle (`%4`) keeps at most 4 tasks running: with 1 GPU per task, 12 at once would just queue on the GPU quota; CPU tasks would flood the node. A `PD` job with reason `DependencyNeverSatisfied` means a parent failed: cancel it.

## Checkpoint and requeue

Long jobs on a preemptible or shared partition should survive losing the node:

```bash
#SBATCH --requeue
#SBATCH --signal=B:USR1@300          # USR1 to the batch shell, 300 s before walltime
trap 'save_checkpoint; exit 99' USR1 # then requeue or restart from the checkpoint
```

- On start, the script checks for a checkpoint and resumes (`--resume` flag of the trainer, `torch.load`, llama.cpp state); without that, requeue only repeats the job from scratch.
- `scontrol requeue <jobid>` requeues manually; `--no-requeue` disables it.
- Exit 99 by convention means "checkpoint saved, requeue me": the script (or its wrapper) calls `scontrol requeue $SLURM_JOB_ID`; a plain exit 99 just marks the job `FAILED`.

## Debugging failed jobs

Work in this order; each step narrows the search.

```bash
scontrol show job <id>          # Reason, ExitCode, NodeList, RunTime
sacct -j <id> --format=JobID,JobName%20,State,ExitCode,Elapsed,Timelimit,ReqMem,MaxRSS,NodeList
sstat -j <id> --format=JobID,MaxRSS,MaxVMSize,AveCPU     # while it still runs
seff <id>                       # CPU/memory efficiency after it ends
```

1. `State` and `ExitCode` from `sacct` (format `code:signal`; `0:9` = killed by signal 9).
2. Read the `.err` file first, then `.out`.
3. Each `srun` is a step (`<id>.0`, `<id>.1`): the failing step shows which command died.
4. Reproduce interactively in `srun --pty` with the same module and a small input.

| State | Meaning | Action |
|---|---|---|
| `TIMEOUT` | hit `-t` | checkpoint + longer `-t`, or `--signal` |
| `OUT_OF_MEMORY` | host RAM exceeded (not VRAM) | raise `--mem` or fix the leak; compare `MaxRSS` vs `ReqMem` |
| `NODE_FAIL` | node died | resubmit; if the same node repeats, open a ticket |
| `CANCELLED` | `scancel` or walltime | check who/why in `scontrol show job` |
| `PREEMPTED` | scheduler requeued it | needs `--requeue` + checkpointing |
| `FAILED` | the script returned non-zero | read `.err` and the exit code |

| Exit | Usual cause |
|---|---|
| 0 | success |
| 1 | the script's own error (`set -e` caught it) |
| 2 | bad arguments / usage |
| 126 | file not executable |
| 127 | command not found: module not loaded |
| 130 | Ctrl-C |
| 137 (128+9) | SIGKILL: OOM killer or `scancel --signal=KILL` |
| 143 (128+15) | SIGTERM: walltime or `scancel` |

Job vanished from `squeue` and never ran: read the SLURM mail; usually a quota, a malformed `#SBATCH` or a rejected partition.

## AMD MI210 (gfx90a)

```bash
rocminfo | grep -E 'Marketing Name|gfx'          # confirms gfx90a is visible
rocm-smi --showproductname --showmeminfo vram --showuse
hipcc --offload-arch=gfx90a ...                  # HIP builds must target it
python -c "import torch; print(torch.version.hip, torch.cuda.is_available())"
```

- Architecture `gfx90a` / CDNA2. PyTorch/ROCm wheels must match the ROCm module version and target it; CUDA wheels never run.
- No FP8, no MXFP4. Use BF16, FP16, INT4 or GGUF; FP64 is where MI210 is strong.
- 1 GPU = 64 GB HBM, 4 = 256 GB. A model that needs more does not fit; sharding across 4 works with llama.cpp split mode (scales poorly here).
- Inside a multi-GPU allocation pin with `HIP_VISIBLE_DEVICES` or `ROCR_VISIBLE_DEVICES`; check `rocm-smi` on the node before blaming the code.

## Serving models (Ollama / vLLM)

- Bind to `127.0.0.1` inside the job and `ssh -L <port>:localhost:<port> yuca` from the laptop. Never `0.0.0.0`, never a public port.
- `ollama serve` runs in the foreground: start it from the batch script with output redirected, never in the login shell. Set `OLLAMA_MODELS` outside `$HOME`.
- One model per GPU; warm it and smoke-test (`curl localhost:<port>/v1/models`) before declaring the deploy done.
- Keep the tunnel port stable so the OpenAI-compatible provider config does not need editing every session.

## Data transfer

```bash
rsync -avP --partial ./ yuca:~/project/                  # push (uses the control socket)
rsync -avP --partial yuca:~/project/results/ ./results/  # pull
rsync -avP --dry-run --delete ./ yuca:~/project/         # preview a destructive sync
scp model.gguf yuca:~/models/
tar czf - ./dataset | ssh yuca 'tar xzf - -C ~/project'  # many small files
```

- `$HOME` is 100 GB shared by everything: weights and datasets belong in the project/scratch area if one exists, not in `~`. Pull logs and metrics back, not the weights.
- Transfers to/from the login node are fine; a transfer *from* a compute node needs `srun` or a reverse tunnel.
- Interrupt and resume: `rsync --partial --append-verify`; verify with `-c` or by size afterwards.

## Quota hygiene

```bash
du -sh ~; du -h --max-depth=1 ~ | sort -h
du -sh ~/.cache/* 2>/dev/null | sort -h     # huggingface, pip, torch...
squeue -A p079
sshare -A p079 -l
sacct -A p079 -S now-7days --format=JobID,JobName%20,Elapsed,AllocTRES%40 | head -20
```

- Keep caches and weights out of `$HOME` (`HF_HOME`, `OLLAMA_MODELS`, `PIP_CACHE_DIR`...); delete failed-run checkpoints once the result is pulled.
- Quotas are shared by the project: an idle 4-GPU hold blocks everyone. `scancel` the moment the work is done.
- Request extensions by email to `carmen.heras@unison.mx`; never oversubscribe.

## Account shield (non-negotiable)

1. `-A p079` on every `sbatch`, `srun` and `salloc`.
2. Never write the password or 2FA seed into chat, docs, logs, scripts or commits; Windows Credential Manager (`cmdkey`) only. Global rules: AGENTS.md.
3. No idle GPU holds; respect the quotas.
4. Every experiment leaves a row in `bitacora/uso-p079.md` (date, JobID, GPU-hours, model, result). No row means it did not happen.
