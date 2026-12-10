# ADR-004 — ROCm training backend on ACARUS

- **Status:** ACCEPTED
- **Date:** 2026-11-11
- **Evidence:** EXTERNAL (ROCm compatibility matrix, tool docs) + EXTERNAL our own hardware inventory
- **Related:** ADR-009

## Context

ACARUS/Yuca nodes run AlmaLinux 9.4, kernel 5.14, ROCm 7.2.2 (6.4.3 also
installed) on 2× MI210 = `gfx90a` (CDNA2, wave64). PyTorch must be a ROCm build;
`torch.cuda` is the HIP API surface. There is no CUDA and no NVLink.

## Alternatives

| Stack | gfx90a | Maturity | Fits our budget | Verdict |
|---|---|---|---|---|
| PyTorch ROCm + plain DDP | official | high | yes | **default** |
| PyTorch ROCm + FSDP | official | medium | yes | optional for ≥1.1B |
| DeepSpeed ZeRO | works on ROCm | medium | heavy install, version pinning pain | rejected for now |
| Megatron-LM | ROCm forks exist | low on gfx90a | needs ≥8 GPUs to be worth it | rejected |
| OLMo-core | CUDA-first | ⚠️ unverified on ROCm | — | reference only |
| nanotron | CUDA-first | ⚠️ unverified | — | reference only |
| JAX/ROCm | exists | ecosystem gap for our tooling | — | rejected |

## Evidence

- ROCm 7.2.2 compatibility matrix lists the validated PyTorch builds per ROCm
  release (`rocm-compat`); MI210 is supported as gfx90a, but "supported" means
  the wheel runs, not that every kernel is tuned.
- Our own inventory (`acarus39`) records ROCm 7.2.2, HIP 7.2.x, AMD Clang 22,
  OpenMPI, and the absence of FP8/MXFP4.
- ACARUS's 2-GPU measurement (`acarus21`) shows 54.48 → 62.20 tok/s (+2.2%),
  consistent with PCIe-bound collectives and no P2P.

## Decision

1. **PyTorch ROCm wheel matching the site's ROCm version**, never a CUDA wheel,
   never a self-built torch.
2. **DDP over RCCL** for 1–2 GPUs on one node; `nccl` backend string is correct
   on ROCm because RCCL implements it.
3. **FSDP only when a model does not fit one GPU** (i.e. ≥1.1B with optimizer
   state), behind the same launcher flag `--sharding fsdp`.
4. **No DeepSpeed, no Megatron, no framework that requires building against
   CUDA headers.**
5. **bf16 only**; fp16 is available but not default; FP8 is unavailable on this
   silicon and must never appear in a config.

## Justification

DDP+FSDP inside PyTorch is the only stack that is officially supported, needs no
extra build, and is maintained by the same people who ship the ROCm wheels. Every
alternative adds a build step that will break at the worst moment on a shared
cluster.

## Risks

- ROCm wheel/torch version drift between login and compute nodes → the SLURM
  scripts pin `python -m torch.utils.collect_env` output into the job log.
- RCCL collectives on 4 GPUs across 2 nodes are unmeasured → Phase 0 communication
  micro-benchmark (small, ≤10 min, requires authorisation).

## Consequences

- `common.sh` refuses to start if `torch.version.hip` is empty.
- No `nccl`-specific tuning knobs are used; environment variables are documented
  but not required.

## Reconsideration triggers

1. FSDP on ROCm shows numerical instability in Phase D.
2. A second GPU node becomes reachable and multi-node scaling matters.
