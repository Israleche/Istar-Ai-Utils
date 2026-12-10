# 02 — Architectures: attention, token mixing, FFN, MoE

Every claim below is tagged with its evidence level. Nothing in this note was
measured on ACARUS; the experiments that would settle the open questions are in
`research/experiments/`.

## 1. Full attention variants

| Variant | KV per token | Quality | ROCm/gfx90a status |
|---|---|---|---|
| MHA | 2·L·d (all heads) | reference | SDPA works |
| GQA (G=4..8) | 2·L·d·G/H | matches MHA in ablations (SmolLM3, 3B/100B tokens) | SDPA works |
| MQA | 2·L·d/H | slight degradation at small scale | SDPA works |
| MLA | ~(d_c + d_rope) per layer | best cache/quality ratio ≥7B | kernels exist but tuned for Hopper; gfx90a unverified ⚠️ |

**Decision input:** at 300M with GQA 16/4 and head_dim 64, the KV cache is
`2 × 24 layers × 4 heads × 64 dims × 2 bytes = 24.6 KiB/token`, i.e. 100 MB at
4096 tokens. MLA would reduce that to a few MB — irrelevant when the weights
themselves are 600 MB. **MLA buys nothing for Nano.** (ANALYTICAL)

At 3B (`neuron.yaml`: 28 layers, 16 heads / 4 kv, head_dim 128) the cache is
`2 × 28 × 4 × 128 × 2 = 57 KiB/token` = 4.7 GB at 80K tokens. There MLA starts to
matter; that is why ADR-002 leaves MLA as a Spark/Neuron *revisit* item.

## 2. Linear attention and state-space hybrids

**Gated DeltaNet (GDN)** — used by Qwen3.5 and as the base of Kimi's KDA.
Recurrence per head: `S_t = α_t S_{t−1} + β_t (v_t − S_{t−1}ᵀk_t) k_tᵀ`, with a
scalar (per-head) decay `α_t` and write strength `β_t`. Chunkwise parallel
training makes it a matmul-heavy kernel; at inference the state is
`num_v_heads × d_k × d_v` per layer and constant in sequence length.

**Kimi Delta Attention (KDA)** replaces `α_t` (scalar per head) with
`Diag(α_t)` (one decay per channel). Reported (EXTERNAL, arXiv 2510.26692):
- beats full MLA at identical recipe on short and long context and on RL scaling;
- **−75% KV cache**, up to **6× decode throughput at 1M ctx**;
- on a synthetic palindrome task at length 2048: KDA ≈100%, GDN ≈60%, Mamba-2
  fails the sequence-modelling tasks in their setting.

That last row is the most important number in this note: **not all linear
attention is equal**, and a weakly-gated linear layer loses exact-recall ability.

**MiniMax's reversal** (EXTERNAL, blog 29–30 Oct 2025, secondary but
first-party): 7:1 lightning-attention hybrid looked fine on saturated benchmarks
at small scale but showed **clear deficits in complex multi-hop reasoning at
larger scale**; training is memory-bound without extreme IO optimisation; states
are precision-sensitive; prefix caching is hard; **speculative decoding on linear
attention is unsolved**. They shipped M2 with full attention.

**Mamba-2 / Nemotron-H** (EXTERNAL, arXiv 2508.14444): 28 Mamba-2 layers + 6
attention layers + 28 FFN; 3–6× throughput vs Qwen3-8B at long output lengths,
with 128K context on a 22 GiB GPU. Trained with an FP8 recipe — **not available
on MI210**, so the training efficiency claim does not transfer.

## 3. Sparse attention

**DeepSeek Sparse Attention** (EXTERNAL, V3.2-Exp report 29 Sep 2025):
lightning indexer scores query vs every preceding key, attention computed only
over the top-k = 2048 tokens. Core attention cost goes from O(L²) to O(Lk); the
indexer stays O(L²) but is very cheap (few heads, FP8). Trained in two stages:
2.1B tokens with dense attention and a frozen indexer (KL alignment to the main
attention distribution), then ~100B tokens adapting all parameters. Benchmarks
~parity; 2–3× faster above 7k tokens.

**Applicability:** the idea is architecture-agnostic and would work on a dense
300M model, but it requires long-context traffic we do not have. `PROMISING` for
Neuron 3B+ if we ever serve >32K contexts; `REJECTED` for Nano.

## 4. Feed-forward and normalisation

| Choice | Evidence | Position |
|---|---|---|
| SwiGLU | universally adopted 2024–2026 | default |
| GeGLU | equivalent quality, slightly worse in most ablations | not used |
| ReLU² | BitNet's choice, enables activation sparsity | only if we go ternary |
| RMSNorm (pre-norm) | standard, cheaper than LayerNorm | default |
| QK-Norm | stabilises low-precision and high-LR training; used by Qwen3/OLMo | enabled |
| Gated attention output (`attn_output_gate`) | Qwen3-Next/3.5 style; extra `q_dim→hidden` path | supported but off by default (costs 2·H·q_dim params) |
| Bias terms | removed everywhere modern | off |
| Tied embeddings | saves V·H params; hurts at very large V | on for Nano |

Parameter arithmetic that matters at 300M (ANALYTICAL, checked by
`counting.py`): with H=1024, inter=2816, V=32768 tied, 24 layers, 16 Q heads /
4 KV heads, head_dim 64:

- attention per layer: `H·(2·q_dim + 2·kv_dim)` + `q_dim·H` = 1024·(2048+512) +
  65536 = 2.68M
- FFN per layer (SwiGLU, 3 matrices): `3·H·inter` = 8.65M
- norms per layer: `2·H` + `2·head_dim` (QK) ≈ 2.3K
- ×24 layers ≈ 272M, + embeddings 33.5M (shared with LM head) ⇒ **≈305M**

## 5. Dense vs MoE at our scale

| Argument | For MoE | Against (our case) |
|---|---|---|
| Quality per FLOP | strong at ≥3B total | at Nano's active size the gain is small |
| Decode speed | only if active params ≪ total | routing + gather + scatter dominate tiny batches |
| Memory | weights of all experts resident | 64 GiB is fine, but bandwidth per token rises |
| Training | needs load balancing, aux losses or bias correction | extra failure modes on a 4-GPU budget |
| ROCm | grouped GEMM kernels less mature on gfx90a | ⚠️ unverified |

**Conclusion (ANALYTICAL):** MoE is a *capacity* tool, not a *latency* tool. Nano
must be dense. Spark (1.1B) stays dense. MoE is deferred to Neuron/Atlas and only
after Phase E measurements show the routing overhead is amortised at our batch
sizes.

## 6. Multi-token prediction (MTP)

DeepSeek-V3 uses D=1 sequential MTP modules sharing embedding and head, and
reports **85–90% second-token acceptance** and **1.8× tokens/s** with their own
speculative decoding (EXTERNAL). Qwen3.5 trains MTP at every size including 0.8B.

Cost (ANALYTICAL): one extra transformer block at Nano's dimensions is ~11.3M
params, i.e. **+3.7%**. Benefit: a draft path that needs no separate model and no
extra memory, and it can be trained *after* the base model converges (cheaper
than training it jointly).

`PROMISING` → planned as Phase G experiment; not enabled in the base configs
except `neuron-nano-hybrid.yaml`, which carries `mtp_num_hidden_layers: 1`.

## 7. Positional encoding

- RoPE with `theta=10000` for ≤8K; `theta=500000` for long context.
- **NoPE on a fraction of layers** (SmolLM3 3:1, Kimi Linear on MLA layers) is
  the current cheap trick for length generalisation. SmolLM3 ablations report
  better long-context with no short-context regression (EXTERNAL).
- YaRN scaling for extrapolation beyond the trained length; costs no parameters
  but must be validated on our own evals.

`PROMISING` for Spark+; Nano keeps plain RoPE because 8K is its design point.

## 8. Open questions this note does not answer

1. Does a 3:1 GDN hybrid beat a dense 300M at equal tokens on our data? (Phase D)
2. Is the GDN Triton kernel on gfx90a within 20% of the dense attention path?
   (Phase B)
3. Does NoPE 3:1 help or hurt at 300M/8K? (Phase D ablation)
4. At 3B, is MLA worth the kernel risk on ROCm? (Phase E)
