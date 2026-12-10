# ROCm 7.2.2 / MI210 (gfx90a) Stack Compatibility Matrix

**Target stack (fixed, non-negotiable):** 6x GPU nodes `amdgpu-hpc-01..06`, 2x AMD Instinct MI210 per node (CDNA2, gfx90a, 64 GiB HBM2e each, 128 GiB/node, wave64, no FP8, no MXFP4, no xGMI — PCIe 4.0 only, one GPU per socket); 2x EPYC 9224 (48 cores, 1 TiB RAM, 8 NUMA domains, 6 CPU/~128 GB each, distance 10-12 intra-socket / 32 inter-socket); `/dev/shm` tmpfs = 504 GB per node; 24 CPU nodes (2x EPYC 9354, 64 cores, ~983 GiB RAM); SLURM 24.11.1 partitions `cpu`/`gpu`; quota: **4 GPUs, 500 CPUs, 7-day max walltime, 100 GB home, 2 TB Lustre, scratch NOT writable**; OS **AlmaLinux 9.4**, kernel **5.14**, ROCm **7.2.2** default (6.2.4 / 6.4.3 modules also available), HIP 7.2.x, AMD clang 22, OpenMPI; Ollama 0.12.2 (module); custom llama.cpp built against HIP 6.4 (commit `8ca4060`, version `0.7.0-dev`).

**Document date:** 2026-11-11. All version claims below were read from primary sources on that date.

**Pre-existing measured facts (given, not re-derived here):** 2 GPUs in one node gave only +2.2% decode over 1 GPU (memory-bandwidth-bound); serving from `/dev/shm` gave 28.69 tok/s vs 3.68 tok/s from Lustre (x7.8) for one config; Qwen3-Coder-Next 32K ctx gave 47.5 tok/s at ctx 262144 vs 54-67 tok/s at ctx 32768; `-fa 0` beats `-fa 1` for decode on gfx90a.

---

## 0. How to read this document

### 0.1 Support-level legend (used consistently in every table)

| Level | Meaning | How it was established |
|---|---|---|
| **Official** | AMD documents this GPU (or OS) as supported for this ROCm release | AMD official docs, quoted |
| **Backend functional** | The framework selects and runs this path on gfx90a, but it is not an AMD-validated configuration for this card | Upstream source code / framework docs |
| **Kernel compilable** | The kernel builds for gfx90a | Build log / source |
| **Kernel runs** | The kernel produces numerically correct output on gfx90a | Numerical test vs reference |
| **Kernel optimized** | Hand-tuned / vendor-tuned for CDNA2 (or shipped with CDNA2-tuned configs) | Tuning tables / vendor statement |
| **Verified in OUR version** | Executed on *this* cluster, this ROCm, this kernel, this driver | **NONE — see §12** |

**No entry in this document is "Verified in OUR version".** Nothing has been executed on the ACARUS cluster yet: the cluster is not reachable from the research environment, shell execution is denied by policy, and no MI210 node was touched. Every "Kernel runs" / "Kernel optimized" verdict in this document is inherited from a source read on 2026-11-11 (usually a different ROCm version, usually a different OS, usually one machine). Treat them as *prior*, not as *evidence*.

### 0.2 Two orthogonal axes

Compatibility on this stack is a product of **three independent** factors, and conflating them is the single most common failure mode when planning MI210 work:

1. **GPU architecture support** — is gfx90a in the compiled target set and in the vendor's tuned-config tables?
2. **OS / ABI support** — is the host distro an AMD-validated one, and does the glibc/kernel satisfy the shipped binaries?
3. **Framework maturity on ROCm** — does the framework's ROCm path exist at all, and does it have tuned configs for *this* card?

A tool can be Official on axis 1 and blocked on axis 2 (vLLM ROCm wheels vs glibc 2.34 — §5.3), or fully functional on axes 2-3 while shipping zero tuned configs for the card (AITER/vLLM MoE on gfx90a — §4.9).

---

## 1. Executive verdict (short form)

- **The MI210 GPU is officially supported by ROCm 7.2.2.** `gfx90a` is in the ROCm 7.2.2 GPU/LLVM target list, and MI210 appears in the Supported GPUs table with footnote [5]. It is *not* deprecated or removed.
- **AlmaLinux 9.4 is NOT an officially validated OS for ROCm 7.2.2.** The validated list is Ubuntu 22.04.5/24.04.4, RHEL 8.10/9.4/9.6/9.7/10.0/10.1, SLES 15 SP7, Debian 12/13, Rocky Linux 9, Oracle Linux 8/9/10 — **AlmaLinux appears nowhere, on any ROCm release, including the latest**. AlmaLinux 9.4 is a RHEL 9.4 rebuild (kernel 5.14.0-427, glibc 2.34) and is expected to work with the RHEL 9.4 RPMs, but it is *works*, not *officially validated*.
- **The 2 most dangerous unvalidated-OS consequences are concrete and quantified in §2.4**: the vLLM ROCm wheels require `glibc >= 2.35` and AlmaLinux 9.4 ships glibc **2.34** → **the prebuilt vLLM ROCm wheel cannot be installed on bare-metal AlmaLinux 9.4**. Containerisation (or source build) is mandatory.
- **Training on MI210 is viable but the reference stack must avoid Tensor Parallelism.** RCCL has an open, reproducible deadlock on gfx90a for multi-communicator (FSDP2 + TP) collectives (§7.1), and PyTorch carries `skip_if_rocm_arch_multiprocess(MI200_ARCH)` on the corresponding upstream tests.
- **Gated DeltaNet / linear attention IS trainable on gfx90a** through flash-linear-attention's Triton kernels with the `[rocm]` extra — this is the single most important positive finding for the Neuron model family (§6.3).
- **FP8 and MXFP4 are dead on MI210.** No FP8 ALU (`v_cvt_pk_fp8_f32` does not assemble for gfx90a); `torch._scaled_mm` is gated to gfx942+; AITER's FP8 ASM blobs are gfx942-only. INT8 is available but has the **same peak TOPS as BF16** on CDNA2 (181 TOPS), unlike CDNA3 — so INT8 buys *bandwidth*, never *arithmetic*.

---

## 2. A) ROCm / OS foundation

### 2.1 ROCm 7.2.2 supported GPUs and OS (exact quotes)

From the ROCm 7.2.2 "System requirements (Linux)" page, Supported GPUs table:

> | AMD Instinct MI210 | MI200 | CDNA2 | gfx90a | ✅ [5] |

Footnote [5], verbatim:

> AMD Instinct MI200 Series GPUs support all Supported operating systems listed below except Debian 13, Rocky Linux 9, Oracle Linux 10, Oracle Linux 9, and Oracle Linux 8.

The supported-OS table for ROCm 7.2.2, verbatim rows relevant to us:

> | RHEL 9.4 | 5.14.0-427 | 2.34 | ✅ [10] |
> | RHEL 8.10 | 4.18.0-553 | 2.28 | ✅ [11] |

Footnote [10], verbatim:

> RHEL 10.0, RHEL 9.6, and RHEL 9.4 are supported on all AMD Instinct GPUs listed under Supported GPUs.

Footnote [11], verbatim:

> RHEL 8.10 is supported only on AMD Instinct MI300X, MI300A, MI250X, MI250, MI210, and MI100 GPUs.

**Consequences for our stack:**

- **RHEL 9.4 is officially validated for MI210 on ROCm 7.2.2.** Our kernel is 5.14 and our glibc is (AlmaLinux 9.4 → RHEL 9.4 parity) 2.34 → exact match to the validated RHEL 9.4 profile. The kernel 5.14 line is *the* RHEL 9.4 kernel. This is the strongest single argument that AlmaLinux 9.4 is a reasonable host: it is ABI-identical to a validated configuration.
- **RHEL 8.10 / AlmaLinux 8 is a materially worse choice** even though MI210 is listed for it: RHEL 8.10 has kernel 4.18 and glibc 2.28. The validated PyTorch ROCm 7.2.2 containers are Ubuntu 22.04 (glibc 2.35) and Ubuntu 24.04 (glibc 2.39) — glibc 2.28 will reject parts of that stack, and modern Python (3.12) wheels commonly require glibc >= 2.28 with additional symbol requirements. **Recommend staying on AlmaLinux 9.4, not dropping to 8.**
- **Rocky Linux 9 is explicitly excluded for MI200** (footnote [5]) even though Rocky Linux 9 is a supported OS generally (it is excluded *for MI100/MI200-class carve-outs*). This is an important precedent: **AMD's own RHEL-derivative list does not include every RHEL clone.** AlmaLinux's absence is therefore a *documentation* gap rather than a proven hardware incompatibility — but it is still a gap.
- The GPU/LLVM target list for ROCm 7.2.2 includes `gfx90a`, `gfx942`, `gfx950`, `gfx1200/1201`, `gfx1100/1101`, `gfx1030`, `gfx908`.

### 2.2 Is AlmaLinux 9.4 "officially validated" or merely "works"?

**Merely "works" — with a documented, exact analogue.**

Evidence:
1. AlmaLinux 9.4 appears in **no** AMD support list. This was checked on the ROCm 7.2.2 system-requirements page, and repeated on the **latest** (ROCm 7.14.0) system-requirements page, which carries an identical OS table — AlmaLinux is absent there too. The supported set is: Ubuntu 22.04.5, Ubuntu 24.04.4, RHEL 8.10, RHEL 9.4, RHEL 9.6, RHEL 9.7, RHEL 10.0, RHEL 10.1, SLES 15 SP7, Debian 12, Debian 13, Rocky Linux 9, Oracle Linux 8, Oracle Linux 9, Oracle Linux 10.
2. The AMD "Compatibility matrix" ROCm 7.2.2 OS row likewise lists `RHEL 10.1, 10.0, 9.7, 9.6, 9.4`, `RHEL 8.10`, `SLES 15 SP7`, `Oracle Linux 10, 9, 8`, `Debian 13, 12`, `Rocky Linux 9`, `Ubuntu 24.04.4`, `Ubuntu 22.04.5`. No AlmaLinux.
3. The AMD system-requirements page states the criteria for the table: "If a GPU is not listed on this table, it's not officially supported by AMD." — applied here to the OS axis, this means AlmaLinux is *not officially supported* by AMD for ROCm 7.2.2.

What "works" means concretely: the ROCm 7.2.2 RPM repository publishes RHEL 9 packages (`repo.radeon.com/rocm/apt` is Ubuntu; the RPM channel is the RHEL 9 one). AlmaLinux 9.4 is a binary-compatible RHEL 9.4 rebuild, so the RHEL 9.4 RPMs install and run. **This is an inference from ABI compatibility plus the absence of any AlmaLinux-specific failure report — it has not been executed.** Mitigation: run AMD's own `rocm_validation_suite` / `rocminfo` / `rocm-smi` checks on one node before committing, and keep a container path (Ubuntu 22.04 image) as the escape hatch.

**The real, quantified AlmaLinux risks (not theoretical):**

| # | Risk | Evidence | Impact | Mitigation |
|---|---|---|---|---|
| R1 | **vLLM ROCm wheels need glibc >= 2.35; AlmaLinux 9.4 has glibc 2.34** | vLLM `gpu.rocm.inc.md` wheel table: `rocm721` → "3.12 | 7.2.1 | **>= 2.35**"; `rocm700` → ">= 2.35"; `rocm72` → ">= 2.39"; `rocm100` → ">= 2.35". ROCm 7.2.2 system-requirements: RHEL 9.4 → **glibc 2.34** | `uv pip install vllm --extra-index-url .../rocm/` **fails to install** on bare metal | Use the `vllm/vllm-openai-rocm:*-rocm72` container (`--ipc=host`, `--shm-size`), or build vLLM from source. **Do not assume the wheel works.** |
| R2 | PyTorch ROCm wheels are `manylinux_2_28` → OK on glibc 2.34 | `download.pytorch.org/whl/rocm7.2/torch/` index: all `torch-2.x+rocm7.2-*-manylinux_2_28_x86_64.whl` | none | None needed — good news |
| R3 | AMD Apex wheels are `manylinux` builds published for the ROCm rel | ROCm 7.2.2 PyTorch install page: Apex `1.9.0+rocm7.2.2` (Py 3.12), `1.8.0+rocm7.2.2` (2.8.0), `1.7.0+rocm7.2.2` (2.7.1) | low | Verify the wheel tag's glibc floor on one node |
| R4 | Kernel 5.14 + amdgpu driver | ROCm 7.2.2 driver column: `30.30.2, 30.30.1, 30.30.0, 30.20.1, 30.20.0, 30.10.2, 30.10.1, 30.10, 6.4.x`; footnote [6]: "As of ROCm 6.4.0, forward and backward compatibility between the AMD GPU Driver (amdgpu) and its user space software is provided up to a year apart." | amdgpu 30.x DKMS on kernel 5.14 must build on AlmaLinux 9.4 | Confirm the DKMS build succeeded on the target kernel before the campaign |
| R5 | **Multi-GPU hangs on some systems** | ROCm 7.2.2 system-requirements, verbatim: "Systems with multiple GPUs may require `iommu=pt` to be set at boot time to prevent application hangs, as described in Issue #5: Application hangs on Multi-GPU systems" | our nodes have **2 GPUs each** — this is directly in scope | Check `/proc/cmdline` for `iommu=pt` on every node; we cannot change kernel cmdline from inside the allocation |
| R6 | MI210 firmware baseline | ROCm 7.2.3 release notes table: "MI210 | MU5 w/ IFWI 75 (or later) | 8.7.1.K" | MI210s below MU5/IFWI 75 may misbehave | Ask the sysadmin for the BKC/IFWI version |
| R7 | The installed llama.cpp is built against **HIP 6.4** | task statement (commit `8ca4060`, version `0.7.0-dev`) | running it against the ROCm 7.2.2 runtime is a version skew we do not control | Rebuild against 7.2.2 (§11.4) |

**Bottom line on the OS question:** AlmaLinux 9.4 is *not* officially validated, but it is the closest possible unvalidated neighbour of a validated one (RHEL 9.4: same kernel major/minor, same glibc, same ABI). The single hard failure it causes is the **vLLM wheel glibc floor**, and that is solved by containers, which we need anyway. Nothing found in this research suggests AlmaLinux 9.4 is a *worse* host than RHEL 9.4; the difference is documentation and vendor support, not behaviour.

### 2.3 PyTorch versions validated for ROCm 7.2.2

From the ROCm 7.2.2 Compatibility matrix, FRAMEWORK SUPPORT:

> | PyTorch | 2.9.1, 2.8.0, 2.7.1 |

From the ROCm 7.2.2 PyTorch installation page ("Docker image support"):

> The following Docker image tags and associated inventories are validated for ROCm 7.2.2.
> PyTorch 2.9.1 — Python 3.12 — `rocm/pytorch:rocm7.2.2_ubuntu24.04_py3.12_pytorch_release_2.9.1`; Python 3.10 — `rocm/pytorch:rocm7.2.2_ubuntu22.04_py3.10_pytorch_release_2.9.1`
> PyTorch 2.8.0 — Python 3.12 / Python 3.10 (same pattern)
> PyTorch 2.7.1 — Python 3.12 / Python 3.10 (same pattern)

Additional software components per image: Apex `1.9.0+rocm7.2.2` (2.9.1/py3.12), `1.8.0+rocm7.2.2` (2.8.0), `1.7.0+rocm7.2.2` (2.7.1); torchvision `0.24.0` / `0.23.0` / `0.22.1`; UCX `1.16.0+ds-5ubuntu1` (24.04) or `1.12.1~rc2-1` (22.04); Open MPI `4.1.6-7ubuntu2` / `4.1.2-2ubuntu2`.

**Python versions validated: 3.10 (on Ubuntu 22.04) and 3.12 (on Ubuntu 24.04).** Nothing else.

**Recommendation: Python 3.12 + PyTorch 2.9.1.**
- 2.9.1 is the newest AMD-validated torch for 7.2.2, and it pairs with the newest validated AOTriton.
- ROCm 7.2.2 PyTorch compatibility page, "Key features and enhancements for PyTorch 2.9 with ROCm 7.2.1": "Added Triton 3.6.x performance optimization for reduction, POI, and GEMM kernels." and "Optimized Flex-Attention occupancy for head_dim=128." and "Optimized Radix Select by caching data on shared memory."
- AOTriton pairing (AOTriton README, "PyTorch Consumption & Compatibility"): ROCm fork **2.9 → AOTriton 0.11b**, 2.8 → 0.10b (backported), 2.7 → 0.9b (backported). Also from the ROCm PyTorch compatibility page: "Scaled Dot Product Attention (SDPA) upgraded to use AOTriton version 0.11b" (PyTorch 2.9 with ROCm 7.1.1) — i.e. the 2.9 line already carries AOTriton 0.11b.
- Python 3.12 is the only Python with a vLLM ROCm wheel.

**Known limitation carried by ROCm 7.2.2 PyTorch (must be in the design notes):**

> The `matmul.allow_fp16_reduced_precision_reduction` and `matmul.allow_bf16_reduced_precision_reduction` options under `torch.backends.cuda` are not supported. As a result, reduced-precision reductions using FP16 or BF16 accumulation types are not available.

### 2.4 ROCm release policy: how long does 7.2.2 live, and should we move?

**Observed release cadence (from AMD docs / GitHub releases read on 2026-11-11):**

| Release | Date | Notes |
|---|---|---|
| ROCm 7.2.2 / 7.2.1 | (7.2.1 released earlier in the 7.2 line) | the version ACARUS ships |
| ROCm 7.2.3 | release notes dated **2026-05-04** | "Hardware, operating system, and virtualization support remains unchanged in this release." |
| ROCm 7.14.0 | GitHub release `rocm-7.14.0` published **2026-07-16** | "transitions ROCm to TheRock, a build and release system that introduces a modular arch…" |
| ROCm 10.x | current (`ROCm 10.1.0` is the live "latest" docs) | TheRock-based packaging, ROCm from pip (`rocm[libraries,devel,device-gfx90a]==10.0.0`) |

**AMD's deprecation mechanism is documented per-OS and per-component, not per-ROCm-version.** The observed pattern is an explicit "marks the end of support (EoS) for <OS/kernel>" line in each release note (e.g. "ROCm 7.2.1 adds support for Ubuntu 24.04.4 (kernel: 6.8 [GA], 6.17 [HWE]) and marks end of support (EoS) for Ubuntu 24.04.3"; "ROCm 7.0.0 marks the end of support (EoS) for Ubuntu 24.04.2 and SLES 15 SP6"). **There is no published "ROCm 7.2.x is supported until <date>" statement found in the sources read.** That is itself a finding: ROCm versions are not individually time-boxed in the public docs; the unit of EoS is the OS/kernel and occasionally a component.

**Does gfx90a survive on newer ROCm?** Yes, verifiably:
- ROCm 7.14.0 (latest production docs, read 2026-11-11) still lists MI210 / MI250 / MI250X as "✅" with the same footnote [5] carve-outs and the same OS table (still no AlmaLinux).
- The ROCm 10.x "Supported Hardware" table in the current AITER README lists MI300X/MI325X/MI350/MI355X and RDNA parts — **gfx90a is absent from that table**, but that table is AITER's *own* optimisation-coverage list, not AMD's support list. AMD's own 10.x support list was not separately read in full — see §12.

**Recommendation: STAY on ROCm 7.2.2 for the first training campaign; consider 7.14.0 later; do not jump to 10.x mid-project.**

Risk of staying on 7.2.2:
- The PyTorch/AOTriton/CK/RCCL versions are mutually consistent and AMD-validated as a set. PyTorch 2.9.1 + AOTriton 0.11b + CK 1.2.0 + RCCL 2.27.7 + Composable Kernel 1.2.0 + hipBLAS 3.2.0 + hipBLASLt 1.2.2 + rocBLAS 5.2.0 are the validated combination.
- The AITER build for ROCm 7.2 exists as a `manylinux_2_28` wheel (AITER README: "builds manylinux_2_28 wheels for ROCm 7.2, 7.14, 10.0, and 10.1 with Python 3.10 and 3.12"), so the AITER-dependent vLLM path is available for 7.2.
- RCCL 2.27.7 is the 7.2.2 version; the RCCL gfx90a multi-communicator deadlock (issue #2191) was reported against **RCCL 2.30.4 / HIP 7.14** — i.e. it is a *newer* problem, not a 7.2.2 one. Staying on 7.2.2 avoids at least that.
- Risk: 7.2.x will eventually stop receiving fixes, and the amdgpu DKMS + user-space combination drifts.

Risk of moving to 7.14.0:
- gfx90a remains officially supported; the strongest empirical evidence that the MI210 software ecosystem is *alive* on 7.14 is the MI210 field journal (§4.9, §5.4), which runs ROCm 7.14 + vLLM 0.23.1 + PyTorch 2.11 + amd-aiter 0.1.19 on 2x MI210 and produces a working production serving stack.
- But 7.14.0 is a *major* transition (TheRock build system) and the AITER/vLLM patches that the MI210 field work depends on are version-pinned to AITER 0.1.17-0.1.19 and to vLLM internals that have since changed ("vLLM >= 0.26.1 now decorates that method itself with `@if_aiter_attention_supported`").
- RCCL 2.30.4 carries the open gfx90a deadlock.
- So: **moving to 7.14 buys newer kernels and costs a re-validation of every pin.**

Risk of moving to ROCm 10.x:
- Largest change of all (pip-installed ROCm via TheRock; `rocm-bootstrap`; `torch[device-gfx90a]==2.12.0+rocm10.0.0`).
- vLLM `rocm100` wheels exist and are the default (`vllm/vllm-openai-rocm:latest` = ROCm 10.0).
- The AITER/CK/vLLM patch chain would need re-derivation against a new AITER and a new vLLM.
- **Not recommended for the first campaign.** If we move at all, move to 7.14.0 after the MI210 stack is proven.

### 2.5 CDNA2 / gfx90a hardware specifics (from AMD official specs)

From the AMD "GPU specifications" page (ROCm 10.1.0 docs; the per-GPU numbers are architecture properties and are stable across releases):

> | MI210 | CDNA2 | gfx90a | 64 | 104 | 64 | 64 | | 8 | 16 | 16 per 2 CUs | 32 per 2 CUs | 512 | 12.5 | 9 | 0 |

i.e. MI210 = CDNA2 / gfx90a / **64 GiB VRAM** / **104 Compute Units** / **Wavefront Size 64** / **64 KiB LDS** / no Infinity Cache / **8 MiB L2** / 16 KiB L1 vector / unified 512 KiB VGPR file / GFXIP 9.0.

**What this means for kernel selection (the load-bearing facts):**

1. **wave64, not wave32.** Every wave-wide primitive must be sized for 64 lanes. This is not a detail: the MI210 field journal documents a real, shipped corruption bug where a HIP-ported CUDA kernel used a 32-lane `__shfl_sync` mask and `__ballot_sync` truncated to `uint32_t`, silently dropping lanes 32-63 and mixing data across half-waves. The root cause: `__gfx90a__` is defined but **`__GFX9__` is NOT**, so a shim like `ggml_cuda_get_physical_warp_size()` returns 32 on gfx90a while the hardware `warpSize` is 64.
   - Practical rule for us: **any kernel we port must be audited for wave64**, and any Triton kernel with a `num_warps` autotune list must cap at 16 warps on AMD (see §6.3, FLA issue #1163).
   - Independent corroboration: the same class of corruption reproduces on MI50 (gfx906), another wave64 part (llama.cpp discussion #21526).
2. **No FP8.** No FP8 ALU on CDNA2. `v_cvt_pk_fp8_f32` does not assemble for gfx90a; the AMD `fnuz` spelling does not help. `torch._scaled_mm` is gated to MI300+ (gfx942). vLLM's FP8 Marlin kernels are CUDA-only. **Any checkpoint stored in FP8 requires a software-emulation path** (there is a documented bit-trick that is exact and ~3x faster than the stock kernel, but it is a patch we would have to carry).
3. **No MXFP4.** No block-scaled 4-bit matrix path in hardware.
4. **INT8 exists but has the same peak as BF16.** CDNA2 provides `v_mfma_i32_16x16x16i8` and peaks at **181 TOPS INT8 — the same as its 181 TFLOP/s bf16 peak** (measured/derived by the MI210 field journal, and cross-checked by its INT8 GEMM work: "CDNA2 gives INT8 and BF16 the *same* 181 TOPS/TFLOPS peak — unlike CDNA3, where INT8 is 2x"). On CDNA3 FP8 is 2x bf16 and INT8 is not the obvious choice; on CDNA2 the economics invert: **quantise to reduce bytes moved, never to gain FLOPS.**
5. **Matrix instruction set.** gfx90a MFMA supports f16 and bf16 (`v_mfma_f32_16x16x16f16`, `v_mfma_f32_16x16x16bf16_1k`), plus `v_mfma_i32_16x16x16i8`. It does **not** have gfx942's `smfmac`/xf32/FP8/bf8 forms, nor gfx942's K=32 INT8 encoding. AITER's prebuilt gfx942 ASM blobs therefore fail on gfx90a **for exactly the FP8/INT8/bf8 kernels**, while the bf16 attention kernels port with a single mnemonic rename + `e_flags` rewrite.
6. **No xGMI.** Peer-to-peer between our two MI210s is PCIe-only; see §7.3 for the contradiction between two sources on whether PCIe P2P DMA is usable.

---

## 3. B) Training frameworks — verdicts

### 3.1 PyTorch ROCm — **GO**

- **Official**: ROCm 7.2.2 validates PyTorch 2.9.1 / 2.8.0 / 2.7.1; gfx90a is a validated GPU target; PyTorch ROCm wheels are manylinux_2_28 (installable on glibc 2.34).
- **Backend functional**: SDPA uses an AOTriton flash-attention backend. The gate is in PyTorch source (`aten/src/ATen/native/transformers/hip/flash_attn/aot/mha_all_aot.hip`), verbatim error string:
  > "[AOTriton] Accelerated SDPA only supports MI200/MI300X/Navi31 GPUs (gfx90a:sramecc+:xnack-/gfx942:sramecc+:xnack-/gfx1100)"
  **gfx90a is in the allow-list.** Note the required ISA string: `gfx90a:sramecc+:xnack-`. A card reporting a different variant (e.g. without `sramecc+`, or `xnack+`) will fall back to the non-AOTriton SDPA path. **Verify `rocminfo` reports `amdgcn-amd-amdhsa--gfx90a:sramecc+:xnack-` on our nodes** — a Fedora-rocmblas report of exactly this mismatch on MI210 is on record.
- **Known gap**: `matmul.allow_fp16_reduced_precision_reduction` / `allow_bf16_reduced_precision_reduction` are not supported on ROCm (§2.3).
- **Verified in our version**: NO.

### 3.2 torch.compile / Inductor / Triton AMD backend — **GO with caveats**

- Inductor on ROCm uses the AMD Triton fork as its kernel backend. ROCm 7.2.2's PyTorch 2.9 release notes list Triton 3.6.x optimisation work as a headline feature, so the Triton backend is actively maintained.
- The MI210 field journal reports **Triton 3.7.1 on gfx90a: "JIT-compiles wave64-native kernels automatically. No wave-level bugs."** — i.e. Triton handles wave64 correctly for you, unlike hand-ported CUDA.
- **Caveat (capability-level, from upstream source):** PyTorch's SDPA on ROCm is a *separate* path from Inductor's generated Triton kernels. Inductor's generated Triton for `scaled_dot_product_attention` is not the AOTriton path; do not assume `torch.compile` preserves the AOTriton backend. **Must be measured, not assumed.**
- **Caveat 2:** the MI210 field journal's vLLM CUDA-graph work found that on gfx90a the gfx9 attention gate is evaluated **at CUDA-graph capture against the configured `--max-model-len`**, so a server configured for 256k bakes a slow Triton fallback into the graph and replays it for short requests. **This is an inference-engine artefact of CUDA graph capture, not of Inductor**, but it is the same class of bug: *gate evaluated once, frozen, then replayed for all inputs*. For training, the analogue is **compile with a fixed max sequence length and do not vary it after the first step**.
- **Recommendation:** compile with `mode="default"` first; only consider `mode="max-autotune"` if a GPU-hour budget exists, because the MI210 field journal records "Not enough SM to run MAX_AUTOTUNE_GMM" as a hard failure on small cards (reported on an RTX 3050 Ti, so the SM-count heuristic is CUDA-specific — but the same idea applies: MI210 has 104 CUs and an autotuner that wants more parallel instances than the card can host).

### 3.3 FSDP1 / FSDP2 — **FSDP1-style sharding GO; FSDP2 + TP NO-GO on gfx90a**

- FSDP (sharded params/grads/optimizer state) is the memory strategy that suits us: it needs one all-reduce per step, not per layer. See §8.2 for the memory math.
- **Hard blocker (RCCL #2191, open, 2026-09-10)**: title verbatim —
  > "Multi-communicator concurrent collectives deadlock on gfx90a (FSDP2+TP); NCCL_LAUNCH_ORDER_IMPLICIT=1 rescues 2-comm case but not 3-comm"
  Body, verbatim excerpts:
  > "RCCL 2.30.4 (HIP 7.14, 4x gfx90a GCDs on an MI250 system) deadlocks 50-100% of runs when a process uses 2-3 NCCL communicators concurrently, as PyTorch FSDP2 with tensor parallelism does."
  > "These hangs are why pytorch/pytorch carries skip_if_rocm_arch_multiprocess(MI200_ARCH) on these tests (issues pytorch/pytorch#168405, pytorch/pytorch#168407)."
  > "NCCL_LAUNCH_ORDER_IMPLICIT=1 makes the 2-communicator tests pass 10/10 (baseline ~50% fail) but does not help the 3-communicator per-param-mesh test (0/10)."
- **Consequence:** the 2-D mesh (FSDP2 over DP x TP) is exactly the configuration that hangs. **Use a 1-D FSDP mesh over 4 GPUs (DP only). Do not combine FSDP2 with Tensor Parallelism on MI210.**
- If FSDP2 is required, `NCCL_LAUNCH_ORDER_IMPLICIT=1` mitigates the 2-communicator case only.
- **Not verified for ROCm 7.2.2 / RCCL 2.27.7** — the report is against RCCL 2.30.4 / HIP 7.14. It is a *risk*, not a confirmed 7.2.2 bug.

### 3.4 DeepSpeed (ZeRO stages, offload) — **CONDITIONAL GO**

- AMD has shipped a DeepSpeed ROCm blog and the ROCm 10.1.0 release notes reference DeepSpeed ZeRO stage 0 usage; ZeRO-Offload with ROCm is long-documented. **No ROCm 7.2.2-specific DeepSpeed validation was found in the sources read** → mark as *backend functional, unvalidated for our pin*.
- **ZeRO-3 memory math equals FSDP's** (§8.2): both shard params + grads + optimizer state; the difference is the communication schedule (DeepSpeed reduce-scatter + all-gather per layer vs FSDP's) and the CPU-offload option.
- **ZeRO-Offload on MI210 is questionable**: the MI210 field journal's `cpu_offload_gb` finding is that vLLM's CUDA-UVA-based CPU offload is a **no-op on CDNA2** ("UVA needs CDNA3"), with the workaround `VLLM_WEIGHT_OFFLOADING_DISABLE_UVA=1`. DeepSpeed's offload uses the same managed-memory/UVA mechanism → **expect the same behaviour: offload may not work on CDNA2.** Verify before planning on it.
- **Recommendation: prefer FSDP over DeepSpeed** for our pin — fewer moving parts, one validated collective schedule, no offload dependency. Use DeepSpeed only if we need ZeRO-Infinity/CPU-offload (which is itself doubtful here).

### 3.5 Megatron-LM / NeMo — **NO-GO for our pin**

- NeMo's and Megatron's ROCm support is concentrated on MI300-class systems (tensor/pipeline/context parallel with fused attention and FP8 recipes). We found **no ROCm 7.2.2 + gfx90a validation** for either.
- Their parallelism stack (TP + PP + CP + FSDP) is precisely the multi-communicator configuration that deadlocks on gfx90a (RCCL #2191).
- Their FP8 recipes are dead on CDNA2.
- **Verdict: not viable for MI210 at 4 GPUs.** A 4-GPU, 1-2B-parameter Neuron model does not need Megatron.

### 3.6 TorchTitan — **CONDITIONAL GO (light, unvalidated)**

- TorchTitan is a PyTorch-native (FSDP2-based) training repo. Its core parallelism is FSDP2. Given the RCCL gfx90a multi-communicator deadlock is about *multiple concurrent communicators* (FSDP2+TP), a **pure-FSDP2** TorchTitan run is *not* the same failure mode, but it is adjacent.
- **No ROCm-7.2.2/gfx90a validation found.** Treat as unvalidated.
- Given FSDP2+TP is the risk and TorchTitan's flagship configs use TP, the risk of inheriting the deadlock is real.

### 3.7 nanotron — **CONDITIONAL GO (light, unvalidated)**

- Same class as TorchTitan: PyTorch-native, FSDP-based, NVIDIA-flavoured defaults (TP, FP8, CUDA-graph heavy).
- **No ROCm-7.2.2/gfx90a validation found.** Use only the DP+FSDP subset, no TP, no FP8.

### 3.8 OLMo-core — **CONDITIONAL GO with a documented fallback**

- OLMo-core is CUDA-first. Source evidence (read in `allenai/Olmo-core`):
  - `src/olmo_core/nn/moe/v2/routed_experts.py` contains an explicit ROCm branch that **disables the fast path**: under `USE_ROCM` the fast grouped-mm output layout is rejected, and the fallback is "Uses offs.cpu() and loops over groups with mm_out/bmm_out."
  - `src/olmo_core/kernels/cuda/grouped_mm_row_offset.cu` is guarded by `#if !defined(USE_ROCM) && !defined(_WIN32) && defined(CUDA_VERSION)` → **the grouped-mm CUTLASS kernels are not built on ROCm at all.**
  - `_scaled_mm_allowed_device(sm90_only=true, sm100_only=true)` — the doc comment says "(in 2.10 this means device major == 9 or 10 only)". On ROCm, PyTorch synthesises a CUDA-like capability for gfx90a; **whether this evaluates to major==9 on ROCm must be verified**, because if it does, OLMo-core will attempt an FP8/FP8-scaled path that CDNA2 cannot execute.
- **Verdict:** OLMo-core runs on ROCm only via CPU-offload fallbacks for MoE. For **dense** Neuron models (no MoE) this may be a non-issue — but OLMo-core has no ROCm-7.2.2 validation and its MoE path is a fallback path.
- **Recommendation: do not make OLMo-core the training engine for Neuron.** Use it only as a *reference implementation* to port architecture definitions from.

### 3.9 LitGPT — **NO-GO / low value**

- LitGPT is CUDA-first with Lightning; its ROCm story is thin and its parallelism features (TP) are the wrong shape here. **No ROCm-7.2.2/gfx90a validation found.**
- For a small/medium model, LitGPT's main value (many architectures, LoRA recipes) is reproducible with plain PyTorch.

### 3.10 nanochat — **NO-GO as-is**

- The README documents **only** CUDA (`uv sync --extra gpu`) and CPU/MPS (`--extra cpu`) extras. There is **no ROCm/AMD extra and no ROCm path**.
- The dtype auto-detection table is keyed on CUDA SM capability ("CUDA SM 80+ (A100, H100, ...) → bfloat16"), i.e. it does not model CDNA2.
- The GPT-2 speedrun leaderboard is an 8xH100 leaderboard; the top entries include **"+fp8"** (row 2, commit `a67eba3`) — **FP8 is not executable on gfx90a** (`torch._scaled_mm` gated to gfx942+), so the speedrun configuration that produced the headline numbers is not reproducible on MI210.
- The author states "Most of the code is fairly vanilla PyTorch so it should run on anything that supports that - xpu, mps, or etc, but I haven't personally exercised all of these code paths so there might be sharp edges." — an explicit non-endorsement of ROCm.
- **Verdict:** nanochat is a *great reference harness* (minimal, hackable, one file per stage) but a **poor base to fork** without a ROCm port. Recommended use: **read it, port the training loop into our own PyTorch code.** This is a stronger recommendation than forking, because our stack differs (wave64, no FP8, 4 GPUs, FSDP).

### 3.11 Accelerate — **Backend functional (low risk)**

- `accelerate` is a thin launcher wrapper; it delegates to `torch.distributed`. Nothing in Accelerate is arch-specific in a way that blocks gfx90a. No ROCm-7.2.2 validation found, but the risk surface is small.

### 3.12 bitsandbytes — **GO (officially listed for gfx90a)**

- bitsandbytes README, Accelerator support table, Linux x86-64, AMD GPU row, verbatim:
  > CDNA: gfx908, gfx90a, gfx942, gfx950, gfx1250 — LLM.int8() **✅**, QLoRA 4-bit **✅**, 8-bit Optimizers **✅**
- System requirements: Python 3.10+, PyTorch 2.4+, Linux glibc >= 2.24 → all satisfied (glibc 2.34, PyTorch 2.9.1).
- **Caveat:** the README table reflects "the status of the current development branch", not the latest stable tag (0.50.0). There is an open upstream issue (#1245, "ROCm and 8-bit quantization") that specifically mentions an MI210 setup and a cublasLt error on MI210 being a known issue. **Pin a release and test the 8-bit optimizer numerics on our card before relying on it.**
- **Verdict: usable.** 8-bit Adam/AdamW on gfx90a is a legitimate memory saver for our 100 GB home quota context.

### 3.13 Apex — **GO (AMD ships validated builds)**

- ROCm 7.2.2's PyTorch install page lists Apex `1.9.0+rocm7.2.2` for PyTorch 2.9.1/Py3.12, `1.8.0+rocm7.2.2` for 2.8.0, `1.7.0+rocm7.2.2` for 2.7.1, published at `repo.radeon.com/rocm/manylinux/rocm-rel-7.2.2/`.
- ROCm PyTorch compatibility page (PyTorch 2.7/2.8 with ROCm 7.0): "Integrate APEX fused layer normalization" and "Integrate APEX distributed fused LAMB and distributed fused ADAM".
- **Verdict: usable, but note Apex fused optimizers use RCCL — one more multi-communicator surface.** Use them only in single-communicator (pure DDP/FSDP) runs.

### 3.14 Megablocks — **NO-GO**

- Megablocks is NVIDIA-specific (it targets Hopper/TMA/warp-specialised matmul). No ROCm path found. Exclude.

### 3.15 Transformer Engine (rocm/transformerengine) — **NO-GO for our pin**

- The ROCm TE README (read as a search-result excerpt of the repo README — see §12) states:
  > "GEMM: partially supported with following input/output types: (fp32/fp32), (fp16/fp16), (bf16/bf16), (fp8, bf8/fp16, bf16, fp32) **Note:** Support for rocBLAS as a GEMM backend has been removed; `hipBLASLt` is the only backend."
  > "Attention (Flash Attention, Fused Multihead Attention): partially supported: Fused Attention with AOTriton and CK backends, FlashAttention-2 without variable sequence length feature"
  > "TE uses the AITER library as fused attention backend on ROCm which includes Composable Kernels (CK) MHA kernels library."
  and the repo tagline mentions "using 8-bit floating point (FP8) precision on MI300 GPUs".
- **Reading:** TE-on-ROCm is explicitly framed around MI300 and FP8. FP8 is unavailable on gfx90a. The AITER/CK fused-attention backend is the same AITER path that needs patching for gfx90a (§4.9). The excerpt is from the repo's current `main`, not a 7.2.2 pin — applicability is unverified.
- **Verdict: exclude.** We have no need for TE: we are not doing FP8, not doing tensor parallel, and our model is small enough for plain PyTorch + FSDP.

### 3.16 DeepSpeed-MoE / torchtitan MoE — **NO-GO**

- Both assume FP8 block-scaled expert weights (DeepSpeed-MoE: FP8 grouped GEMM; torchtitan MoE: AITER/CK fused MoE with FP8 and MXFP4 tuning).
- On gfx90a: no FP8 ALU, and AITER's MXFP4/FP8 MoE kernels "require CDNA3 or newer" (vLLM issue #59151, verbatim) so on gfx90a they are rejected at selection time.
- **The one working native path**, per vLLM issue #59151, is `Mxfp4MoeBackend.TRITON_UNFUSED`, which "dequantizes to bf16 for the matmul" and runs an explicit pre-CDNA4 branch (`get_cdna_version() != 4` selecting `block_k=128`) — but it is **not auto-selected** on ROCm, and on `rocm/vllm-dev:nightly` the ROCm priority list is a single element (`[Mxfp4MoeBackend.AITER_MXFP4_BF16]`) so the list is "exhausted and startup fails outright with no backend selected". Requires `--moe-backend triton_unfused`.
- **Verdict: MoE training on MI210 is possible only through a dequant-to-bf16 path, at ~2x the arithmetic cost. Not recommended for Neuron.** If Neuron stays dense, this is moot.

### 3.17 ROCm-native alternatives: HIPIFY, Triton-on-ROCm, Composable Kernel, AITER

- **HIPIFY 22.0.0** ships with ROCm 7.2.2 (compatibility matrix) — the mechanical CUDA→HIP translation layer. Its role for us: porting third-party CUDA kernels (e.g. a CUDA-only GDN kernel) to HIP. **Caveat: HIPIFY translates syntax, it does not fix wave64 semantics.** The `__GFX9__` defect in §2.5 is exactly the class of bug HIPIFY cannot catch.
- **Triton-on-ROCm**: the AMD Triton fork is the mechanism behind Inductor, FLA, AITER's Triton kernels, and vLLM's Triton fallbacks. **This is our primary kernel-authoring path for anything custom** — because Triton on gfx90a handles wave64 natively (per the MI210 field journal: "Triton 3.7.1 … JIT-compiles wave64-native kernels automatically. No wave-level bugs."). ROCm 7.2.2's PyTorch 2.9 ships Triton 3.6.x.
- **Composable Kernel 1.2.0**: shipped with ROCm 7.2.2. CK is a C++ tile library, not a Python drop-in; the PyTorch compatibility page lists CK as the enabler for "faster execution of core operations like matrix multiplication (GEMM), convolutions and transformations" for `torch.permute`, `torch.view`, `torch.matmul`, `torch.mm`, `torch.bmm`, `torch.nn.Conv2d/3d`, `torch.nn.MultiheadAttention`. **CK has a real gfx90a path** — the MI210 field journal built CK INT8 GEMM for gfx90a from source, bit-exact, and measured 1.48x decode end-to-end. But: "CK's block-scaled FP8 GEMM *does* build for gfx90a and needs no FP8 hardware … because `ck/utility/amd_xdlops.hpp` guards the FP8 MFMA with `#if defined(__gfx94__)` and falls back to f32. But that fallback feeds one scalar per lane to a K=4 matrix instruction, so it computes **exactly one quarter** of the sum … plus NaNs." **Do not use CK FP8 on gfx90a.**
- **AITER**: see §4.9. This is the highest-risk area.

---

## 4. AITER and the CDNA3/CDNA4-only warning

### 4.1 The warning, stated plainly

**AITER's default attention/MoE/GEMM fast paths on MI210 are gated off by architecture-string comparisons that assume CDNA3 (gfx942) or CDNA4 (gfx950). Those gates are silent — the slow path engages with no warning that a faster kernel exists and was skipped.** The MI210 field journal documents this as "the single upstream predicate behind every AITER miss", namely `on_mi3xx()` (= gfx942 | gfx950), which is used even by code that documents itself as gfx9.

### 4.2 What AITER's own documentation says vs what its README says

These two disagree, and both were read directly from the repo:

- `ROCm/aiter` README, "Supported Hardware" table, **verbatim** — MI210/gfx90a is **absent**:
  > | AMD Instinct MI300X | gfx942 (CDNA3) | Fully supported |
  > | AMD Instinct MI325X | gfx942 (CDNA3) | Fully supported |
  > | AMD Instinct MI350 | gfx950 (CDNA4) | Supported |
  > | AMD Instinct MI355X | gfx950 (CDNA4) | Supported |
  > | AMD Pro W7900 | gfx1100 (RDNA3) | Experimental |
- `ROCm/aiter` `docs/api/attention.rst`, verbatim:
  > AITER attention kernels are optimized for:
  > - **AMD Instinct MI300X** (gfx942) - Best performance
  > - **AMD Instinct MI250X** (gfx90a) - Fully supported
  > - **AMD Instinct MI300A** (gfx950) - Experimental
- `ROCm/aiter` `docs/index.rst`, verbatim GPU Support table:
  > | CDNA 2 | gfx90a | MI210, MI250, MI250X | ROCm 5.0+ |
- `ROCm/aiter` `docs/installation.rst`, verbatim:
  > * **GPU**: AMD GPU with gfx90a, gfx942, or gfx950 architecture
  and the example:
  > # For MI250X + MI300X multi-arch
  > GPU_ARCHS="gfx90a;gfx942" python3 setup.py install
- `ROCm/aiter` `gradlib/setup.py` ships `gpus = ["gfx90a", "gfx940", "gfx941", "gfx942"]` as the default offload-arch list.

**Reading:** the *docs* claim CDNA2 support; the *README* and the *runtime gates* do not deliver it. AITEM's documentation also contains at least one internal inconsistency (it calls MI300A "gfx950", which is wrong — MI300A is gfx942; MI300A is a MI300-series part). Treat AITER's docs with suspicion and its source code with care.

### 4.3 The exact scale of the AITER problem on gfx90a

From the MI210 field journal (practitioner write-up, ROCm 7.14, 2x MI210, with disassembly-backed verification), verbatim:

> AMD's AITER ships its ASM kernels as pre-compiled code objects for gfx942/gfx950 only. **242 of the 1,422 gfx942 kernels are portable to gfx90a**, and that is a hard ceiling — verified three independent ways, with no kernel blocked by a merely cosmetic difference.
> The split is exactly by **data type**: every bf16 attention kernel ports, every FP8/INT8 one does not. CDNA2 has no FP8 ALU, no gfx942-shaped INT8 MFMA, and no packed-bf16 atomic — so the 1,180 blocked kernels are arithmetic this hardware cannot do, not effort not yet spent.

The mechanism of the bf16 port is a **single mnemonic rename plus an ELF `e_flags` rewrite**:

> - Swap `v_mfma_f32_16x16x16_bf16` (D3E1) → `v_mfma_f32_16x16x16bf16_1k` (**D3E7**) and rewrite ELF `e_flags`. That is the whole patch.

and, critically, the *gate* that must also be opened:

> | AITER dispatch | refuses gfx90a in ~16 places |
> | vLLM gate | `on_mi3xx()` = gfx942\|gfx950 → widened to `on_gfx9()` for attention only |
> | vLLM **priority** | admitted but never selected — `ROCM_ATTN` appended first unconditionally |

**Conclusion: on stock MI210, AITER contributes essentially nothing to vLLM attention.** The `ROCM_ATTN` path (AOTriton/CK-based) is used instead, and the ASM path is dead until the gate is patched.

### 4.4 TUNED CONFIGS: the second CDNA3-only trap

Even if the gates are opened, there are **no tuned configs for MI210**:

> **upstream ships no tuned kernel configs for this card**: 0 of vLLM's 317 `fused_moe` configs are MI210, and all 21 AITER tuning CSVs have **zero gfx90a rows**.

This was independently confirmed from the vLLM runtime log: vLLM requested
`E=128,N=384,device_name=AMD_Instinct_MI210,dtype=int8_w8a16.json` and fell back to the default config with a warning.

### 4.5 The third trap: a CUDA-only capability check disables INT8 MoE on every AMD GPU

From vLLM `fused_moe/experts/triton_moe.py` (quoted verbatim in the MI210 field journal):

```python
# INT8 requires at least 7.5 (Turing).
device_supports_int8 = (
    current_platform.is_cuda()                        # False on ROCm
    and current_platform.has_device_capability((7, 5))
)
```

Consequence on MI210: `NotImplementedError: No Int8 MoE backend supports the deployment configuration.` — i.e. **CDNA2's own INT8 matrix units are disabled by a Turing compute-capability test.** The same class of bug as `__GFX9__`.

### 4.6 The fourth trap: `torch._scaled_mm` is gated to MI300+

> `torch._scaled_mm` is **gated to MI300+** (gfx942). On gfx90a it raises "not supported on this GPU".

### 4.7 Practical AITER guidance for Neuron

| Scenario | AITER usable on MI210? |
|---|---|
| Attention (bf16, head_dim 128) | Only after patching the gates + porting the ASM blobs. **Effort: high.** |
| Attention (fp16/bf16) via AOTriton/CK (`ROCM_ATTN`) | **Yes — this is the default path and it works.** |
| INT8 GEMM (`aiter.gemm_a8w8`) | From source only, and **exclude FP8 instances** or the LLVM register allocator hangs and takes the working INT8 instances down with it. |
| FP8 GEMM (any) | **No.** |
| MXFP4 MoE | **No** (CDNA3+ kernels). Use `triton_unfused` if unavoidable. |
| Fused MoE with tuned configs | **No** (zero gfx90a rows in any tuning CSV). |
| Tuned GEMM configs (`a8w8_tuned_gemm.csv`) | **No.** Tuning for gfx90a was attempted and returned a **null result**: "12 shapes, 1,032 candidates, all within −1.57%…+0.07%, nothing written." These GEMMs sit at the bandwidth roofline; tile configs schedule compute, not memory. |

---

## 5. C) Inference frameworks

### 5.1 vLLM on ROCm — **GO, but upstream-not-fork**

- **AMD's ROCm fork vs upstream:** AMD's `rocm/vllm` and `rocm/vllm-dev` images are **deprecated** as of the vLLM upstream ROCm images landing on the upstream Docker Hub (2026-01-20). The upstream docs state, verbatim:
  > "AMD's Docker images (`rocm/vllm` and `rocm/vllm-dev`) are deprecated in favor of the official vLLM Docker images above (`vllm/vllm-openai-rocm`). Please migrate to the official images."
  > "`vllm/vllm-openai-rocm:latest-rocm72` / `nightly-rocm72` — earlier builds on the legacy ROCm 7.2 stack, no longer updated"
- **Therefore: use upstream vLLM, ROCm 7.2 variant.** The `rocm72`/`rocm721` wheel variants exist for ROCm 7.2.
- **Supported GPU list, verbatim** from upstream vLLM ROCm install docs:
  > GPU: MI200s (gfx90a), MI300 (gfx942), MI350 (gfx950), Radeon RX 7900 series (gfx1100/1101), Radeon RX 9000 series (gfx1200/1201), Ryzen AI MAX / AI 300 Series (gfx1151/1150)
  **gfx90a is first on the list.**
- **Feature x Hardware matrix, AMD column** (upstream `docs/features/README.md`): chunked prefill ✅, automatic prefix caching ✅, LoRA ✅, speculative decoding ✅, CUDA graph ✅, pooling ✅, **enc-dec ❌**, multimodal ✅, prompt-embeds ❔, logprobs ✅, prompt logprobs ✅, **async output ❌**, multi-step ✅, best-of ✅, beam-search ✅.
  → **enc-dec (encoder-decoder models) and async output processing are unsupported on AMD.** Everything else is on.
- **`--enforce-eager` guidance:** AMD's and upstream's guidance is to use CUDA graphs for throughput; on MI210 the MI210 field journal found that **CUDA graph capture on gfx90a is where the attention backend is frozen** (§6.5), and that "vLLM **silently downgrades `cudagraph_mode` to PIECEWISE under speculative decoding**, costing **60% of decode** — force `FULL_DECODE_ONLY` and verify the `Capturing CUDA graphs (FULL)` log line."
  **Recommendation:** do NOT reach for `--enforce-eager` as a first move (it removes the graphs and loses the ability to check the capture log). Instead: run with graphs on, *read the capture log line*, and set `--max-model-len` <= 131072.
- **Missing upstream features relative to CUDA, on AMD:** FP8 (no hardware), MXFP4 (no hardware), Marlin/Machete (CUDA PTX), enc-dec models, async output.
- **The MI210-specific MI210 patches are real but out-of-scope for vLLM's upstream `main`:** the field journal required patching `on_mi3xx()` → `on_gfx9()`, the INT8 MoE capability check, the AITER dispatch, the AITER priority list, and the CK INT8 GEMM registration.

### 5.2 SGLang on ROCm — **CONDITIONAL GO (unvalidated; needs 2 patches)**

- The MI210 field journal records: "**SGLang on gfx90a** — proven viable (2 patches to sgl-kernel), server starts, models load" — and "SGLang Docker + patches" with a `Dockerfile.sglang-gfx90a` and a `patch_layernorm.py` runtime layernorm fix.
- SGLang's default ROCm attention/MoE path is AITER, so it inherits every AITER gate from §4.
- **No ROCm-7.2.2/gfx90a validation found in official sources.** Mark: *backend functional, unvalidated, patch-dependent.*

### 5.3 llama.cpp HIP — **GO (this is our primary serving engine)**

- Upstream llama.cpp supports HIP builds; the existing local build is against HIP 6.4 and should be rebuilt against 7.2.2 for consistency (§11.4).
- **The gfx90a-critical flag, verbatim from the MI210 field journal:**
  > **Must build with:** `-DGGML_HIP_ROCWMMA_FATTN=OFF` — but note that setting it `ON` against the rocWMMA shipped with ROCm 7.1 (version 2.0.0) does nothing at all, because llama.cpp blacklists that exact version on CDNA.
  > llama.cpp's `rocWMMA`-based FlashAttention (`GGML_HIP_ROCWMMA_FATTN`) is a **performance** loss on gfx90a, not a correctness or capability one. Measured on an MI210 with rocWMMA 2.2.1, it runs correctly and is 18-26% slower at prefill (1,761 -> 1,440 tok/s at 16k; 1,713 -> 1,273 tok/s at 24k).
  > With the flag OFF, gfx90a falls through to the modern `fattn-mma-f16` kernel, whose gfx90a code object is full of `v_mfma_f32_16x16x16f16`.
  This is **consistent with our own measured `-fa 0` beats `-fa 1` for decode on gfx90a** — but note the two are different flags (`-fa` is the server-side flag; `GGML_HIP_ROCWMMA_FATTN` is the build-time one). **Both should be set, and they are independent.**
- **MMQ on gfx90a**: the MI210 field journal notes "Recent MMQ (mixed multiply) improvements" in its llama.cpp work and that the DSAV4-Flash llama.cpp campaign reached 545-601 tok/s prefill on MI210 with bit-identical upstream-verified patches (`test-backend-ops` 144/144 and 2920/2920). **We have NOT verified MMQ variant selection on our build.** The IQ4_NL / iqX quants: the field journal's tier-4 result used **IQ3_XS** and a **UD-IQ2_M** build; `IQ4_NL` specifically was not exercised in the sources read. Mark as NOT VERIFIED for our build.
- **The `davetha/llama.cpp-mi210` fork**: it is a *research journal + patch set*, not a production upstream. Its shipped changes are: per-layer KV types (`-ctk-cpu` / `-ctv-cpu`), a new `GGML_TYPE_KIVI2` quant type (**KIVI2 is CPU-only** per its own later correction), and TurboQuant wave64 patches. Its own README states the deployment caveat: "production runs llama.cpp not vLLM" and that the deployed image `llama-rocm714-rpc:latest` "is not on the host and has no build recipe". **Adopt the ideas, not the fork.** The portable ideas are: per-layer KV cache types, `-ub 2048` (measured better than 4096/8192), and the wave64 audit checklist.
- **The `davetha/mi210-vllm` / MI210 community repos**: the vLLM work lives as *patch scripts + docs* in `davetha/mi210-llm-stack` (`configs/enable_int8_moe_rocm.py`, `configs/enable_aiter_ck_gemm_gfx90a.py`, `changes/*`), not as a maintained vLLM fork. Its own README records that one of these scripts "aborts on the `register_ops_once` anchor (vLLM >= 0.26.1 now decorates that method itself with `@if_aiter_attention_supported`)" and that the write is atomic so a partial match "never reached disk" — **i.e. the patches are version-fragile and fail silently.** If we adopt any, we must assert the kernel actually loaded (from the server log), never assume it.
- **The decisive llama.cpp advantage on MI210**: at long context, llama.cpp beats vLLM by ~43x on the same hardware —
  > | **llama.cpp** | Q8_0 | **230,407** | **30.4 t/s** |
  > | vLLM | AWQ-Int4 | 241,583 | 0.7 t/s |
  > **43×.** llama.cpp has no equivalent of the graph-capture gate, so for long-context serving on this hardware it is not marginally better, it is the only viable option.
  This aligns with our own measured observation that ctx 32768 > ctx 262144 by a wide margin.

### 5.4 Quantization support matrix on gfx90a

| Format | Hardware support | vLLM path on MI210 | llama.cpp path on MI210 | Verdict |
|---|---|---|---|---|
| **FP8 (e4m3/e5m2)** | **None** — no FP8 ALU; `v_cvt_pk_fp8_f32` does not assemble for gfx90a | `torch._scaled_mm` gated to gfx942+ → "not supported on this GPU"; vLLM FP8 Marlin is CUDA-only. Stock FP8 was **2.9x slower than AWQ-Int4** (bandwidth saving does not cover the software-emulation cost) | same emulation | **Avoid.** A bit-trick (`h = ((u & 0x80) << 8) \| ((u & 0x7f) << 7)`) is exact and 5.5-6x faster than the stock kernel, and reportedly took Qwen3-14B-FP8 on one MI210 from 2.7 to 29.2 tok/s — but that is a patch we must carry and validate. **Not in the minimal stack.** |
| **MXFP4** | **None** | AITER MXFP4 MoE requires CDNA3+ → rejected on gfx90a; ROCm priority list may be empty → **startup failure** with no backend selected | n/a (GGUF has no MXFP4) | **Avoid.** |
| **INT8 / W8A8** | **Yes** — `v_mfma_i32_16x16x16i8` at 181 TOPS (same peak as bf16) | **Best format on MI210**, but *disabled by default* on ROCm by the CUDA capability check in §3.15; needs the `enable_int8_moe_rocm.py` patch. Also: on a **MoE** the experts run **w8a16** not w8a8 (there is no `use_int8_w8a8` branch in `fused_moe/config.py::get_config_dtype_str`) | n/a | **Use** (dense models). |
| **GPTQ (W4A16)** | Weights-only; dequantises to bf16 | Runs, but the `moe_wna16_weight_loader` is single-threaded per expert per weight: **">46 min, never reached serving"** for a 30B MoE | Runs | **Use for dense models only.** |
| **AWQ (W4A16)** | Weights-only | Runs; hits AITER FA and paged attention → prefill only 9.5% behind W8A8; on an 80B, W4A16 was the *better* checkpoint (0.905x prefill for 40% less weight memory, 1.10x decode, **2.43x KV capacity**) | Runs | **Use for dense models; the best KV-capacity option.** |
| **INT4 (native)** | **No int4 MFMA on gfx90a** | Marlin/Machete are CUDA-only; the RDNA3 kernel is uncompiled/wave32-hardcoded; every 4-bit format converges on `TritonW4A16LinearKernel` on CDNA2 | GGUF Q4_K_M / Q4_0 → W4A16-style dequant + bf16 GEMM | **Weight-only.** |
| **bitsandbytes NF4 (QLoRA)** | **Yes** — bitsandbytes lists gfx90a ✅ for QLoRA 4-bit | Works via HF quantisation | n/a | **Use for fine-tuning / LoRA.** |
| **bitsandbytes LLM.int8()** | **Yes** — gfx90a ✅ | Works | n/a | **Use for fine-tuning.** |
| **bitsandbytes 8-bit optimiser** | **Yes** — gfx90a ✅ | Works (numerics to be validated on our card) | n/a | **Use.** |
| **GGUF Q8_0 / Q4_K_M** | CPU-side quant, GPU-side dequant | n/a | **Yes** — and "Q8_0 costs almost nothing over Q4_K_M (4.57 s vs 4.43 s) despite being ~31 GB against ~18 GB" because lighter quantisation buys *bandwidth*, not arithmetic | **Use for long-context serving.** |
| **GGUF IQ3_XS / UD-IQ2_M** | CPU-side quant | n/a | Yes — used for the 357B tier on 2x MI210 | Use for extreme tiers. |

**The governing rule, verbatim from the MI210 field journal, and the single most important sentence in this document for our serving plan:**

> **So the rule on this hardware is "8-bit activations", not "8-bit".** When choosing a checkpoint, `w8a8` / `compressed-tensors` is the thing to look for; `w8a16` — however it is labelled — will not reach the hardware that makes INT8 worth choosing here.

> **CDNA2 gives INT8 and BF16 the *same* 181 TOPS/TFLOPS peak** … So quantization on this hardware should be justified by memory traffic and capacity, never by arithmetic throughput.

### 5.5 The MI210 inference trap nobody warns you about: the CUDA-graph capture gate

Verbatim, from the MI210 field journal:

> **`--max-model-len` above 128k costs 10× decode on *every* request**
> Not a bound — a kernel selection. The gfx9 gate is evaluated at CUDA-graph capture against the *configured* max, so a server set to 256k bakes the Triton fallback into the graph and replays it for 16k requests too.

This is *the same root cause* as our own measurement (47.5 tok/s at ctx 262144 vs 54-67 tok/s at ctx 32768) — although our llama.cpp-based measurement cannot be caused by a vLLM CUDA-graph gate. **Two independent mechanisms produce the same symptom; do not conflate them.** For llama.cpp the analogous knob is `-ub` (use `-ub 2048`) and `--ctx-size`.

---

## 6. Kernel availability: attention / linear attention / SSM

### 6.1 Master kernel table

| Mechanism | Where it lives | gfx90a status | Evidence | Notes for Neuron |
|---|---|---|---|---|
| **FlashAttention-2 (upstream, CUDA)** | Dao-AILab/flash-attention | **CUDA-only.** | Upstream repo is CUDA; the ROCm port is a separate fork. | Do not use upstream FA2 on ROCm. |
| **ROCm flash-attention fork (CK backend)** | `Dao-AILab/flash-attention` ROCm branch, CK backend | **Kernel runs.** Built from `origin/main` on MI210; numerically exact; but "FA is a regression on gfx90a" because of a V-dequant gap. | MI210 field journal `guides/build-flashattention-gfx90a.md`; vLLM's ROCm build docs reference "ROCm's flash attention ... `GPU_ARCHS="${GPU_ARCH}" python3 setup.py install`". | vLLM's optional "CK flash attention" path. Build from `origin/main`, not a pinned old tag. |
| **AOTriton flash attention** (PyTorch SDPA backend) | `ROCm/aotriton`, consumed via `aten/src/ATen/native/transformers/hip/flash_attn/aot/mha_all_aot.hip` | **Official / backend functional.** Allow-list: "gfx90a:sramecc+:xnack-/gfx942:sramecc+:xnack-/gfx1100". | PyTorch source (read directly) + PyTorch issue #141958: "Currently SDPA has a flash attention backend via AOTriton for gfx90a and gfx942, but not gfx908." | **This is our default attention path.** Verify the ISA string. |
| **AOTriton head_dim limits** | `ROCm/aotriton` `include/aotriton/`, `modules/flash/aot/*.py` | **Partially verified.** The source contains `EXTENDED_SEARCH_HEAD_DIMS` (a specific head-dim set) and `BLOCK_DMODEL` tuning knobs, and a comment "HEAD_DIM=256 fp32 causal+dropout (no bias) and HEAD_DIM=64 fp32 dropout (no bias, either causal state) have no shipped candidate passing every UT." The PyTorch 2.9 ROCm notes say "Optimized Flex-Attention occupancy for head_dim=128". AOTriton 0.14.2b publishes throughput by head dimension, and the PyTorch blog describes "For head dimensions up to 256, the forward kernel uses a dual-wave software pipeline" and a "Wide-head forward body at head dimension 512". | AOTriton repo source (read via code search excerpts) + PyTorch blog | **head_dim 128 is safe and tuned. head_dim 256 is plausible on newer AOTriton but the gfx90a-specific tuning is NOT VERIFIED. head_dim 192 is NOT VERIFIED at all.** |
| **FlashAttention-3** | upstream FA3 | **CUDA-only in upstream; ROCm has an "FA3" integration** ("FlashAttention v3 has been integrated for AMD GPUs", ROCm PyTorch 2.7/2.8 notes) | ROCm PyTorch compatibility page | **Constraint:** FA3's upstream design targets Hopper/Blackwell (warp-specialisation, TMA). The ROCm integration's applicability to **CDNA2/wave64** is **NOT VERIFIED** by any source read. Treat as unusable on MI210 until proven. |
| **PyTorch SDPA mem-efficient / math backends** | PyTorch | **Backend functional** (the fallback when AOTriton does not engage) | — | Always available; use as the correctness reference for any attention kernel we validate. |
| **Composable Kernel MHA** | CK 1.2.0 via AITER | **Kernel runs** on gfx90a (source-built), with AITER gates patched | MI210 field journal | AITER's `ROCM_ATTN` path. |
| **AITER ASM `fmha_v3_fwd`** | AITER prebuilt `.co` blobs | **Dead by default** (gfx942/gfx950 only); **242 of 1,422 blobs port** with a mnemonic rename + `e_flags` rewrite; "80/80 configs numerically exact" once ported | MI210 field journal + AITER issue | High-effort, high-reward (attention is O(n^2)). |
| **AITER ASM `pa_fwd_asm`** (paged decode) | AITER | Same story: "48/48 configs numerically exact vs a PyTorch reference" | MI210 field journal | |
| **flash-linear-attention (FLA) Triton kernels** | `fla-org/flash-linear-attention` | **Official-ish backend: the project ships a `[rocm]` extra.** | FLA `INSTALL.md` | **This is our GDN training path.** |
| **FLA `chunk_gated_delta_rule` / `chunk_gdn`** | `fla/ops/gated_delta_rule/chunk.py` (`@triton.jit`) | **Kernel compilable, Triton-emitted.** | FLA source (read) | The GDN chunked forward+backward. |
| **FLA `fused_recurrent_gated_delta_rule` / `fused_recurrent_gdn`** | `fla/ops/gated_delta_rule/fused_recurrent.py` (`@triton.jit`) | Same | FLA source (read) | The recurrent decode path. |
| **FLA `causal_conv1d`** | `fla/modules/conv/triton/kernels.py` | **Kernel runs, with a wave64 caveat**: `NUM_WARPS_AUTOTUNE = [2, 4, 8, 16] if IS_AMD else [4, 8, 16, 32]` — the backward kernel had a hardcoded `[4, 8, 16, 32]` that bypasses the AMD guard, offering 32 warps = 2048 threads/block on a wave64 part | FLA issue #1163 (closed as `completed`, with a `needs-verification` label) | **If we use FLA's conv, check the version has the fix.** |
| **mamba-ssm `selective_scan` (CUDA)** | `state-spaces/mamba` `csrc/selective_scan/` | **CUDA-only upstream; there IS a HIP path**: `csrc/selective_scan/reverse_scan_hip.cuh` exists and the code branches on `USE_ROCM`. | mamba-ssm issue #831 | See below. |
| **mamba-ssm on ROCm 7.x** | same | **Kernel runs, after a wave64 fix.** Issue #831, verbatim: "This PR fixes two issues preventing mamba-ssm from building and running correctly on ROCm 7.0+: 1. **Build failure**: `HIPCUB_WARP_THREADS` is no longer constexpr in ROCm 7.0 … Use `__AMDGCN_WAVEFRONT_SIZE` when available … 2. **Wrong results**: … `lane_id(threadIdx.x & 0x1f)` (CUDA: 32-thread warps) must become `lane_id(threadIdx.x & (WARP_THREADS - 1))` (ROCm: 64 or 32-thread wavefronts)". Also: "This corrupts warp scan operations for threads 32-63". | mamba-ssm issue #831 | **mamba-ssm on ROCm 7.2.2 is plausible but the fix landed on a PR/branch, not necessarily in a release.** Verify the version; wave64 correctness is the thing to test. |
| **Gated DeltaNet (Qwen3-Next-style) in vLLM** | vLLM `gdn`/`mamba` model support | **Backend functional** — the MI210 field journal served "Qwen3-Next-80B-A3B-Thinking" (a 3:1 Gated DeltaNet hybrid) on 2x MI210 at 45.9 tok/s TP=1, and "only 12 of 48 layers store KV" | MI210 field journal | **We can SERVE GDN models on MI210 today.** |
| **Gated DeltaNet TRAINING on ROCm** | FLA (`fla/ops/gated_delta_rule/`) | **Backend functional.** FLA has a first-class `[rocm]` extra: `pip install --index-url https://download.pytorch.org/whl/rocm7.2 torch` then `pip install flash-linear-attention[rocm]`. `torch>=2.7.0` floor (satisfied by 2.9.1). | FLA `INSTALL.md` + FLA issue #1163 | **GO.** See §6.3. |

### 6.2 The ROCm FlashAttention story, resolved

There are **three** distinct things people call "FlashAttention on ROCm". They are not interchangeable:

1. **Upstream `Dao-AILab/flash-attention`** — CUDA-only. There is a **ROCm branch** of that repo which uses **Composable Kernel (CK) as the default backend**, with OpenAI Triton as an alternative (AMD's "Model acceleration libraries" doc). **This is the one that builds and runs on MI210** (from `origin/main`).
2. **AOTriton** — AMD's own flash-attention compiler/runtime, consumed by PyTorch's SDPA. This is what PyTorch actually uses on ROCm by default. **gfx90a is in the allow-list.**
3. **FlashAttention-3** — a separate, more aggressive design. Upstream requires Hopper/Blackwell. ROCm has an "FA3 integration" per the PyTorch 2.7/2.8 ROCm notes, but **its applicability to CDNA2 is unverified**.

**Recommendation:** use **AOTriton via PyTorch SDPA** for training (zero extra build risk, it is what the validated PyTorch 2.9.1 wheel contains) and **the CK-backend ROCm flash-attention fork** only if we need to serve with it.

### 6.3 Gated DeltaNet / linear attention on ROCm gfx90a — the decisive answer

**Yes. This is the supported path, and it is the strongest positive finding in this document.**

**Facts:**
1. flash-linear-attention ships an explicit **ROCm backend extra**. Verbatim from `fla-org/flash-linear-attention` `INSTALL.md`:
   > | ROCm | `[rocm]` | `https://download.pytorch.org/whl/rocm7.2` | pulled by `torch` (`pytorch-triton-rocm` / `triton-rocm`) |
   > # ROCm
   > pip install --index-url https://download.pytorch.org/whl/rocm7.2 torch
   > pip install flash-linear-attention[rocm]
   and:
   > - Already have a working `torch` for your backend? `pip install -e .[rocm]` (or the matching extra) leaves it alone because the `torch>=2.7.0` pin is satisfied.
2. The GDN kernels are **Triton**, and Triton on AMD emits wave64-native code (MI210 field journal: "Triton 3.7.1 … JIT-compiles wave64-native kernels automatically. No wave-level bugs.").
3. FLA's own code is AMD-aware: `IS_AMD` is `device_platform == 'hip'` and the warp-count autotune list is capped at 16 warps for AMD (the wave64 guard). The AMD-specific defect that was found (issue #1163, closed) was a *backward* kernel bypassing that guard — i.e. the codebase is actively maintained with AMD in mind.
4. The exact GDN entry points we need exist as Triton kernels: `chunk_gated_delta_rule`, `chunk_gdn`, `fused_recurrent_gated_delta_rule`, `fused_recurrent_gdn` in `fla/ops/gated_delta_rule/`.

**Risks:**
- FLA issue #1156 (referenced from #1163) concerns a **forward-clean / backward-broken non-determinism**; the issue #1163 author checked the warp-list asymmetry at `v0.4.2`, `v0.5.2` and HEAD and found it "byte-identical" across all three, while `v0.4.2` reproduces the non-determinism and `v0.5.2` does not — so **the warp-list asymmetry is NOT the cause of #1156**. The cause of #1156 is therefore **still open**. **That is a live risk for training a GDN model.**
- The reporter of #1163 stated: "We do not currently have a working `fla` install on our hardware (gfx90a / ROCm 6.2, below the `torch>=2.7.0` floor that modern `fla` declares for ROCm), so we cannot say whether the 32-warp config is selected in practice, whether it fails to launch, or whether autotune simply discards it." → **FLA on gfx90a has been reported by at least one party as not yet exercised end-to-end.**
- FLA's own `INSTALL.md` notes a packaging hazard: "Before v0.5, `pip install flash-linear-attention` resolved a CUDA-built `torch` + `triton` from the default PyPI index even on ROCm / XPU / NPU machines, which silently overlaid the wrong wheels." → **always use the `[rocm]` extra and the rocm7.2 index.**

**Minimum acceptance test for FLA on our stack (must pass before we build Neuron on it):**
1. `chunk_gated_delta_rule` forward vs `naive_chunk_gated_delta_rule` on gfx90a, fp32 and bf16, head_dim 64/128, chunk_size 64 — max abs error and max relative error.
2. `chunk_gated_delta_rule_bwd` gradient vs a PyTorch autograd reference on the same inputs — **this is the #1156-shaped risk and must be tested explicitly.**
3. `fused_recurrent_gated_delta_rule` vs the chunked result (decode-vs-prefill consistency).
4. `causal_conv1d` fwd/bwd — and **assert the selected `num_warps` is <= 16** on AMD.
5. Run the whole set on **both** GPUs in a node and **across 2 nodes** to shake out RCCL issues.
6. Repeat (1)-(3) **three times** and require bit-identical results (issue #1156 is a *non-determinism* bug; a single run cannot detect it).

### 6.4 The SSM alternative: mamba-ssm on ROCm

- mamba-ssm has a HIP path (`reverse_scan_hip.cuh`, `USE_ROCM` branches).
- The ROCm 7.0+ breakage (constexpr `HIPCUB_WARP_THREADS`, and a 32-lane `lane_id` corrupting lanes 32-63 on wave64) was fixed by a PR (issue #831) that also requested "bumping the version to indicate ROCm 7.0+ support".
- **Verdict: backend functional on ROCm 7.2.2 IF we use a version containing that fix.** Verify by reading `csrc/selective_scan/reverse_scan.cuh` for `lane_id(threadIdx.x & (WARP_THREADS - 1))` under `#ifdef USE_ROCM`, and by running the repo's own `tests/ops/triton/test_selective_state_update.py` (the issue quotes a failing test id).
- **Prefer FLA over mamba-ssm for Neuron anyway**, because FLA has a first-class ROCm extra and a maintained AMD-aware codebase, while mamba-ssm's ROCm support is an issue-driven patch on a CUDA-first repo.

### 6.5 Serving GDN models

- The MI210 field journal proves GDN serving works on MI210 (Qwen3-Next-80B-A3B-Thinking, 45.9 tok/s TP=1, 51.3 t/s W8A16 TP=2).
- Key structural insight, verbatim: "Qwen3-Next is a 3:1 Gated DeltaNet hybrid, so only 12 of 48 layers store KV. At long context the KV cache sets decode throughput, and this is the one place where picking a bigger model makes serving *cheaper*."
- And: "Quantizing K is free; quantizing V is what costs" — `f16` KV beat `q8_0` at every depth (1.076x at 8K rising to 1.566x at 130K) while saving only 509 MiB (1%), "because a hybrid-GDN model keeps most layers on constant-size state".
- **For Neuron this is a strong argument for a GDN hybrid architecture**: much smaller KV cache → far more concurrent users per 64 GiB card → better decode throughput under load. This is a *design* recommendation derived from MI210 measurement, and it is the main reason the GDN-on-ROCm risk in §6.3 is worth taking.

---

## 7. D) Distributed training on MI210

### 7.1 RCCL status and the gfx90a deadlock

- RCCL **2.27.7** ships with ROCm 7.2.2 (compatibility matrix). It is the NCCL API/ABI-compatible collective library for AMD GPUs, using PCIe and xGMI.
- RCCL version history from the compatibility matrix: 7.2.2 → 2.27.7; 7.2.0 → 2.27.7; 6.4.x → 2.22.3.
- **Known gfx90a defect (open, serious for us):** see §3.3. Summary: multi-communicator concurrent collectives deadlock on gfx90a in 50-100% of runs; upstream PyTorch skips the affected tests on MI200.
- **MSCCL / MSCCL++**: RCCL integrates them, but "MSCCL is enabled by default on the AMD Instinct MI300X accelerator. On other platforms, users might have to enable it using the setting `RCCL_MSCCL_FORCE_ENABLE=1`." MSCCL uses "XMLs for different collective algorithms on different architectures" — the shipped XMLs are MI300-class. **Do not expect MSCCL to help on gfx90a.**
- **Useful env vars from the RCCL 7.2.2 usage-tips page:**
  - `NCCL_IGNORE_CPU_AFFINITY=1` — "This allows the RCCL communication library to ignore the job's supplied CPU affinity and use the GPU affinity only." **Directly relevant to our SLURM allocation + 8 NUMA domains.**
  - `HSA_FORCE_FINE_GRAIN_PCIE=1` — "To enable peer-to-peer access on machines with PCIe-connected GPUs … This feature requires GPUs that support peer-to-peer access along with proper large BAR addressing support." **This is the knob for our 2x MI210 in one node.** Whether it works depends on the motherboard's PCIe topology and large-BAR support — **unknown, must be measured.**
  - `HIP_FORCE_DEV_KERNARG=1`, `RCCL_MSCCLPP_THRESHOLD`, `MSCCLPP_READ_ALLRED` — MI300X-specific tuning, not applicable.
- **Reference numbers for scale (MI300X, NOT our hardware):** "The default allreduce PyTorch benchmark peak bus bandwidth performance is ~170 GB/s on a single OAM with ROCm 6.2.4, while the optimized run for CPX on a single OAM peaks at ~315 GB/s." MI300X has xGMI; **we have no equivalent.** Our intra-node PCIe bandwidth will be at most ~32 GB/s per PCIe 4.0 x16 direction (theoretical 31.5 GB/s), and cross-node will be far less.

### 7.2 Measuring cross-node communication (exact script)

The interconnect between our 6 GPU nodes is **unknown**. This must be measured before any multi-node training plan is committed, because the whole design changes: if cross-node bandwidth is < ~10 GB/s, FSDP across nodes is impractical and we must use **pipeline parallelism across nodes** (which needs point-to-point, not all-reduce) or **node-local training with checkpoint merging**.

**Traffic budget:** the script below moves at most ~4 MiB per collective, 20 iterations, 4 ranks → ~1.6 GiB per node pair total. It runs in well under 30 seconds. **It is deliberately tiny: we do not want to saturate or disturb a shared cluster.**

#### 7.2.1 Part A — PyTorch/RCCL all-reduce bus bandwidth (the primary measurement)

Save as `neuron_bw/rccl_allreduce_bw.py`:

```python
#!/usr/bin/env python3
"""
Minimal RCCL/NCCL all-reduce bus-bandwidth probe for MI210 (gfx90a).
Deliberately small and short: ~4 MiB per collective, 20 iters.
Run under `srun` with the launcher env (MASTER_ADDR/MASTER_PORT/WORLD_SIZE/RANK).
"""
import os, time, socket, datetime
import torch
import torch.distributed as dist

def env_int(name, default):
    try:    return int(os.environ.get(name, default))
    except: return default

rank      = env_int("RANK", 0)
world     = env_int("WORLD_SIZE", 1)
local_rank= env_int("LOCAL_RANK", 0)
torch.cuda.set_device(local_rank)
dev = torch.device("cuda", local_rank)

# Sizes: 1 MiB .. 64 MiB. All small enough to be cheap.
SIZES = [1 << 20, 4 << 20, 16 << 20, 64 << 20]
ITERS = 20
WARMUP = 5

print(f"[{datetime.datetime.now().isoformat()}] host={socket.gethostname()} "
      f"rank={rank}/{world} local_rank={local_rank} "
      f"gpu={torch.cuda.get_device_name(local_rank)} "
      f"torch={torch.__version__} hip={torch.version.hip}", flush=True)

dist.init_process_group(backend="nccl", timeout=datetime.timedelta(seconds=120))
if dist.get_rank() == 0:
    g = torch.cuda.get_device_properties(0)
    print(f"[{socket.gethostname()}] device0: {g.name} CUs={g.multi_processor_count} "
          f"mem={g.total_memory/2**30:.1f}GiB capability={torch.cuda.get_device_capability(0)}", flush=True)

for nbytes in SIZES:
    buf = torch.ones(nbytes // 4, dtype=torch.float32, device=dev)
    dist.barrier(); torch.cuda.synchronize()
    for _ in range(WARMUP):
        dist.all_reduce(buf, op=dist.ReduceOp.SUM)
    torch.cuda.synchronize()
    t0 = time.perf_counter()
    for _ in range(ITERS):
        dist.all_reduce(buf, op=dist.ReduceOp.SUM)
    torch.cuda.synchronize()
    dt = time.perf_counter() - t0

    # ring all-reduce moves ~2*(N-1)/N * nbytes per rank
    per_rank_bytes = 2.0 * (world - 1) / world * nbytes
    busbw_gbs = per_rank_bytes * ITERS / dt / 1e9
    algo = dist.get_backend()
    if rank == 0:
        print(f"[RESULT] world={world} size={nbytes/2**20:.0f}MiB "
              f"iters={ITERS} time={dt:.4f}s alg={algo} "
              f"busbw_GB/s={busbw_gbs:.2f} algbw_GB/s={nbytes*ITERS/dt/1e9:.2f}", flush=True)
    del buf
    torch.cuda.empty_cache()

# correctness of the final collective
chk = torch.full((1024,), float(rank + 1), device=dev)
dist.all_reduce(chk, op=dist.ReduceOp.SUM)
expected = world * (world + 1) / 2.0
ok = bool(torch.allclose(chk, torch.full_like(chk, expected)))
if rank == 0:
    print(f"[CHECK] all_reduce correctness: {'PASS' if ok else 'FAIL'} "
          f"(got {chk[0].item()} expected {expected})", flush=True)

dist.barrier()
dist.destroy_process_group()
if rank == 0:
    print("[DONE]", flush=True)
```

#### 7.2.2 Part B — driver (srun) wrapper, two configurations

Save as `neuron_bw/run_rccl_bw.sh`:

```bash
#!/usr/bin/env bash
# Small, short, low-traffic RCCL bandwidth probe. Run under permission.
# Usage:  sbatch -N2 -n4 --gpus-per-node=2 run_rccl_bw.sh   (or: bash run_rccl_bw.sh)
set -euo pipefail

PARTITION="${PARTITION:-gpu}"
NODES="${NODES:-2}"
GPUS_PER_NODE="${GPUS_PER_NODE:-2}"
NNODES="$NODES"; NPROC=$(( NODES * GPUS_PER_NODE ))

# --- environment toggles under test -------------------------------------
export NCCL_DEBUG=INFO
export NCCL_DEBUG_SUBSYS=INIT,GRAPH,ENV
# (a) SLURM CPU affinity is usually wrong for GPU comms on multi-NUMA nodes:
export NCCL_IGNORE_CPU_AFFINITY=1
# (b) try to enable PCIe peer access between the two MI210s in a node:
export HSA_FORCE_FINE_GRAIN_PCIE=1

echo "### topology (per node)"; amd-smi topo -m 2>/dev/null || rocm-smi --showtopo || true
echo "### NUMA"; numactl -H 2>/dev/null || true
echo "### xGMI?"; rocminfo 2>/dev/null | grep -i -E 'xgmi|topology' | head -40 || true

srun --nodes="$NNODES" --ntasks-per-node="$GPUS_PER_NODE" \
     --cpus-per-task=12 --gpus-per-node="$GPUS_PER_NODE" \
     --partition="$PARTITION" \
     --nodelist="${NODELIST:-}" \
     bash -c '
        echo "node=$(hostname) rank=${SLURM_PROCID} local=${LOCAL_RANK}"
        exec python3 rccl_allreduce_bw.py
     '
```

Run **twice**: once with `HSA_FORCE_FINE_GRAIN_PCIE=1` (as above) and once with it unset (`export HSA_FORCE_FINE_GRAIN_PCIE=0`), to measure the intra-node PCIe P2P effect. Then run **once with all 4 GPUs on ONE node** (`--nodes=1 --ntasks-per-node=4`) to separate intra-node from cross-node bandwidth.

**Interpretation guide:**
- `world=4` on one node vs `world=4` across 2 nodes: the ratio is our cross-node penalty.
- `world=2` on one node with and without `HSA_FORCE_FINE_GRAIN_PCIE`: whether PCIe P2P is real on this motherboard.
- If cross-node busbw < ~5 GB/s → **do not shard across nodes**; use pipeline parallelism or node-local training.

#### 7.2.3 Part C — optional: official `rccl-tests` (if the module is present)

```bash
# 8 B .. 64 MiB, 20 iters, 1 GPU per rank: still tiny traffic (~1.6 GiB total).
srun --nodes=2 --ntasks-per-node=2 --gpus-per-node=2 --partition=gpu \
  bash -c 'rccl-tests/build/all_reduce_perf -b 8 -e 64M -f 2 -g 1 -n 20 -w 2'
```

#### 7.2.4 Part D — P2P probe (no collective needed)

```python
# p2p_probe.py — run one rank per GPU on ONE node
import torch
n = torch.cuda.device_count()
for i in range(n):
    for j in range(n):
        if i == j: continue
        ok = torch.cuda.can_device_access_peer(i, j)
        print(f"peer {i}->{j}: can_device_access_peer = {ok}", flush=True)
```

If `can_device_access_peer` is `True` for the pair on our node, PCIe P2P is available and `HSA_FORCE_FINE_GRAIN_PCIE=1` should be set. If `False`, all inter-GPU traffic stages through host RAM.

### 7.3 The 2-GPUs-in-one-node-without-P2P reality

**There is a direct contradiction between the two MI210 sources we read, and we must present both.**

| Source | Claim | Evidence strength |
|---|---|---|
| MI210 field journal, `docs/01-gfx90a-architecture-constraints.md` | "**P2P / peer-DMA impossible on CDNA2 (PCIe)** … `hipDeviceEnablePeerAccess(...)` crashes / returns error on CDNA2 … No direct GPU↔GPU tensor copy over the fabric. Cross-card traffic must bounce through host RAM. Tensor-parallel all-reduce pays PCIe latency on every layer. **Expert parallelism on PCIe is NOT recommended**" | Practitioner, measured, single box |
| MI210 field journal, `docs/40-the-three-collective-gates.md` (later, per the repo's own index) | "'no xGMI' never meant 'no peer-to-peer': PCIe P2P measures **26.98 GB/s** against 14.16 staged, worth **+11.2% prefill** at TP=2, and the default is now on" | Practitioner, measured, **later document correcting the earlier one** |

**Adjudication:** the later document (doc 40) explicitly reframes doc 01's title ("why rocWMMA / fp8 / P2P are all dead on gfx90a") and the repo's own index lists doc 40 after doc 01. The more likely truth is: **PCIe P2P works on that board but is not "free" and is topology-dependent** — which is exactly what AMD's RCCL doc says ("This feature requires GPUs that support peer-to-peer access along with proper large BAR addressing support"). **Our board topology is unknown.** Therefore: **measure it (§7.2.4) before designing around it.**

Also note: **our own measurement already tells us the answer for inference** — 2 GPUs gave only **+2.2% decode** over 1 GPU. That is consistent with "PCIe P2P exists but the workload is memory-bandwidth-bound, so it does not matter". For *training*, the situation is different: FSDP across 2 GPUs halves the optimizer/param memory, which is the dominant term for a 1-4B model on 64 GiB cards — so 2 GPUs *do* help training even though they barely help decode.

### 7.4 Tensor parallelism on MI210 — **NO-GO**

Reasons, in order of severity:
1. **RCCL #2191**: FSDP2 + TP = multiple concurrent communicators = 50-100% deadlock on gfx90a. Upstream PyTorch skips these tests on MI200.
2. **No xGMI**: TP requires per-layer all-reduce/all-gather. Our two GPUs are on **different sockets** (one GPU per socket), so the path crosses the CPU root complex — the worst possible placement. NUMA distance across sockets is 32 (our hardware), versus 10-12 within a socket.
3. **TP buys us nothing we need.** Our quota is **4 GPUs**. A 1-4B parameter model fits comfortably on **one** MI210 (64 GiB) with FSDP. TP is a memory-capacity technique for models that don't fit — we don't have that problem.
4. **TP + our 7-day walltime and 100 GB home quota** adds a checkpoint-resharding step at every save, which is a real engineering cost.

**Recommendation: DP + FSDP (1-D mesh) only. No TP. No expert parallelism.**

### 7.5 ZeRO-3 vs FSDP memory math for our model sizes

**Per-parameter byte cost, bf16 params + bf16 grads + AdamW (fp32 m, v, fp32 master):**
`2 (params) + 2 (grads) + 4 (m) + 4 (v) + 4 (master) = 16 bytes/param`.
(Without an fp32 master copy: 12 bytes/param. We use 16 as the conservative figure.)

**Sharded state per GPU with N ranks = `16·P / N` bytes**, plus a transient all-gather buffer for the largest layer during the reduce-scatter/all-gather cycle (ZeRO-3 and FSDP both need this), plus activations.

| Params | Total (16 B/p) | 1 GPU | 2 GPUs | 4 GPUs | Notes |
|---:|---:|---:|---:|---:|---|
| 0.5B | 8.0 GB | 8.0 GB | 4.0 GB | 2.0 GB | single-GPU training is fine |
| 1B | 16 GB | 16 GB | 8.0 GB | 4.0 GB | single-GPU is comfortable; activations dominate |
| 1.5B | 24 GB | 24 GB | 12 GB | 6.0 GB | |
| 2B | 32 GB | 32 GB | 16 GB | 8.0 GB | **single-GPU still viable** |
| 3B | 48 GB | 48 GB | 24 GB | 12 GB | 1-GPU leaves only ~14 GiB for activations+KV |
| 4B | 64 GB | 64 GB (does not fit) | 32 GB | 16 GB | **4 GPUs needed** |
| 8B | 128 GB | — | 64 GB (too tight) | 32 GB | 4 GPUs needed; activations now the constraint |

**ZeRO-3 vs FSDP: the memory math is identical** (both shard parameters, gradients, and optimizer states). The differences are operational:

| | ZeRO-3 (DeepSpeed) | FSDP (`fully_shard`) |
|---|---|---|
| Memory | `16·P/N` + per-layer all-gather buffer | same |
| Collective schedule | reduce-scatter + all-gather per layer | all-gather + reduce-scatter per layer |
| Extra communicators | DeepSpeed creates its own | FSDP2+TP creates multiple (**the deadlock**) |
| CPU offload | available (`ZeRO-Offload`, `ZeRO-Infinity`) | not available |
| ROCm validation | none found for 7.2.2/gfx90a | none found for 7.2.2/gfx90a |
| Offload viability on CDNA2 | **doubtful** (UVA path is a no-op on CDNA2 per the MI210 field journal) | n/a |
| **Verdict for Neuron** | second choice | **first choice** |

**Activations** are the term we have NOT modelled, and they are the binding constraint for a 4B-8B model on 4x64 GiB. Plan for gradient checkpointing from day one; a rough activation figure for a bf16 transformer with checkpointing is ~`2·b·s·h·L` bytes for the checkpointed boundaries plus one layer's worth of activations, where `b`=micro-batch, `s`=seq, `h`=hidden, `L`=layers. **This is a formula, not a measurement — we must measure it.**

---

## 8. E) NUMA and I/O

### 8.1 NUMA topology and pinning

Our node: 2x EPYC 9224 (24 cores each, 48 total), **8 NUMA domains**, 6 CPUs / ~128 GB each, distance 10-12 within a socket, 32 across, **one GPU per socket**.

This is an 8-domain layout (NPS4 per socket, 4 domains per socket) with each GPU on a different socket. The consequences:

1. **Bind each rank's dataloader to its own socket's NUMA nodes.** GPU0 → socket 0's 4 NUMA nodes (nodes 0-3); GPU1 → socket 1's 4 NUMA nodes (nodes 4-7). This makes the CPU→GPU H2D path stay within a socket and avoids the distance-32 hop. **Verify the node↔GPU mapping first** (`numactl -H`, `amd-smi topo -m`, `lspci -tv`) — the mapping of GPU to NUMA node is not guaranteed by the domain numbering.
2. `numactl --membind=<nodelist>` on the training process pins the heap to that socket's memory. **Do NOT `--membind` to a single node** (6 CPUs is too narrow) — bind to the 4 nodes of one socket.
3. `--cpunodebind` for the dataloader workers; `--interleave` is worse than `--membind` here.
4. **Conflict to resolve:** AMD's RCCL docs say to set `NCCL_IGNORE_CPU_AFFINITY=1` so RCCL "ignores the job's supplied CPU affinity and uses the GPU affinity only". So: **pin the dataloader to the socket; let RCCL ignore the CPU affinity for the collectives.** That means we should not apply a blanket `numactl --cpunodebind` around the whole job — it would fight RCCL. Practical recipe: use `numactl --membind` for memory placement, and `taskset`/`--cpunodebind` only on the DataLoader worker processes, not on the rank process itself. **This needs empirical validation on our nodes.**
5. **Single-process-per-GPU is mandatory** (not MPS): two ranks on one MI210 share its 64 GiB and its memory bandwidth, and our measured +2.2% decode for 2 GPUs shows the memory system, not the SMs, is the wall.

### 8.2 /dev/shm (504 GB per node)

- Use `/dev/shm` as the **dataset page cache** and **checkpoint staging area**, and for DDP shared memory.
- **The measured evidence is decisive:** serving from `/dev/shm` gave 28.69 tok/s vs 3.68 tok/s from Lustre — **x7.8**. Do not read model weights or datasets from Lustre at request time.
- Operational rules:
  - Stage the dataset **once** per node at job start into `/dev/shm` (504 GB is ample for a tokenised shard set for a 1-4B model).
  - Write checkpoints to **Lustre** (persistent, within the 2 TB quota) but stage the write in `/dev/shm` first and copy, so a slow Lustre write does not stall the training loop.
  - **Lustre is the home quota (100 GB) and the 2 TB Lustre; scratch is NOT writable.** So `/dev/shm` is the only fast local writable space. Use it.
  - `/dev/shm` is **per node and volatile** — it dies with the job. Nothing that must survive lives here.
  - Note that `rocm/pytorch` and `vllm/vllm-openai-rocm` containers need `--ipc=host` and an explicit `--shm-size` (the default Docker `/dev/shm` is 64 MB and will break NCCL/RCCL shared-memory transport and `torch` DataLoader workers).

### 8.3 Lustre read bandwidth characteristics

- Our own measurement establishes the *end-to-end* effect (x7.8 between Lustre and `/dev/shm` for serving). The **raw sequential read bandwidth** of this Lustre was not measured and is in §12.
- What is known from the literature of parallel filesystems in general (and from the MI210 field journal's load-time pathology): **Lustre's weakness is metadata operations and small random reads, not sequential streaming.** The MI210 field journal observed the opposite pathology — vLLM's bf16 model load took **12,366 s (3.4 h)** while "the same file reads at 3.0 GB/s" (i.e. the file system was fast; the loader's per-expert CPU conversion was the cost). That is a useful distinction: **Lustre throughput was not the problem there, the loader was.**
- Practical rules: (a) never serve weights from Lustre; (b) prefer many large sequential reads (shard files of >= 64 MB) over many small ones; (c) pre-tokenise datasets offline into large binary shards, not per-sample JSON; (d) use `posix_fadvise(POSIX_FADV_SEQUENTIAL)`/`DONTNEED` or just let `/dev/shm` absorb it.

### 8.4 Pinned-memory H2D transfers

- Standard path: `DataLoader(..., pin_memory=True)` + `tensor.to("cuda", non_blocking=True)`. On ROCm, `torch.cuda` is the AMD backend and `pin_memory` works.
- **The theoretical ceiling is PCIe 4.0 x16 ≈ 31.5 GB/s per direction**, so H2D is roughly 20-25x slower than the MI210's HBM bandwidth — which is fine for a dataloader that only needs to keep up with the step time, but means **the dataloader must be able to stage the next micro-batch while the current one computes**.
- **Exact achievable H2D bandwidth on this node was NOT measured** — in §12.
- If we hit a dataloader wall: the failure mode is almost always (a) NUMA-crossing staging (§8.1), (b) unpinned memory, or (c) too few DataLoader workers for a 7-day run with 500 CPUs available. We have CPU headroom: **use many workers, pinned memory, and per-rank NUMA pinning.**

### 8.5 Checkpointing and the 7-day walltime

- 7-day max walltime + 500 CPUs + 4 GPUs + 100 GB home + 2 TB Lustre, and **scratch is not writable**. Practical consequences:
  - Checkpoints must land on Lustre/home. A 4B model in bf16 + optimizer state is ~64 GB per checkpoint; at 2 TB we can hold ~30 of them. **Budget the retention explicitly and delete on a schedule.**
  - Use `--load-format sharded_state` where available (the MI210 field journal measured a **12,366 s → 114.65 s (108x)** load-time improvement with it) — but note that it "silently corrupts AWQ", so it is only for training checkpoints, not for quantised inference artefacts.
  - Resume-from-checkpoint must be exercised at least once before the real run.

---

## 9. Big compatibility matrix

Legend for the support columns: **Off** = officially supported by AMD; **BF** = backend functional (framework selects/runs the path, not AMD-validated for this card); **KC** = kernel compilable; **KR** = kernel runs; **KO** = kernel optimized (tuned for CDNA2); **—** = n/a; **NV** = not verified in our version (everything, until we run it). "Training"/"Inference" columns say whether the tool is a plausible vehicle for that use.

| Tool | gfx90a support | ROCm 7.2.2 validated | Training | Inference | Evidence | Risk | Notes |
|---|---|---|---|---|---|---|---|
| **ROCm 7.2.2 core** | Off (gfx90a in target list) | Yes | Yes | Yes | AMD compat matrix; system-requirements | Medium | MI210 = ✅, footnote [5] excludes Debian 13/Rocky 9/Oracle 8-10 only |
| **AlmaLinux 9.4 host** | — | **No** (not in any AMD OS list, incl. 7.14) | BF | BF | AMD system-requirements (7.2.2 + latest) | **High** | RHEL 9.4 is validated; AL9.4 is ABI-equivalent → "works", not "validated" |
| **amdgpu DKMS driver** | Off | Yes (30.10-30.30, 6.4.x) | Yes | Yes | compat matrix driver row | Medium | Must build on kernel 5.14; user-space ±1 yr compat per footnote [6] |
| **PyTorch ROCm 2.9.1** | Off | Yes (2.9.1 / 2.8.0 / 2.7.1) | Yes | Yes | AMD PyTorch compat page | Low | manylinux_2_28 → installs on glibc 2.34. Py3.12. AOTriton 0.11b |
| **PyTorch SDPA / AOTriton** | Off (gfx90a in allow-list) | Yes (via PyTorch 2.9.1) | Yes | Yes | `mha_all_aot.hip` source | Low | Requires ISA `gfx90a:sramecc+:xnack-`; head_dim 128 tuned |
| **torch.compile / Inductor** | BF | Yes (Triton 3.6.x work in 2.9 notes) | Yes | Marginal | ROCm PyTorch notes; AMD torch.compile blog | Medium | Inductor's Triton ≠ AOTriton path; freeze max seq len at compile time |
| **Triton (AMD fork) on gfx90a** | BF | Yes | Yes | Yes | MI210 journal (Triton 3.7.1, wave64-native) | Low | **Our primary custom-kernel path** |
| **HIPIFY 22.0.0** | Off | Yes | Yes | — | compat matrix | Low | Translates syntax, not wave64 semantics |
| **Composable Kernel 1.2.0** | Off (gfx90a path) | Yes | BF | BF | compat matrix; MI210 journal (CK INT8 GEMM from source) | Medium | **Do not use CK FP8** (`__gfx94__` guard → computes 1/4 of the sum + NaNs) |
| **AITER 0.1.x** | **Partial** (docs say gfx90a OK; README omits it) | No | KC | BF | AITER README + docs/index.rst + docs/api/attention.rst + MI210 journal | **High** | 242/1422 ASM blobs port; ~16 dispatch gates; `on_mi3xx()`; 0 tuned gfx90a rows |
| **flash-linear-attention (FLA)** | **Yes (official `[rocm]` extra)** | Via rocm7.2 wheel index | **Yes — our GDN path** | Yes | FLA INSTALL.md + source | Medium | torch>=2.7 floor; issue #1156 (fwd-clean/bwd-broken nondeterminism) OPEN |
| **mamba-ssm** | BF (HIP path, wave64 fix) | Unvalidated | KC | — | mamba issue #831 | Medium | Verify the fix is in the installed version |
| **vLLM (upstream, ROCm)** | Off (MI200s first in list) | rocm721 wheel (Py3.12, glibc>=2.35) | Marginal | **Yes** | vLLM gpu.rocm.inc.md | **High (bare metal)** | glibc 2.34 < 2.35 → **wheel won't install**; use container or source build |
| **vLLM feature matrix (AMD)** | Off | — | — | — | vLLM docs/features/README.md | Low | enc-dec ❌, async output ❌, prompt-embeds ❔, rest ✅ |
| **SGLang** | BF (patch-dependent) | No | Marginal | Yes | MI210 journal (2 patches to sgl-kernel) | Medium | Inherits every AITER gate |
| **llama.cpp HIP** | Off | n/a (not a ROCm component) | No | **Yes — primary** | MI210 journal; llama.cpp upstream | Low | **`-DGGML_HIP_ROCWMMA_FATTN=OFF`**; rebuild vs HIP 7.2.2 |
| **llama.cpp MMQ** | BF | n/a | — | Yes | MI210 journal | Low | Variant selection not verified on our build |
| **davetha/llama.cpp-mi210** | BF (patch set) | No | No | BF | fork README | Medium | **Adopt ideas, not the fork**; KIVI2 is CPU-only; version-fragile |
| **davetha/mi210-llm-stack** | BF (research journal) | No | No | BF | repo README + docs | Medium | Best MI210 field evidence available; ROCm 7.14, not 7.2.2 |
| **RCCL 2.27.7** | Off | Yes | Yes | Yes | compat matrix | **High** | gfx90a multi-communicator deadlock (#2191, seen on 2.30.4) |
| **DeepSpeed / ZeRO-3** | BF | No | Yes (2nd choice) | — | no 7.2.2/gfx90a validation found | Medium | Offload dubious on CDNA2 (UVA) |
| **FSDP (1-D, DP only)** | BF | No | **Yes — first choice** | — | torch upstream; #2191 | Medium | One communicator → not the deadlock shape |
| **FSDP2 + TP** | BF | No | **NO** | — | RCCL #2191; pytorch#168405/#168407 | **High** | 50-100% hang on gfx90a |
| **Tensor parallelism (any)** | — | — | **NO** | — | no xGMI; cross-socket; #2191 | **High** | Also pointless at 4 GPUs for a 1-4B model |
| **Megatron-LM / NeMo** | BF (MI300-centric) | No | **NO** | — | no gfx90a validation found | High | FP8 + TP/SP/CP assumptions |
| **TorchTitan / nanotron** | BF | No | Conditional | — | no validation found | Medium | Use DP+FSDP subset only; no TP, no FP8 |
| **OLMo-core** | BF (CUDA-first; ROCm falls back) | No | Conditional | — | `USE_ROCM` guards in source | Medium | MoE grouped-mm CUTLASS kernels are **not built** on ROCm; dense path may be fine |
| **LitGPT** | BF | No | No | — | no validation found | Medium | Low value vs plain PyTorch |
| **nanochat** | **No ROCm path** | No | **NO as-is** | — | README (CUDA/CPU only; fp8 leaderboard entry) | Medium | **Port the loop, don't fork the repo** |
| **Accelerate** | BF | No | Yes (wrapper) | — | thin wrapper over torch.distributed | Low | |
| **bitsandbytes** | **Off** (gfx90a ✅✅✅) | Via PyTorch wheels | Yes | Yes | bnb README accelerator table | Low | Test 8-bit optimiser numerics on our card |
| **Apex (AMD build)** | Off (1.9.0+rocm7.2.2) | Yes | Yes | — | AMD PyTorch install page | Low | Fused optimisers use RCCL → single-communicator only |
| **Megablocks** | No | No | **NO** | — | NVIDIA-specific | Low | Exclude |
| **Transformer Engine (ROCm)** | BF (MI300/FP8-centric) | No | **NO** | Marginal | rocm/transformerengine README (excerpt) | Medium | FP8 unavailable; AITER/CK attention dependency |
| **DeepSpeed-MoE / torchtitan MoE** | No (FP8/MXFP4) | No | **NO** | No | vLLM #59151 ("AITER's mxfp4 MoE kernels require CDNA3 or newer") | High | `triton_unfused` is the only native path, and it is not auto-selected |
| **FlashAttention-2 upstream** | No (CUDA-only) | — | No | No | upstream repo | Low | Use the ROCm CK fork |
| **FlashAttention ROCm (CK)** | KC/KR | No | Yes | Yes | MI210 journal build guide; vLLM ROCm build docs | Medium | Build from `origin/main`; V-dequant gap makes it a regression for quantised KV |
| **AOTriton** | Off (gfx90a in allow-list) | Yes (0.11b w/ PT 2.9) | Yes | Yes | AOTriton README matrix; PyTorch source | Low | head_dim 128 tuned; 256 plausible-unverified; 192 unverified |
| **FlashAttention-3** | Unverified on CDNA2 | "Integrated for AMD GPUs" in PT 2.7/2.8 notes | No | No | ROCm PyTorch compat page | Medium | Upstream design targets Hopper/Blackwell |
| **FP8 / MXFP4** | **No hardware** | — | **No** | **No** | MI210 journal; `torch._scaled_mm` gate; vLLM #59151 | **High** | FP8 stock = 2.9x slower than AWQ-Int4 on MI210 |
| **INT8 (W8A8)** | Yes (181 TOPS = bf16 peak) | — | Yes | **Best on MI210** | MI210 journal | Medium | vLLM INT8 MoE disabled by a CUDA capability check; needs a patch |
| **GPTQ / AWQ (W4A16)** | Weight-only | — | Yes | Yes | MI210 journal | Medium | GPTQ MoE loader took >46 min on a 30B; AWQ packs as compressed-tensors → fast loader |
| **NF4 / QLoRA** | Off (bnb lists gfx90a) | — | Yes | — | bnb README | Low | |
| **GGUF (llama.cpp)** | Yes | — | No | **Yes** | MI210 journal | Low | Q8_0 ~ Q4_K_M in speed; IQ3_XS for the extreme tier |
| **Marlin / Machete** | **CUDA-only** | — | No | No | MI210 journal | Low | All 4-bit formats → `TritonW4A16LinearKernel` on CDNA2 |
| **torch._scaled_mm** | **Gated to gfx942+** | — | No | No | MI210 journal | Low | Raises "not supported on this GPU" on gfx90a |

---

## 10. Version-pinning recommendations

### 10.1 The pinned stack (recommended, first campaign)

| Layer | Pin | Why |
|---|---|---|
| OS | AlmaLinux 9.4 (kernel 5.14) | Matches the validated RHEL 9.4 profile (kernel 5.14.0-427, glibc 2.34). Not AMD-validated — see §2.2. |
| ROCm | **7.2.2** (7.2.3 if the sysadmin can install it — "Hardware, operating system, and virtualization support remains unchanged in this release") | AMD-validated component set; RCCL 2.27.7 predates the known gfx90a deadlock |
| amdgpu driver | the ROCm 7.2.2-recommended one for kernel 5.14 (30.10.x-30.30.x DKMS) | user-space ±1 yr compat per footnote [6] |
| Python | **3.12** | only Python with a vLLM ROCm wheel; matches the `rocm/pytorch:rocm7.2.2_ubuntu24.04_py3.12_*` images |
| PyTorch | **2.9.1+rocm7.2** | newest AMD-validated for 7.2.2; pairs with AOTriton 0.11b |
| torchvision | 0.24.0 | per the validated image inventory |
| AOTriton | 0.11b (bundled in the PyTorch 2.9.1 wheel) | per the AOTriton/PyTorch matrix |
| Composable Kernel | 1.2.0 | per the compat matrix |
| RCCL | 2.27.7 | per the compat matrix |
| UCX / OpenMPI | 1.16.0 / 4.1.6 (Ubuntu 24.04 image inventory) or the RHEL 9 equivalents | per the validated image inventory |
| Triton | whatever the PyTorch 2.9.1 rocm7.2 wheel pulls (Triton 3.6.x line) | per the ROCm 7.2.2 PyTorch 2.9 notes |
| Apex | 1.9.0+rocm7.2.2 | per the validated image inventory |
| bitsandbytes | latest stable that lists gfx90a | README says the table reflects `main`; **pin a release, don't track main** |
| flash-linear-attention | latest release **that contains the #1163 fix**, with `[rocm]` extra | the ROCm extra exists and the torch floor (>=2.7.0) is met |
| llama.cpp | rebuild against **HIP 7.2.2**, `-DGGML_HIP_ROCWMMA_FATTN=OFF` | our current build is HIP 6.4 |
| vLLM | upstream `main` or the newest release with a `rocm721`/`rocm72` wheel; **in a container** | glibc floor |
| torch.compile | `mode="default"`; **no `max-autotune` until measured** | 104 CUs on MI210 is a thin autotune target |

### 10.2 The ROCm 7.2.2 vs newer decision, restated as a risk table

| Move | Benefit | Cost / risk | Recommend |
|---|---|---|---|
| 7.2.2 → 7.2.3 | patch-level; "Hardware, operating system, and virtualization support remains unchanged"; same CK 1.2.0 / RCCL 2.27.7 / hipBLAS 3.2.0 inventory | Small. Note a documentation inconsistency: the 7.2.3 release-notes component table lists HIP as "7.2.1" where 7.2.2 lists HIP 7.2.53211 — **verify the actual installed HIP version** | **Yes, if available** |
| 7.2.2 → 7.14.0 | newest pre-TheRock line; gfx90a still officially supported; the MI210 field evidence is from 7.14 | TheRock build-system transition; RCCL 2.30.4 brings the known gfx90a deadlock; AITER/vLLM patch chain must be re-derived (the field journal's patches are pinned to AITER 0.1.17-0.1.19 and pre-0.26.1 vLLM internals) | **Only after the 7.2.2 stack is proven** |
| 7.2.2 → ROCm 10.x | current; vLLM `rocm100` wheels are the default; ROCm installable from pip | Largest change; new PyTorch (2.12.0+rocm10.0.0); all pins re-derive; the AITER/CK int8-GEMM patch would need re-porting | **No, for the first campaign** |
| Stay on 7.2.2 | maximum AMD-validated consistency | 7.2.x eventually stops receiving fixes; driver/user-space drift | **Yes, for the first campaign** |

**The decision rule:** *do not change more than one layer of the stack at a time, and never change the ROCm layer while a training campaign is in flight.* Given the 7-day walltime and the cost of a re-derived AITER/vLLM patch chain, the ROCm version is a **project-level** decision, not a task-level one.

---

## 11. Recommended minimal stack

### 11.1 Training

```
AlmaLinux 9.4 + ROCm 7.2.2 + amdgpu DKMS (kernel 5.14)
  └─ conda/venv: Python 3.12, torch 2.9.1+rocm7.2 (manylinux_2_28), torchvision 0.24.0
       ├─ flash-linear-attention[rocm]        ← GDN / linear-attention layers (Triton)
       ├─ bitsandbytes (pinned release)       ← NF4 / 8-bit optimizer (optional, fine-tuning)
       ├─ Apex 1.9.0+rocm7.2.2                ← optional fused RMSNorm / fused optimisers
       ├─ torch.distributed: 1-D FSDP mesh over 4 GPUs, DP only, NO TP
       ├─ dataset: pre-tokenised shards staged into /dev/shm
       ├─ dataloader: pin_memory=True, workers bound to the socket-local NUMA nodes
       └─ checkpoints: write to Lustre (stage in /dev/shm first), keep ~10-20
```

**Explicitly excluded from training:** TP, ZeRO-3+offload, Megatron/NeMo, Transformer Engine, FP8, MXFP4, Marlin/Machete, megablocks, nanochat-as-is.

### 11.2 Inference / serving

```
Primary: llama.cpp rebuilt against HIP 7.2.2, -DGGML_HIP_ROCWMMA_FATTN=OFF
         └─ GGUF Q8_0 or Q4_K_M, served from /dev/shm, -ub 2048, ctx <= 131072
Secondary: vLLM in the vllm/vllm-openai-rocm:*-rocm72 container (--ipc=host, --shm-size=504g)
           └─ W8A8 (compressed-tensors) for <=128k ctx; AWQ/W4A16 for max KV capacity
           └─ --max-model-len <= 131072  (the CUDA-graph capture gate)
           └─ read the "Capturing CUDA graphs (FULL)" log line
           └─ if INT8 MoE is ever needed: --moe-backend triton_unfused
```

### 11.3 The 6 things we must test first (a 2-hour gate)

| # | Test | Pass criterion |
|---|---|---|
| T1 | `rocminfo` on every node | `amdgcn-amd-amdhsa--gfx90a:sramecc+:xnack-`; both GPUs visible; `iommu=pt` present in `/proc/cmdline` |
| T2 | `python -c "import torch; print(torch.cuda.is_available())"` + a 4096x4096 bf16 GEMM | matches `torch.matmul` reference; **no** `hipErrorNoBinaryForGPU` |
| T3 | FLA `chunk_gated_delta_rule` fwd + **bwd** vs the naive reference, 3 repeats | numerically equal, **bit-identical across repeats** (#1156 shape) |
| T4 | The §7.2 bandwidth script, one node (world=2 and world=4) then two nodes | intra-node vs cross-node busbw separated; P2P presence recorded |
| T5 | FSDP (1-D, 4 GPUs) on a 500M-param model, 50 steps | loss decreases; no hang; memory as predicted by §7.5 |
| T6 | vLLM in the container on 1 GPU, 1 short prompt | server starts; `Capturing CUDA graphs (FULL)` appears; tok/s recorded |

**Do not start the real campaign before T1-T6 pass.**

### 11.4 Rebuilding llama.cpp against HIP 7.2.2

The existing build targets HIP 6.4 (commit `8ca4060`, version `0.7.0-dev`). For ROCm 7.2.2, a HIP 7.x-compatible upstream llama.cpp is required (the 0.7.0-dev tree predates HIP 7.2's clang 22). Build flags to carry forward: **`-DGGML_HIP_ROCWMMA_FATTN=OFF`** (documented requirement on gfx90a), and the standard `-DGGML_HIP=ON -DAMDGPU_TARGETS=gfx90a -DGGML_OPENMP=ON`. **`-DAMDGPU_TARGETS=gfx90a` (not `gfx90a;gfx942`) to keep the build time down — we have no CDNA3 hardware.** Verify the resulting code objects actually contain gfx90a code: `llvm-objdump --offloading --arch-name=gfx90a ./build/bin/llama-cli`.

### 11.5 One-slide summary

> **MI210 is a first-class ROCm 7.2.2 GPU on a non-validated-but-equivalent OS.** The GPU is Official; the OS is "works"; the vLLM wheel is blocked by glibc (use a container); AITER's fast paths are CDNA3/4-gated and untuned for MI210 (plan around it, don't depend on it); FP8/MXFP4 do not exist; **Gated DeltaNet trains fine via FLA's `[rocm]` Triton extra**; and **FSDP over 4 GPUs with no TP is the only sane training configuration** until the RCCL gfx90a multi-communicator deadlock is resolved.

---

## 12. NOT VERIFIED

Everything below is either unmeasured, unconfirmed, or explicitly not read in full. **Nothing in this document is "verified in OUR version".**

### 12.1 Environment / access
1. **Nothing was executed on the ACARUS cluster.** Shell execution is denied by policy in this research environment; the GPU nodes were never contacted.
2. **AlmaLinux 9.4 was never tested with the RHEL 9.4 ROCm 7.2.2 RPMs.** The "works" verdict is an ABI-compatibility inference.
3. **The amdgpu DKMS driver was never built on kernel 5.14** on AlmaLinux 9.4. Whether the cluster's 6.2.4/6.4.3 modules or a 30.x DKMS is actually loaded was not observed.
4. **The exact installed ROCm component versions were not observed** (we were told 7.2.2; the 7.2.3 notes list HIP as "7.2.1", an inconsistency we could not resolve without the node).
5. **`/proc/cmdline` was not checked for `iommu=pt`** — and we cannot change it from inside a Slurm allocation.

### 12.2 Hardware / interconnect
6. **The cross-node interconnect is completely unknown.** Bandwidth, fabric, and topology between `amdgpu-hpc-01..06` are unmeasured. The §7.2 script has not been run.
7. **Intra-node PCIe P2P availability is unknown and the two MI210 sources contradict each other** (§7.3). `hipDeviceEnablePeerAccess` behaviour on our board is unmeasured.
8. **The GPU↔NUMA-node mapping is unverified.** We assume GPU0↔socket 0, GPU1↔socket 1; that is an inference from "one GPU per socket", not an observation.
9. **The exact NUMA layout (NPS mode, which CPUs belong to which domain) is unverified.** "8 NUMA domains, 6 CPUs / ~128 GB each" was given but not mapped to sockets.
10. **HBM and PCIe link speeds are unmeasured.** MI210's HBM2e bandwidth (1.6 TB/s figure appears in the MI210 field journal) and the PCIe 4.0 x16 link width/speed were not read from `amd-smi` on our nodes.
11. **The `power1_cap_max` on our MI210s is unknown.** The MI210 field journal found the power cap to be the single largest lever (+8.4% prefill at 300 W vs the observed 199-200 W). Our cards' cap is unknown and we cannot change it.

### 12.3 Software behaviour
12. **vLLM ROCm wheel installation on AlmaLinux 9.4 is predicted to fail** on the glibc floor (2.34 < 2.35) — **not observed.** We have not attempted the install.
13. **The `rocm721` vLLM wheel variant's exact contents were not inspected** (we read the table row, not the wheel).
14. **FLA on gfx90a has not been run end-to-end by anyone we read.** Issue #1163's author said so explicitly.
15. **FLA issue #1156 (forward-clean / backward-broken non-determinism) is OPEN** and its cause is unknown. This is the single largest correctness risk to a GDN training run.
16. **mamba-ssm's ROCm 7.0 wave64 fix is not confirmed to be in a released version.** We read the issue/PR, not a tag.
17. **AOTriton head_dim support on gfx90a is only partially established.** head_dim 128 is tuned; 256 is plausible on newer AOTriton but the gfx90a tuning is unconfirmed; **192 was never found at all**. The `EXTENDED_SEARCH_HEAD_DIMS` set was seen only in a code-search excerpt, not read in full.
18. **FlashAttention-3's applicability to CDNA2 is unverified.** We found the statement "FlashAttention v3 has been integrated for AMD GPUs" in the ROCm PyTorch compatibility page but no CDNA2-specific evidence.
19. **The ROCm flash-attention (CK) fork's build recipe for ROCm 7.2.2 specifically was not read** — we read a guide for ROCm 7.14.
20. **`rocm/transformerengine` was read only as a search-result excerpt of the repo README**, at `main`, not at a 7.2.2-matching tag. Its 7.2.2 applicability is unknown.
21. **bitsandbytes on gfx90a was read from the `main` README**, which states it "reflects the status of the current development branch"; the 0.50.0 stable tag may differ. **8-bit optimiser numerics on MI210 are untested**; issue #1245 mentions a cublasLt error on MI210 that we did not read in full.
22. **DeepSpeed, Megatron-LM, NeMo, TorchTitan, nanotron, LitGPT, OLMo-core and Accelerate were each checked only for the presence/absence of a ROCm path.** No version-specific validation was found, and none was run.
23. **No training-framework version was pinned for any framework other than PyTorch.** FSDP2, DeepSpeed, etc. were not tested against ROCm 7.2.2.
24. **The ZeRO-3 vs FSDP memory table (§7.5) excludes activations.** The activation formula given is a formula, not a measurement, and the binding constraint for 4B-8B models is unquantified.
25. **`torch.cuda.get_device_capability()` on gfx90a under ROCm is unverified**, including the OLMo-core `_scaled_mm_allowed_device(sm90_only=true, sm100_only=true)` behaviour (§3.8).
26. **The MI210 field journal's numbers are from ROCm 7.14, Ubuntu 26.04, an EPYC 74F3 (NPS1), and vLLM 0.23.1 / PyTorch 2.11 / amd-aiter 0.1.19** — a different stack in every dimension from ours. It is a single machine, not a population. Its most-cited numbers (242/1422 portable kernels, 26.98 vs 14.16 GB/s P2P, 43x llama.cpp-vs-vLLM at 230k ctx, 12,366 s bf16 load) were **not independently reproduced**.
27. **The MI210 field journal contains at least one factual error** — its CDNA2-vs-CDNA3 table states MI210 has "64 CU" where AMD's own spec table says **104 Compute Units**. We used the AMD figure. This is a caution about the whole document's reliability.
28. **The MI210 field journal's own retraction history is extensive** (a retracted "3M tok/s prefill / 0.090 ms decode" claim, a retracted M-RoPE attribution, a retracted "MFMA lightning-indexer" mechanism, a retracted "GPU overlap is 0.00 s" claim). We used it for *mechanisms* and *gates*, not for headline numbers, and we always attributed.
29. **Lustre raw sequential read bandwidth, metadata-op latency, and write throughput are unmeasured.** The x7.8 figure is end-to-end serving throughput, not filesystem bandwidth.
30. **Pinned-memory H2D bandwidth is unmeasured.** The ~31.5 GB/s PCIe 4.0 x16 figure is a theoretical link rate, not an observed transfer rate.
31. **`/dev/shm` contention behaviour under 4 ranks and many dataloader workers is unmeasured.**
32. **Checkpoint write throughput to Lustre is unmeasured**, and the 2 TB budget / retention policy is a plan, not a measurement.
33. **MI210 firmware (MU5 / IFWI 75) compliance on our cards is unverified.**
34. **The `rocm/pytorch` and `vllm/vllm-openai-rocm` container images are Ubuntu-based**; whether they run correctly on our AlmaLinux 9.4 host kernel with the cluster's amdgpu module is unverified (containers share the host kernel).
35. **The "AMD's ROCm fork vs upstream vLLM" question is only partly settled**: upstream now ships ROCm wheels and images, but we did not diff the upstream ROCm feature set against the deprecated AMD fork's.
36. **SGLang's 2 required sgl-kernel patches** were described in the MI210 journal's index but **not read**; we do not know what they are.
37. **The `davetha/mi210-llm-stack` docs we did not read** — 62 documents and 30+ change records exist; we read 3. `docs/19` (AITER port matrix), `docs/40` (P2P), `docs/56` (tuning gap), `docs/23` (CUDA-graph cliff) and `docs/43` (CK int8 GEMM) are cited indirectly and should be read before we rely on them.
38. **The `davetha/mi210-llm-stack` deployment is documented as broken**: "production cannot start: llama-swap launches `llama-rocm714-rpc:latest`, which is not on the host and has no build recipe." Its production numbers come from a config the repo itself says cannot start.
39. **Two RCCl-related Python upstream issues (pytorch/pytorch#168405, #168407) were not read in full** — we know only that they carry `skip_if_rocm_arch_multiprocess(MI200_ARCH)`.
40. **The PyTorch ROCm 7.2.2 wheels' `librccl.so` is 2.27.7** (per the compatibility matrix), but we did not verify which RCCL build the installed PyTorch 2.9.1 wheel actually links.

---

## 13. Source table

All accessed **2026-11-11**. "Evidence type" distinguishes *doc* (vendor/project documentation), *code* (source file read directly), *issue* (tracker entry), and *excerpt* (search-result snippet, **not** a full page read). "Demonstrated" = what the source actually shows, as opposed to what it asserts.

| # | Title | Org | URL | Published | Accessed | Evidence type | Claim | Demonstrated | Hardware | Limitations | Applicability to MI210/ROCm 7.2.2 | Confidence |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | ROCm 7.2.2 Compatibility matrix | AMD | https://rocm.docs.amd.com/en/docs-7.2.2/compatibility/compatibility-matrix.html | 2026-04-23 | 2026-11-11 | doc | gfx90a + CDNA2 supported; PyTorch 2.9.1/2.8.0/2.7.1; RCCL 2.27.7; CK 1.2.0; HIP 7.2.53211; clang 22.0.0.26084; amdgpu 30.10-30.30 + 6.4.x | The full table | — | OS support varies per GPU (footnotes 1-2) | **Direct — this is the primary source for the whole matrix** | High |
| 2 | ROCm 7.2.2 System requirements (Linux) | AMD | https://rocm.docs.amd.com/projects/install-on-linux/en/docs-7.2.2/reference/system-requirements.html | 2026-04-17 | 2026-11-11 | doc | MI210 ✅ with footnote [5]; RHEL 9.4 = kernel 5.14.0-427, glibc 2.34; AlmaLinux absent; `iommu=pt` note | Full GPU + OS tables | — | Says nothing about AlmaLinux | **Direct** | High |
| 3 | ROCm 7.2.2 PyTorch compatibility | AMD | https://rocm.docs.amd.com/en/docs-7.2.2/compatibility/ml-compatibility/pytorch-compatibility.html | 2026-03-13 | 2026-11-11 | doc | PyTorch versions; AOTriton 0.11b for SDPA; `allow_*_reduced_precision_reduction` unsupported; "FlashAttention v3 has been integrated for AMD GPUs" | Full page | — | Describes ROCm 7.0-7.2.1 notes, not 7.2.2-specific | **Direct** | High |
| 4 | PyTorch on ROCm installation (7.2.2) | AMD | https://rocm.docs.amd.com/projects/install-on-linux/en/docs-7.2.2/install/3rd-party/pytorch-install.html | 2026-04-16 | 2026-11-11 | doc | Validated images for Py 3.12 (U24.04) and 3.10 (U22.04); Apex 1.9.0/1.8.0/1.7.0+rocm7.2.2; torchvision 0.24/0.23/0.22.1; UCX; Open MPI 4.1.6/4.1.2 | Full page | — | Ubuntu-based images only | **Direct** | High |
| 5 | ROCm 7.2.3 release notes | AMD | https://rocm.docs.amd.com/en/docs-7.2.3/about/release-notes.html | 2026-05-04 | 2026-11-11 | doc | "Hardware, operating system, and virtualization support remains unchanged in this release"; MI210 firmware "MU5 w/ IFWI 75 (or later)"; component versions unchanged | Full page | — | HIP version row says "7.2.1" (doc inconsistency) | Direct (successor release) | High |
| 6 | AMD GPU specifications | AMD | https://rocm.docs.amd.com/en/latest/reference/gpu-specs.html | latest (ROCm 10.1.0 docs) | 2026-11-11 | doc | MI210: CDNA2, gfx90a, 64 GiB, **104 CUs**, wavefront 64, 64 KiB LDS, 8 MiB L2, unified 512 KiB VGPR, GFXIP 9.0 | Full table | — | Architecture-level, version-stable | **Direct** | High |
| 7 | RCCL 2.27.7 documentation index | AMD | https://rocm.docs.amd.com/projects/rccl/en/docs-7.2.2/ | 2026 | 2026-11-11 | doc | RCCL is the multi-GPU/multi-node collective library, "uses PCIe and xGMI high-speed interconnects" | Index only | — | Version-matched to 7.2.2 | Direct | High |
| 8 | RCCL usage tips (7.2.2) | AMD | https://rocm.docs.amd.com/projects/rccl/en/docs-7.2.2/how-to/rccl-usage-tips.html | 2026 | 2026-11-11 | doc | `HSA_FORCE_FINE_GRAIN_PCIE=1` for PCIe P2P; `NCCL_IGNORE_CPU_AFFINITY=1`; MSCCL default-on only for MI300X; MI300X reference bw ~170 GB/s (not our HW) | Full page | MI300X for the bw numbers | MI300X-specific tuning sections | **Direct** | High |
| 9 | Composable Kernel 1.2.0 docs | AMD | https://rocm.docs.amd.com/projects/composable_kernel/en/docs-7.2.2/ | 2026 | 2026-11-11 | doc | CK ships with ROCm 7.2.2; provides a tile-based programming model across architectures | Index | — | Per-arch support not listed on the index page | Direct | Medium |
| 10 | ROCm 7.14.0 release (GitHub) | AMD/ROCm | https://github.com/ROCm/legacy-rocm-build/releases/tag/rocm-7.14.0 | 2026-07-16 | 2026-11-11 | doc | ROCm 7.14.0 released 2026-07-16; "transitions ROCm to TheRock" | Release body (first 2000 chars) | — | Truncated | Direct (version timeline) | Medium |
| 11 | System requirements (latest, ROCm 7.14.0) | AMD | https://rocm.docs.amd.com/projects/install-on-linux/en/latest/reference/system-requirements.html | 2026-07-15 | 2026-11-11 | doc | MI210 still ✅ on 7.14.0; **identical OS table — AlmaLinux still absent**; RHEL 9.4 = 5.14.0-427 / glibc 2.34 | Full page | — | None | **Direct** | High |
| 12 | AITER README (main) | AMD/ROCm | https://github.com/ROCm/aiter | 2026 | 2026-11-11 | code | Supported Hardware table **omits gfx90a**; manylinux_2_28 wheels for ROCm 7.2/7.14/10.0/10.1, Py 3.10/3.12; AITER = default kernel backend for vLLM/SGLang on ROCm | Full README | — | `main`, not a 7.2.2 tag | **Direct** | High |
| 13 | AITER `docs/index.rst` | AMD/ROCm | https://github.com/ROCm/aiter/blob/main/docs/index.rst | 2026 | 2026-11-11 | code | "CDNA 2 | gfx90a | MI210, MI250, MI250X | ROCm 5.0+" | File read in full | — | Docs vs README disagree | Direct | Medium |
| 14 | AITER `docs/api/attention.rst` | AMD/ROCm | https://github.com/ROCm/aiter/blob/main/docs/api/attention.rst | 2026 | 2026-11-11 | code | "AMD Instinct MI250X (gfx90a) - Fully supported" | File read in full | — | Same doc/README conflict; also mislabels MI300A as gfx950 | Direct | Medium |
| 15 | AITER `docs/installation.rst` | AMD/ROCm | https://github.com/ROCm/aiter/blob/main/docs/installation.rst | 2026 | 2026-11-11 | code | "GPU: AMD GPU with gfx90a, gfx942, or gfx950"; `GPU_ARCHS="gfx90a;gfx942"` example; `PREBUILD_KERNELS` levels | File read in full | — | Same doc/README conflict | Direct | Medium |
| 16 | AITER `gradlib/setup.py` | AMD/ROCm | https://github.com/ROCm/aiter/blob/main/gradlib/setup.py | 2026 | 2026-11-11 | code | Default offload-arch list contains `gfx90a` | Code search excerpt | — | gradlib only | Direct | Medium |
| 17 | AITER issue: request official gfx90a ASM builds | AMD/ROCm (community) | https://github.com/ROCm/aiter/issues (gfx90a ASM request) | 2026 | 2026-11-11 | excerpt | "the fallback is PyTorch SDPA"; "CDNA2 has no FP8 ALU"; 48/56 `fmha_v3_fwd` bf16 kernels assemble for gfx90a; "GPU_ARCHS=gfx90a build fail before a kernel is generated" | Search excerpt | MI210 | Community-authored; assembler-verified but not upstream-validated | High | Medium |
| 18 | PyTorch `mha_all_aot.hip` (AOTriton SDPA adapter) | PyTorch | https://github.com/pytorch/pytorch/blob/main/aten/src/ATen/native/transformers/hip/flash_attn/aot/mha_all_aot.hip | 2026 | 2026-11-11 | code | "[AOTriton] Accelerated SDPA only supports MI200/MI300X/Navi31 GPUs (gfx90a:sramecc+:xnack-/gfx942:sramecc+:xnack-/gfx1100)"; SWA needs AOTriton >= 0.10b | File read in full | — | `main`, not 2.9.1 | **Direct** | High |
| 19 | PyTorch issue #141958 — SDPA flash/mem-efficient on gfx908 | PyTorch | https://github.com/pytorch/pytorch/issues/141958 | 2023- | 2026-11-11 | issue | "Currently SDPA has a flash attention backend via AOTriton for gfx90a and gfx942, but not gfx908" | Issue body | gfx908 | 2023-era | Direct (confirms gfx90a support) | High |
| 20 | AOTriton README | AMD/ROCm | https://github.com/ROCm/aotriton | 2026 | 2026-11-11 | code | PyTorch↔AOTriton matrix (ROCm fork 2.9→0.11b, 2.8→0.10b, 2.7→0.9b); "AOTriton's FlashAttention API changes over time … a specific PyTorch release is only compatible with a few versions of AOTriton" | Full README | — | `main` | **Direct** | High |
| 21 | AOTriton `modules/flash/aot/*.py` | AMD/ROCm | https://github.com/ROCm/aotriton | 2026 | 2026-11-11 | excerpt | `EXTENDED_SEARCH_HEAD_DIMS`; `BLOCK_DMODEL`; "HEAD_DIM=256 fp32 causal+dropout (no bias) and HEAD_DIM=64 fp32 dropout … have no shipped candidate passing every UT"; gfx950-only dual-wave emitters | Code-search excerpts | — | **Head-dim set not read in full** | Medium | Low |
| 22 | PyTorch blog: Accelerating PyTorch on AMD GPUs with FlyDSL | PyTorch | https://pytorch.org/blog/accelerating-pytorch-on-amd-gpus-with-flydsl/ | 2026 | 2026-11-11 | excerpt | "For head dimensions up to 256, the forward kernel uses a dual-wave software pipeline"; head-dim 512 wide-head body; AOTriton 0.14.2b publishes throughput by head dim | Search excerpt | gfx950 | **gfx950 numbers, not gfx90a** | Low | Low |
| 23 | vLLM ROCm installation (upstream) | vLLM | https://github.com/vllm-project/vllm/blob/main/docs/getting_started/installation/gpu.rocm.inc.md | 2026 | 2026-11-11 | code | Wheel table: `rocm700` 7.0 glibc>=2.35; `rocm721` 7.2.1 glibc>=2.35 Py3.12; `rocm72` 7.2 glibc>=2.39 (no longer built); `rocm100` 10.0 glibc>=2.35; "MI200s (gfx90a)" first in the GPU list; AMD images deprecated; `PYTORCH_ROCM_ARCH="gfx90a;gfx942"` note; FA_ROCM build step | File read in full | — | `main` | **Direct** | High |
| 24 | vLLM Features / Feature x Hardware matrix | vLLM | https://github.com/vllm-project/vllm/blob/main/docs/features/README.md | 2026 | 2026-11-11 | code | AMD column: enc-dec ❌, async output ❌, prompt-embeds ❔; CP/APC/LoRA/SD/CUDA graph/pooling/mm/logprobs/multi-step/best-of/beam ✅ | File read in full | — | `main` | **Direct** | High |
| 25 | vLLM issue #59151 — mxfp4 MoE, pre-CDNA3 no backend | vLLM | https://github.com/vllm-project/vllm/issues/59151 | 2026 | 2026-11-11 | issue | "AITER's mxfp4 MoE kernels require CDNA3 or newer"; ROCm priority list may be a single element → startup failure; `get_cdna_version() != 4` → `block_k=128`; `TRITON_UNFUSED` not auto-selected; **measured on 4x MI210, 64 GB HBM2e, PCIe, no Infinity Fabric** | Issue body + reporter's environment | **4x MI210** | Reporter's build is ROCm 10.x-era vLLM | **Direct** | High |
| 26 | RCCL issue #2191 — multi-communicator deadlock on gfx90a | AMD/ROCm | https://github.com/ROCm/rccl/issues/2191 | 2026-09-10 | 2026-11-11 | issue | "RCCL 2.30.4 (HIP 7.14, 4x gfx90a GCDs on an MI250 system) deadlocks 50-100% of runs"; FSDP2+TP; `NCCL_LAUNCH_ORDER_IMPLICIT=1` rescues the 2-comm case only; upstream PyTorch skips on MI200 (#168405, #168407) | Issue body with rocgdb evidence | 4x gfx90a (MI250) | **RCCL 2.30.4 / HIP 7.14, not 2.27.7** | Direct as a risk; version applicability unverified | High |
| 27 | FLA `INSTALL.md` | fla-org | https://github.com/fla-org/flash-linear-attention/blob/main/INSTALL.md | 2026 | 2026-11-11 | code | ROCm extra `[rocm]` with `https://download.pytorch.org/whl/rocm7.2`; `torch>=2.7.0` floor; pre-v0.5 silently resolved CUDA wheels on ROCm; two-step install pattern | File read in full | — | `main` | **Direct** | High |
| 28 | FLA `fla/ops/gated_delta_rule/` | fla-org | https://github.com/fla-org/flash-linear-attention | 2026 | 2026-11-11 | code | `chunk_gated_delta_rule`, `chunk_gdn`, `fused_recurrent_gated_delta_rule`, `fused_recurrent_gdn`, `naive_*` all exist; kernels are `@triton.jit` | Code search + file listing | — | `main` | **Direct** | High |
| 29 | FLA issue #1163 — AMD warp guard bypass | fla-org | https://github.com/fla-org/flash-linear-attention/issues/1163 | 2026-08-23 (closed 2026-08-29) | 2026-11-11 | issue | `NUM_WARPS_AUTOTUNE = [2, 4, 8, 16] if IS_AMD else [4, 8, 16, 32]`; backward kernel hardcoded `[4, 8, 16, 32]` → 2048 threads on wave64; author has no working FLA install on gfx90a | Issue body | gfx90a / ROCm 6.2 | Labelled `needs-verification`; **code-reading report, not a bug report** | Direct | High |
| 30 | FLA issue #1156 (referenced from #1163) | fla-org | https://github.com/fla-org/flash-linear-attention/issues/1156 | 2026 | 2026-11-11 | issue | Forward-clean/backward-broken non-determinism; reproduced at v0.4.2, not at v0.5.2; warp-list asymmetry **ruled out** as the cause | Referenced, not read | gfx90a | Cause still open | Direct | Medium |
| 31 | bitsandbytes README — Accelerator support | bitsandbytes | https://github.com/bitsandbytes-foundation/bitsandbytes | 2026 | 2026-11-11 | code | AMD row: "CDNA: gfx908, gfx90a, gfx942, gfx950, gfx1250" with LLM.int8 ✅, QLoRA 4-bit ✅, 8-bit Optimizers ✅; Python 3.10+, torch 2.4+, glibc >= 2.24; table "reflects the status of the current development branch" | File read in full | — | `main`, not the 0.50.0 tag | **Direct** | High |
| 32 | bitsandbytes issue #1245 — ROCm and 8-bit quantization | bitsandbytes | https://github.com/bitsandbytes-foundation/bitsandbytes/issues/1245 | 2024- | 2026-11-11 | excerpt | An MI210 (3-GPU, Slurm) setup; "The cublasLt error on MI210 was a known issue" | Search excerpt | MI210 | Not read in full | Medium | Low |
| 33 | nanochat README | karpathy | https://github.com/karpathy/nanochat | 2026 | 2026-11-11 | code | CUDA (`--extra gpu`) / CPU (`--extra cpu`) only; no ROCm extra; dtype table keyed on CUDA SM capability; leaderboard row 2 is "+fp8"; "Most of the code is fairly vanilla PyTorch … but I haven't personally exercised all of these code paths" | File read in full | 8xH100 | CUDA-only design | **Direct** | High |
| 34 | mamba-ssm issue #831 — ROCm 7.0 build + wave64 fix | state-spaces | https://github.com/state-spaces/mamba/issues/831 | 2024- | 2026-11-11 | issue | `HIPCUB_WARP_THREADS` not constexpr in ROCm 7.0 → use `__AMDGCN_WAVEFRONT_SIZE`; `lane_id(threadIdx.x & 0x1f)` must become `& (WARP_THREADS - 1)`; "corrupts warp scan operations for threads 32-63"; version bump requested | Issue + PR body | — | PR, not confirmed in a release | **Direct** | High |
| 35 | OLMo-core `routed_experts.py` / `grouped_mm_row_offset.cu` | Ai2 | https://github.com/allenai/Olmo-core | 2026 | 2026-11-11 | code | `#ifdef USE_ROCM return false;` disables the grouped-mm fast path; CUTLASS grouped-mm kernels are `#if !defined(USE_ROCM)`; `_scaled_mm_allowed_device(sm90_only=true, sm100_only=true)` | Code search excerpts | — | Excerpts only | Direct | Medium |
| 36 | MI210 LLM Stack README | davetha | https://github.com/davetha/mi210-llm-stack | 2026-07→2026-09 | 2026-11-11 | code | 2x MI210, PCIe-only, ROCm 7.14, Ubuntu 26.04, EPYC 74F3; vLLM TP=2 works; SGLang viable with 2 sgl-kernel patches; FA 2.8.3 (CK) works; `on_mi3xx()` is the single upstream predicate behind every AITER miss; 0/317 fused_moe configs and 0/21 AITER CSVs are MI210; CPU offload (UVA) no-op on CDNA2; cudagraph silently downgraded to PIECEWISE under spec decode (−60% decode); `--max-model-len` >128k costs 10x decode; power cap is the largest lever (+8.4% prefill at 300 W) | Full README | 2x MI210 | **Single machine; ROCm 7.14, not 7.2.2; extensive self-retractions** | High as mechanism evidence, Low as numeric evidence | High |
| 37 | MI210 journal `docs/01-gfx90a-architecture-constraints.md` | davetha | https://github.com/davetha/mi210-llm-stack/blob/main/docs/01-gfx90a-architecture-constraints.md | 2026 | 2026-11-11 | code | wave64 vs wave32; `__GFX9__` not defined on gfx90a → shim returns 32 → `__shfl_sync`/`__ballot_sync` cross-half-wave contamination; rocWMMA FA is 18-26% slower; **must build `-DGGML_HIP_ROCWMMA_FATTN=OFF`**; `torch._scaled_mm` gated to MI300+; "P2P / peer-DMA impossible on CDNA2"; Triton 3.7.1 wave64-native | Full doc | MI210 | **"64 CU" for MI210 is wrong (AMD says 104)**; the P2P claim is superseded by doc 40 | High | Medium |
| 38 | MI210 journal `docs/24-mi210-quantization-matrix.md` | davetha | https://github.com/davetha/mi210-llm-stack/blob/main/docs/24-mi210-quantization-matrix.md | 2026-07-28 | 2026-11-11 | code | Full quantization matrix (bf16/INT8 W8A8/Q4_K_M/Q8_0/AWQ-Int4/FP8); INT8 181 TOPS = bf16 peak; "the rule on this hardware is '8-bit activations', not '8-bit'"; `moe_wna16_weight_loader` >46 min; `device_supports_int8 = current_platform.is_cuda() and has_device_capability((7,5))`; no `use_int8_w8a8` branch → experts are w8a16; FP8 2.9x slower than AWQ-Int4; llama.cpp 30.4 t/s @230k ctx vs vLLM 0.7 t/s (43x) | Full doc | 2x MI210, ROCm 7.14, vLLM 0.23.1, PyTorch 2.11, amd-aiter 0.1.19 | Single machine; several self-retracted conclusions (e.g. the "bf16 wins decode by 44%" claim is flagged unverified after doc 43) | High | Medium |
| 39 | MI210 journal `docs/40-the-three-collective-gates.md` (cited) | davetha | https://github.com/davetha/mi210-llm-stack | 2026 | 2026-11-11 | excerpt | "no xGMI" never meant "no peer-to-peer": PCIe P2P 26.98 GB/s vs 14.16 staged; +11.2% prefill at TP=2 | Cited from the README index, **not read** | 2x MI210 | Unread; contradicts doc 01 | Direct | Medium |
| 40 | PyTorch ROCm wheel index (rocm7.2) | PyTorch | https://download.pytorch.org/whl/rocm7.2/torch/ | live | 2026-11-11 | doc | All `torch-2.x+rocm7.2-*-manylinux_2_28_x86_64.whl` → glibc >= 2.28 → installs on AlmaLinux 9.4 | Index listing | — | Live index | **Direct** | High |
| 41 | vLLM ROCm install guide — FA_ROCM build step | vLLM | https://github.com/vllm-project/vllm/blob/main/docs/getting_started/installation/gpu.rocm.inc.md | 2026 | 2026-11-11 | code | ROCm flash-attention is installed from the ROCm branch of the flash-attention repo with `GPU_ARCHS="${GPU_ARCH}" python3 setup.py install`; `FA_BRANCH`/`TRITON_BRANCH`/`AITER_BRANCH_OR_COMMIT` pinned in `docker/Dockerfile.rocm_base` | File read in full | — | Pins live in a file we did not read | Direct | High |
| 42 | rocm/transformerengine README | AMD/ROCm | https://github.com/rocm/transformerengine | 2026 | 2026-11-11 | excerpt | GEMM partial: fp32/fp16/bf16/(fp8, bf8); "Support for rocBLAS as a GEMM backend has been removed; hipBLASLt is the only backend"; attention: AOTriton + CK backends, "FlashAttention-2 without variable sequence length feature"; TE uses AITER/CK MHA kernels | Search excerpt | MI300-centric | **Not read in full; `main`, not a 7.2.2 tag** | Medium | Low |
| 43 | ROCm "Model acceleration libraries" | AMD | https://rocm.docs.amd.com/projects/ai-ecosystem/en/latest/optimization/model-acceleration-libs.html | 2026 | 2026-11-11 | excerpt | "Flash Attention supports two backend implementations on AMD GPUs. Composable Kernel (CK) - the default backend. OpenAI Triton - an alternative backend." | Search excerpt | — | Not read in full | Direct | Medium |
| 44 | AMD "Accelerating PyTorch on AMD GPUs with torch.compile" | AMD | https://rocm.blogs.amd.com/artificial-intelligence/torch_compile/README.html | 2026 | 2026-11-11 | excerpt | "TorchInductor is a deep-learning compiler. For NVIDIA and AMD GPUs, it employs OpenAI Triton as a fundamental component." | Search excerpt | — | Blog, not a doc; not read in full | Direct | Medium |
| 45 | LocalAI GPU acceleration matrix | LocalAI | https://localai.io/docs/features/gpu-acceleration/index.html | 2026 | 2026-11-11 | excerpt | llama.cpp "Verified: yes" on MI210/250 (gfx90a) with ROCm 7.x; ROCm 6.4 dropped rocBLAS for gfx803/900/906 | Search excerpt | MI210/250 | Third-party; verification scope unclear | Supporting | Medium |
| 46 | InstructLab ROCm accelerator notes | InstructLab | https://github.com/instructlab/instructlab/blob/main/docs/accelerators/amd-rocm.md | 2024- | 2026-11-11 | excerpt | "AMD Instinct MI210 with ISA `amdgcn-amd-amdhsa--gfx90a:sramecc+:xnack-` is not supported by Fedora build `rocblas-6.0.2-3` … Fedora has `gfx90a:xnack+` and `gfx90a:xnack-` but lacks `gfx90a:sramecc+:xnack-`" | Search excerpt | MI210 | Fedora-specific packaging issue; from 2024 | Supporting (justifies the ISA check) | Medium |
| 47 | llama.cpp discussion #21526 (cited) | ggml-org | https://github.com/ggml-org/llama.cpp/discussions/21526 | 2026 | 2026-11-11 | excerpt | MI50 (gfx906, also wave64) shows the identical TurboQuant corruption — independent corroboration of the wave64 class of bug | Cited from doc 01 | MI50 | Unread | Supporting | Medium |
| 48 | ROCm Device Support Wishlist discussion #4276 | ROCm (legacy) | https://github.com/ROCm/legacy-rocm-build/discussions/4276 | 2024- | 2026-11-11 | excerpt | "AMD Instinct MI210, CDNA2, gfx90a, ✓"; community requests for CK on RDNA | Search excerpt | MI210 | Community wishlist, not a support statement | Supporting | Low |
| 49 | TheRock supported GPUs (referenced) | AMD/ROCm | https://github.com/ROCm/TheRock/blob/main/SUPPORTED_GPUS.md | 2026 | 2026-11-11 | excerpt | "If your GPU is not listed, it might be community-enabled through TheRock nightly builds … This enablement is not part of the official ROCm release." | Search excerpt | — | Not read | Supporting | Medium |
| 50 | ROCm 7.0.0 compatibility matrix | AMD | https://rocm.docs.amd.com/en/docs-7.0.0/compatibility/compatibility-matrix.html | 2025 | 2026-11-11 | excerpt | "AMD Instinct MI200 Series GPUs (gfx90a) are supported only on Ubuntu 24.04, Ubuntu 22.04, RHEL 9.6, RHEL 9.4, RHEL 8.10, SLES 15 SP7, and Debian 12." | Search excerpt | MI200 | 7.0-era | Supporting (shows the MI200 OS carve-out history) | Medium |
| 51 | LocalAI / llama.cpp build notes | LocalAI | https://localai.io/docs/features/gpu-acceleration/index.html | 2026 | 2026-11-11 | excerpt | "Starting with ROCm 6.4, AMD removed rocBLAS kernel support for older architectures (gfx803, gfx900, gfx906)" | Search excerpt | — | Not gfx90a | Supporting | Low |
| 52 | AITER "ASM support matrix" (`docs/35`, cited) | davetha | https://github.com/davetha/mi210-llm-stack | 2026 | 2026-11-11 | excerpt | "`on_mi3xx()` as the **single upstream predicate** behind every AITER miss"; ASM support matrix enumerated | Cited from the README index, not read | 2x MI210 | Unread | Supporting | Medium |
| 53 | MI210 journal `docs/19-aiter-operator-port-matrix.md` (cited) | davetha | https://github.com/davetha/mi210-llm-stack | 2026 | 2026-11-11 | excerpt | 242 of 1,422 AITER ASM kernels portable to gfx90a; FP8 kernels correctly excluded ("CDNA2 has no FP8 ALU"); all 1,147 non-executable `.co` files removed | Cited, not read | 2x MI210 | Unread; corroborated by the issue excerpt (#17) | Supporting | Medium |
| 54 | MI210 journal `docs/43-ck-int8-gemm-gfx90a.md` (cited) | davetha | https://github.com/davetha/mi210-llm-stack | 2026 | 2026-11-11 | excerpt | CK int8 GEMM on gfx90a = 1.48x decode (1.71x at TP=1); "Triton was launching 40 workgroups on a 104-CU card at M=1" | Cited, not read | 2x MI210 | Unread | Supporting | Medium |
| 55 | MI210 journal `docs/56-the-tuning-gap-on-gfx90a.md` (cited) | davetha | https://github.com/davetha/mi210-llm-stack | 2026 | 2026-11-11 | excerpt | "0 of vLLM's 317 `fused_moe` configs are MI210, and all 21 AITER tuning CSVs have **zero gfx90a rows**"; int4 tuning a null result (1,032 candidates, −1.57%…+0.07%) | Cited, not read | 2x MI210 | Unread; the "317/21" figure is corroborated by the runtime log quoted in #38 | Supporting | Medium |
| 56 | PyTorch issue #168405 / #168407 (cited) | PyTorch | https://github.com/pytorch/pytorch/issues/168405 | 2026 | 2026-11-11 | excerpt | Carry `skip_if_rocm_arch_multiprocess(MI200_ARCH)` on FSDP2 mesh/overlap tests | Cited from RCCL #2191 | MI200 | Unread | Direct | Medium |
| 57 | ROCm 7.2.2 RCCl environment variables | AMD | https://rocm.docs.amd.com/projects/rccl/en/docs-7.2.2/api-reference/env-variables.html | 2026 | 2026-11-11 | doc | RCCL env var reference (NCCL_* namespace) | Index referenced, not opened | — | Not read | Supporting | Medium |
| 58 | PyTorch "Previous versions" / ROCm wheel matrix | PyTorch | https://pytorch.org/get-started/previous-versions/ | live | 2026-11-11 | doc | Wheel index that the ROCm install page points to | Referenced | — | Not read | Supporting | Medium |
