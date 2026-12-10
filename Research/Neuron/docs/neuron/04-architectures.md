# 04 — Architectures

Depth: `research/notes/02-architectures.md`. Decisions: ADR-002, ADR-003.

## 1. Candidate architecture (Nano, phase 1)

```
embed (tied, 32K × 1024)
└─ 24 × [ RMSNorm → QKV (16 Q / 4 KV heads, head_dim 64, RoPE, QK-norm)
          → SDPA → o_proj → residual
          → RMSNorm → SwiGLU (inter 2816) → residual ]
└─ RMSNorm final → LM head (tied)
```
≈305M parameters, of which embeddings are 33.5M (11%). Exact count (measured by
`python -m istar_neuron.resources.estimator count --config configs/models/neuron-nano.yaml`, 2026-11-11):
**304,140,288** — attention 62.9M, MLP 207.6M, embeddings 33.6M, norms 0.053M.

| Component | Choice | Evidence level |
|---|---|---|
| Attention | GQA 16/4, SDPA | EXTERNAL (SmolLM3 ablation) |
| FFN | SwiGLU inter=2.75×hidden | EXTERNAL (universal) |
| Norm | RMSNorm pre-norm + QK-norm | EXTERNAL (Qwen3, OLMo) |
| Positional | RoPE θ=10000, 8K context | EXTERNAL |
| Embeddings | tied | ANALYTICAL (param budget) |
| Bias | none | EXTERNAL (modern consensus) |
| Activation gating | not enabled by default | ANALYTICAL |

## 2. KV cache arithmetic (Nano, 8K ctx, bf16)

`2 · layers · kv_heads · head_dim · 2 bytes = 2 × 24 × 4 × 64 × 2 = 24.6 KiB/token`
→ 201 MB at 8192 tokens. MLP activations at micro-batch 8192 tokens ≈ 1–2 GB.
Peak VRAM at train time ≈ 6–8 GB (ANALYTICAL).

## 3. Hybrid alternative (EXPERIMENTAL, off by default)

`configs/models/neuron-nano-hybrid.yaml`, 3 GDN : 1 gated attention, MTP=1.
Implemented in `architectures/torch_model.py` (`LinearAttentionBlock`) with a
reference-quality chunked scan in plain PyTorch; **not throughput-optimised on
gfx90a**. It exists so the Phase-D equal-token comparison is a flag, not a rewrite.
Verified parameter count (2026-11-11): **323,168,416** (18 GDN layers = 47.6M,
6 gated full-attention layers = 22.0M, MTP head = 12.3M).

Evidence it is not blindly adopted: Kimi Linear shows gate granularity decides
exact-recall ability (KDA ≈100% vs GDN ≈60% on palindrome@2048); MiniMax reverted
their linear hybrid after multi-hop reasoning deficits at scale. Qwen3.5's
success may be specific to their recipe. Only Phase D can settle it for us.

## 4. MLA — why rejected for Nano

MLA removes KV cache pressure by caching a low-rank latent. At 8K context the
Nano cache is 201 MB vs 600 MB weights: the saving is invisible. MLA also
requires kernels tuned for Hopper; our SDPA path on gfx90a is already the risk
we tracked (ADR-003). Revisit at Spark/Neuron if context ≥32K becomes required.

## 5. MoE — why rejected for Nano/Spark

Routing cost per token, gather/scatter, no expert parallelism (no P2P), and a
fixed launch overhead per expert. MoE improves quality per *training FLOP* at
≥3B total parameters with ≥8 experts; it does not improve single-stream latency
at 300M. Not implemented anywhere in this repo; the decision is recorded rather
than silently absent.

## 6. Multi-token prediction (MTP)

D=1 MTP adds ~11.3M parameters (+3.7%) and yields 85–90% second-token acceptance
in DeepSeek-V3's measurement, i.e. ~1.8× single-stream decode. Planned as a
**post-hoc** trained head (Phase G), never as part of the base config.
`MultiTokenPredictionHead` is implemented and counted by the parameter oracle.

## 7. What would falsify the choice

- Phase B shows GDN kernels ≥0.9× SDPA throughput and Phase D shows ≥0.02 nats
  improvement at equal tokens → adopt the hybrid.
- Otherwise dense GQA remains the default, which is the current ADR-002 status.
