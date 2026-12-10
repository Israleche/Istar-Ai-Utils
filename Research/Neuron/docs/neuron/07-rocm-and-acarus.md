# 07 — ROCm and ACARUS

Hardware inventory source of truth: `S:\Proyectos\IstarDeploy-ACARUS\docs\39-hardware-actual.md`
(read 2026-11-11). Measured inference/decode references: docs 21, 38.
Compatibility details: `research/notes/05-rocm-stack.md`. Decisions: ADR-004,
ADR-009.

## 1. The silicon

| Spec | Value |
|---|---|
| GPUs | 2 × MI210 per GPU node; 6 GPU nodes (01–06) |
| VRAM | 64 GiB per GPU (128 GiB per node) |
| Architecture | CDNA2, `gfx90a`, wave64 |
| Peak bf16 | 181 TFLOPS (no FP8/MXFP4) |
| HBM2e | ~1.3 TB/s per GPU |
| Host | 2 × EPYC 9224 (48c, 8 NUMA domains, ~983 GiB RAM) |
| Interconnect | PCIe 4.0; one GPU per socket; **no xGMI/P2P** |
| Software | AlmaLinux 9.4, kernel 5.14, ROCm 7.2.2 (+6.4.3), HIP 7.2.x, AMD Clang 22 |

Software landscape (⚠️ = unvalidated on gfx90a for our exact stack): PyTorch ROCm
(official, required), FSDP (works, we use it only ≥1.1B), RCCL (via `nccl`
backend string), llama.cpp HIP (official HIP backend), vLLM ROCm (official
backend), FlashAttention forks (community, ⚠️), AITER (tuned for CDNA3/4 —
gfx90a is **not** the target, ⚠️), SGLang ROCm (narrower, ⚠️), Triton on ROCm
(functional per-op, GDN/KDA kernels unvalidated, ⚠️).

## 2. What is measured vs assumed

| Claim | Status |
|---|---|
| MI210 bandwidth ≈1.3 TB/s | measured (docs/39) |
| 2-GPU decode gain ≈+2.2% (54.48→62.20 tok/s) | measured (job 2111540) |
| tmpfs vs Lustre IO effect ×7.8 | measured, inference only |
| 25% MFU for our trainer | **assumption** — Phase B1 |
| 4-GPU scaling ≥3.4× | **unknown** — Phase B5 |
| Launch overhead ~4 µs | assumption — Phase B2 |
| GDN kernel within 20% of SDPA | **unknown** — Phase B6 |
| Cross-node RDMA/fabric behaviour | **uncharacterised** |

## 3. NUMA

8 domains, 6 CPUs each (0–5 … 42–47), ~512 GB per socket, local distances ~10–12,
inter-socket ~32. Implications for our workload: GPU 0 and GPU 1 live on
*different* sockets, and `common.sh` already pins jobs with
`numactl --cpunodebind=0 --membind=0` (`NEURON_NUMA_PREFIX`) and keeps
`TMPDIR` node-local. An un-pinned run crosses the inter-socket link for every
batch — that is the single most predictable performance mistake on this cluster.

## 4. Quoted peak vs achievable

181 TFLOPS is the marketing ceiling. Our realistic training target is 20–30% MFU
at Nano size → **36–54 TFLOPS effective** (ANALYTICAL until Phase B1 replaces it).
Do not compare our runs with MI300X numbers anywhere in this repo.

## 5. Operational rules

- No SLURM job is submitted without explicit authorisation; scripts are templates.
- 4-GPU runs only with `NEURON_ALLOW_4GPU=1` and after Phase B5.
- Home (100 GB) holds nothing but small metadata; shards live in Lustre (2 TB);
  tmpfs is scratch, never an archive.
- Node states are volatile: re-check `sinfo` before any dispatch; 05 drain/06 down
  at the last check.
- No modification of the ROCm stack, no global npm/pip installs, no sudo.

## 6. Compatibility matrix (summary)

Full matrix in `research/notes/05-rocm-stack.md`. The decisive rows for us:
PyTorch ROCm ✔ (required), RCCL via NCCL API ✔, SDPA ✔ (backend selection to be
confirmed), llama.cpp HIP ✔ (to build locally), vLLM ROCm ✔ (serving),
AITER ✖/⚠️ (CDNA3/4 focus), Triton GDN/KDA ⚠️ unverified, DeepSpeed ✖ (rejected),
Megatron ✖ (rejected), OLMo-core/nanotron ⚠️ reference-only.
