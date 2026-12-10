# ADR-009 — Distributed training topology

- **Status:** ACCEPTED
- **Date:** 2026-11-11
- **Evidence:** EXTERNAL (own 2-GPU measurement) + ANALYTICAL

## Context

ACARUS gives us up to 4 MI210, two per node, with **no P2P** between the two GPUs
in a node (PCIe 4.0, one GPU per socket) and **no measured inter-node
interconnect**. That is an unusual topology: within a node the two GPUs sit on
different NUMA domains, and across nodes everything goes over the fabric.

## Alternatives

| Strategy | Needs | Expected scaling here | Verdict |
|---|---|---|---|
| Single GPU | — | 1.0× | baseline |
| DDP, 2 GPUs, 1 node | RCCL over PCIe | ~1.8× (assumed) ⚠️ unverified | **default** |
| DDP, 4 GPUs, 2 nodes | RCCL over fabric | unknown, likely <3.5× | **Phase 0 measure** |
| FSDP (ZeRO-3 style), 2–4 GPU | sharded params | memory win, comm cost | for ≥1.1B |
| Tensor parallel | frequent all-reduce per layer | poor without NVLink | rejected |
| Pipeline parallel | micro-batch scheduling | latency-bound at small scale | rejected |
| ZeRO-2 (optimizer sharding) | — | same as FSDP at this size | not needed |

## Evidence

- The only measurement we have is decode: 54.48 tok/s on 1 GPU vs 62.20 on 2
  (**+2.2%**) in job 2111540 (`acarus21`). That is an *inference* result and it
  tells us the collectives are slow, not how training scales. It is the reason TP
  is off the table: per-layer all-reduce over PCIe without P2P is a known loser.
- ACARUS inventory (`acarus39`) confirms no xGMI/P2P and 8 NUMA domains.
- Nemotron's +3–6× is inference on NVIDIA with NVLink-class interconnect
  (`nemotron-nano2`) — not transferable evidence.

## Quantitative analysis (ANALYTICAL)

For Nano (305M, 3.6 GB of AdamW state), a single GPU holds everything with room
to spare: DDP duplicates the state on both GPUs, which is wasteful but harmless
at this size. FSDP would shard it to 1.8 GB per GPU and add an all-gather per
layer — a bad trade below ~1.1B.

Gradient all-reduce volume per step at 305M in bf16 = 610 MB. Over PCIe 4.0 x16
(~25 GB/s bidirectional effective) that is ~24 ms per step if unsaturated; at
micro-batch 8192 tokens and ~0.15 s/step of compute, the overlap should hide
most of it. **This is an estimate; it must be measured.**

## Decision

1. **1 GPU for development and all ablation phases** (C/D).
2. **DDP on 2 GPUs (one node) for the first real runs.** Both GPUs on the same
   node avoids the unmeasured fabric entirely.
3. **FSDP only for ≥1.1B**, behind `--sharding fsdp`.
4. **4-GPU runs require `NEURON_ALLOW_4GPU=1`** and a preceding communication
   micro-benchmark; `train_distributed_4gpu.sh` refuses to start otherwise.
5. **No tensor or pipeline parallelism**, ever, on this hardware.

## Justification

DDP on one node is the only configuration where the communication path is
plausibly fast and the failure modes are known. Everything else spends our scarce
quota on an interconnect we have not characterised.

## Risks

- Cross-node 4-GPU runs may be slower than 2× single-node — the guard exists
  precisely because we do not know.
- NUMA: the dataloader workers must be bound to the socket of their GPU, or the
  host-to-device path crosses a socket boundary. `common.sh` exposes the CPU
  affinity; binding is a Phase 0 task.

## Consequences

- Scaling efficiency is reported as a measured number or `NOT_MEASURED`, never
  assumed in a roadmap.
- `trainer_distributed.py` implements DDP + optional FSDP and nothing else.

## Reconsideration triggers

1. Phase 0 shows 4-GPU scaling ≥3.4× → use 4 GPUs for long runs.
2. A second node with a fast interconnect appears.
