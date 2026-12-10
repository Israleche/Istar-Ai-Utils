"""Hardware profiles used by the cost and feasibility models.

Every number in this file is a *specification* (peak theoretical) or a
*measured* value, and the two are never mixed.  Measured values carry the
hardware and the method that produced them.

Primary target: AMD Instinct MI210 (``gfx90a``, CDNA2).  Note the structural
limitations of CDNA2 that shape every decision in this project:

* no native FP8 (``float8_e4m3fn``) support,
* no native MXFP4 / NVFP4 support,
* wave64 execution model (not wave32),
* two GPUs per node are on different PCIe roots and have **no P2P** path.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# Bytes per element
BF16_BYTES = 2
FP16_BYTES = 2
FP32_BYTES = 4
INT8_BYTES = 1
INT4_BYTES = 0.5


@dataclass(frozen=True)
class GPUProfile:
    """Peak specifications of a single accelerator."""

    name: str
    arch: str
    vram_gib: float
    memory_bandwidth_gb_s: float
    bf16_tflops: float
    fp32_tflops: float
    int8_tops: float
    supports_fp8: bool = False
    supports_mxfp4: bool = False
    wave_size: int = 64
    p2p_within_node: bool = False
    notes: str = ""
    sources: tuple[str, ...] = field(default_factory=tuple)

    @property
    def vram_bytes(self) -> float:
        return self.vram_gib * (1024**3)

    @property
    def vram_gb(self) -> float:
        """VRAM in decimal GB (marketing-style, used by vendor tooling)."""
        return self.vram_gib * (1024**3) / 1e9

    def bytes_per_param(self, precision: str) -> float:
        return bytes_for_precision(precision)


def bytes_for_precision(precision: str) -> float:
    """Bytes per parameter for a named precision.

    ``int4`` accounts for the group-wise scale/zero-point overhead of a
    practical 4-bit quantisation (roughly 0.5 bits per weight for the
    metadata of a group of 64, i.e. ~1.5 % overhead).
    """
    key = precision.lower().replace("-", "_")
    if key in {"bf16", "bfloat16"}:
        return BF16_BYTES
    if key in {"fp16", "float16"}:
        return FP16_BYTES
    if key in {"fp32", "float32"}:
        return FP32_BYTES
    if key in {"int8", "i8"}:
        return INT8_BYTES
    if key in {"int4", "i4", "q4"}:
        return INT4_BYTES * 1.015625
    raise ValueError(f"unknown precision {precision!r}")


# --------------------------------------------------------------------------- #
# Profiles
# --------------------------------------------------------------------------- #

MI210 = GPUProfile(
    name="AMD Instinct MI210",
    arch="gfx90a (CDNA2)",
    vram_gib=64.0,
    memory_bandwidth_gb_s=1300.0,
    bf16_tflops=181.0,
    fp32_tflops=47.9,
    int8_tops=362.0,
    supports_fp8=False,
    supports_mxfp4=False,
    wave_size=64,
    p2p_within_node=False,
    notes=(
        "64 GiB HBM2e, wave64, no FP8/MXFP4.  Peak BF16 matrix throughput assumes "
        "FP32 accumulate; consumer-style FP16-accumulate gains are not available "
        "on CDNA2."
    ),
    sources=(
        "https://rocm.docs.amd.com/en/latest/reference/gpu-specs.html",
        "https://www.amd.com/en/products/accelerators/instinct/mi200/mi210.html",
    ),
)

MI250X = GPUProfile(
    name="AMD Instinct MI250X",
    arch="gfx90a (CDNA2)",
    vram_gib=128.0,
    memory_bandwidth_gb_s=3276.0,
    bf16_tflops=383.0,
    fp32_tflops=95.7,
    int8_tops=764.0,
    supports_fp8=False,
    supports_mxfp4=False,
    wave_size=64,
    p2p_within_node=True,
    notes="Reference point only; ACARUS has MI210, not MI250X.",
    sources=("https://rocm.docs.amd.com/en/latest/reference/gpu-specs.html",),
)

H100_SXM = GPUProfile(
    name="NVIDIA H100 SXM 80GB",
    arch="Hopper sm_90",
    vram_gib=80.0,
    memory_bandwidth_gb_s=3350.0,
    bf16_tflops=989.0,
    fp32_tflops=67.0,
    int8_tops=1979.0,
    supports_fp8=True,
    supports_mxfp4=False,
    wave_size=32,
    p2p_within_node=True,
    notes="Reference point for portability of the efficiency numbers.",
    sources=("https://www.nvidia.com/en-us/data-center/h100/",),
)

RTX_5090 = GPUProfile(
    name="NVIDIA GeForce RTX 5090",
    arch="Blackwell sm_120",
    vram_gib=32.0,
    memory_bandwidth_gb_s=1792.0,
    bf16_tflops=209.5,
    fp32_tflops=104.8,
    int8_tops=419.0,
    supports_fp8=True,
    supports_mxfp4=True,
    wave_size=32,
    p2p_within_node=False,
    notes="Reference point for consumer hardware.",
    sources=("https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5090/",),
)

EPYC_9354_SOCKET = GPUProfile(
    name="AMD EPYC 9354 (one socket, DDR5-4800 8 channels)",
    arch="Zen 4",
    vram_gib=0.0,
    memory_bandwidth_gb_s=307.2,
    bf16_tflops=0.0,
    fp32_tflops=3.7,
    int8_tops=7.4,
    supports_fp8=False,
    supports_mxfp4=False,
    wave_size=64,
    p2p_within_node=False,
    notes=(
        "8-channel DDR5-4800 gives ~307 GB/s theoretical per socket.  Realistic "
        "sustained bandwidth is typically 70-80 % of peak for a single socket "
        "streaming read."
    ),
    sources=("https://www.amd.com/en/products/processors/server/epyc/9354.html",),
)

PROFILES: dict[str, GPUProfile] = {
    "mi210": MI210,
    "mi250x": MI250X,
    "h100": H100_SXM,
    "rtx5090": RTX_5090,
    "epyc9354": EPYC_9354_SOCKET,
}


def get_profile(name: str) -> GPUProfile:
    """Return a hardware profile by (case-insensitive) key."""
    key = name.lower().replace(" ", "").replace("-", "").replace("_", "")
    for candidate, profile in PROFILES.items():
        if key == candidate:
            return profile
    raise KeyError(f"unknown hardware profile {name!r}; known: {sorted(PROFILES)}")
