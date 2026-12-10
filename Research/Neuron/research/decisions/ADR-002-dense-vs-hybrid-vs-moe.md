# ADR-002 — Dense vs hybrid vs MoE

- **Status:** ACCEPTED (dense default) / EXPERIMENTAL (hybrid branch)
- **Date:** 2026-11-11
- **Evidence:** EXTERNAL + ANALYTICAL
- **Related:** ADR-003, ADR-008, ADR-012

## Context

Every frontier family in 2025–2026 ships either GQA attention, MLA, a
linear-attention hybrid, or an SSM hybrid. The open question is not "is dense
transformer obsolete" but "at 300M–3B on gfx90a, does anything beat a plain GQA
transformer on our constraints".

## Alternatives

| ID | Strategy | Representative |
|---|---|---|
| E1 | Dense Transformer, modern (GQA, SwiGLU, RMSNorm, RoPE) | Llama-3 / Qwen3 |
| E2 | Dense + extra optimisations (QK-norm, NoPE 3:1, MTP) | SmolLM3, Qwen3.5 |
| E3 | Hybrid linear/full attention (3:1) | Qwen3.5, Kimi Linear |
| E4 | Primarily state-space | Mamba-2 / Nemotron-H |
| E5 | Light MoE | Moonlight / Qwen3-30B-A3B |
| E6 | Low-precision native (BitNet) | BitNet b1.58 |

## Evidence for and against each

**E3 is the mainstream bet.** Qwen3.5 ships 3:1 Gated DeltaNet : gated attention
from 0.8B upward (`qwen35-card-08b`). Kimi Linear reports −75% KV cache and up to
6× decode at 1M ctx, plus the sharpest single datum: on a palindrome task at
length 2048, KDA ≈100%, GDN ≈60%, Mamba-2 fails (`kimi-linear`). So the *gate
granularity* decides whether a linear layer can recall exact tokens.

**E3 has first-party counter-evidence at scale.** MiniMax shipped 7:1
lightning-attention for MiniMax-01 (`minimax01`) and then **reverted to full
attention** in M2, citing deficits in complex multi-hop reasoning at larger
scale, memory-bound training without extreme IO optimisation, precision-sensitive
states, hard prefix caching, and **unsolved speculative decoding on linear
attention** (`minimax-m2-blog`).

**E4 is not for us.** Nemotron's 3–6× throughput claim comes with an FP8 recipe
(`nemotron-nano2`); MI210 has no FP8. The quality story at 300M with Mamba-2 is
also the weakest of the options.

**E5 is a capacity tool.** MoE raises total parameters without raising active
parameters, which helps *quality per FLOP*, not *latency*. At batch 1 on a
memory-bound GPU with no P2P, routing and gather/scatter overhead are paid per
token. At 300M with 4–8 experts, the active matrix work shrinks below the point
where the launch overhead is amortised.

**E6 requires from-scratch ternary training** and an optimised ternary GEMM; no
gfx90a kernel exists (`bitnet158`). Its 0.4 GB memory footprint is attractive for
Nano's CPU target, but not before the architecture and data are settled.

## Quantitative analysis (ANALYTICAL)

At Nano's dimensions (H=1024, 24 layers, 16 Q / 4 KV heads, head_dim 64,
inter 2816, V=32768 tied):

| Strategy | Params | KV/token | Decode floor (BF16, 1.3 TB/s) | Extra risk |
|---|---:|---:|---:|---|
| E1/E2 dense | 305M | 24.6 KiB | 2167 tok/s | none |
| E3 hybrid 3:1 (18 GDN + 6 attn) | ~296M | 6.1 KiB + 18 states | ~2100 tok/s | kernel maturity on gfx90a |
| E5 MoE 8×, top-2 | ~600M total / 200M active | same as dense | ~1600 tok/s (routing) | balancing, no P2P |
| E6 ternary 300M | 305M | same | ~4000 tok/s if kernels exist | kernel does not exist |

KV cache at 8K context: dense 201 MB, hybrid 50 MB. **Neither is the bottleneck**
when weights are 600 MB. The hybrid's advantage is real only when context grows
(≥32K) and when kernels are efficient.

## Decision

1. **Default architecture for all sizes: E2 — dense GQA transformer with modern
   blocks (QK-norm, SwiGLU, RMSNorm, RoPE, tied embeddings at Nano).**
2. **Hybrid E3 is an EXPERIMENTAL branch**, entered only through Phase D with an
   explicit equal-token comparison; `neuron-nano-hybrid.yaml` and
   `GatedDeltaNet`/`LinearAttentionBlock` exist to run that experiment.
3. **MoE rejected for Nano and Spark; deferred to Neuron/Atlas** subject to
   Phase E measurements at realistic batch sizes.
4. **BitNet rejected for now**, revisit if a CPU/edge product line appears.

## Justification

Dense GQA is the only option where *evidence, kernel maturity on gfx90a, and
budget* all point the same way. The hybrid's reported advantages (long context,
KV cache) are precisely the axes where a 300M/8K model has no problem, while its
risks (kernel correctness on CDNA2, speculative decoding, precision-sensitive
states) hit exactly where we are weakest.

## Risks

- Being wrong about hybrids: Qwen3.5 may be right and MiniMax's reversal may be
  specific to their 456B regime. Mitigation: the hybrid branch is implemented and
  costed, so the experiment is cheap.
- Dense at 3B may lose to a hybrid at equal quality on long context; revisit at
  `neuron.yaml` scale.

## Consequences

- `torch_model.py` keeps both `TransformerBlock` and `LinearAttentionBlock`
  behind `layer_types`, so the comparison needs no new code.
- `counting.py` is the oracle for both, which is what makes the ablation fair.

## Reconsideration triggers

1. Phase D shows the hybrid ≥0.02 lower validation loss at equal tokens **and**
   the GDN kernel within 20% of the dense path on gfx90a.
2. A downstream task (long-context retrieval) becomes a product requirement.
3. MiniMax or another lab publishes a reversal of the reversal with numbers.
