# 01 — Open model landscape (2025–2026)

Evidence levels: **EXPERIMENTAL** (our own measurement), **EXTERNAL** (published
by the model's authors, primary source read), **ANALYTICAL** (derived by us),
**PROMISING** (early but coherent), **SPECULATIVE** (no strong evidence).
Consult date for every entry: 2026-11-11.

## 1. Why this note exists

The decision in `ADR-002` (dense vs hybrid) is only defensible if we know what
the strongest open labs actually shipped in the last 12 months, including the
cases where they *abandoned* an idea. Model cards and technical reports are
primary sources; blog posts are secondary and are labelled as such.

## 2. Frontier-relevant families

| Family | Sizes (open weights) | Licence | Distinguishing choice | Evidence |
|---|---|---|---|---|
| Qwen3.5 | 0.8B, 2B, 4B, 9B, 27B dense; 35B-A3B, 122B-A10B, 397B-A17B MoE | Apache-2.0 | 3:1 Gated DeltaNet : gated attention, 262K ctx, 248K vocab, MTP | EXTERNAL |
| Qwen3 (prev.) | 0.6B–32B + MoE | Apache-2.0 | dense baseline of record for 2025 | EXTERNAL |
| DeepSeek-V3 / V3.2-Exp | 671B/37B (685B in V3.2 docs) | DeepSeek model licence (⚠️ not OSI; verify before redistribution) | MLA + DeepSeekMoE + MTP D=1; V3.2 adds sparse attention (DSA) | EXTERNAL |
| Kimi Linear | 48B/3B | modified MIT (⚠️ verify) | 3:1 Kimi Delta Attention : MLA, NoPE on MLA layers | EXTERNAL |
| Kimi K2 | 1T MoE | modified MIT (⚠️ verify) | MuonClip, agentic focus | EXTERNAL |
| MiniMax-01 → M2 | 456B/45.9B → M2 MoE | MiniMax licence (⚠️) | **reverted from 7:1 linear to full attention** | EXTERNAL |
| GLM-4.x / GLM-4.5 | 9B, 32B, 355B-A32B | MIT / GLM licence (⚠️ varies by release) | partial-RoPE, MTP, strong tool use | EXTERNAL |
| Llama 3.x / 4 | 1B–405B; Llama 4 Scout/Maverick iMoE | Llama Community Licence (not OSI) | iMoE early fusion, very long ctx | EXTERNAL |
| Gemma 3 | 270M, 1B, 4B, 12B, 27B | Gemma Terms of Use (not OSI) | 5:1 local:global attention, 128K ctx | EXTERNAL |
| Mistral / Ministral | 3B, 8B, 8B-24B | Apache-2.0 (Ministral) / MRL for others | sliding-window attention | EXTERNAL |
| gpt-oss | 20B, 120B | Apache-2.0 | native MXFP4, harmony format | EXTERNAL |
| Phi-4 / Phi-4-mini | 3.8B, 14B | MIT | synthetic-heavy data recipe | EXTERNAL |
| Nemotron Nano 2 | 9B (12B base) | NVIDIA Open Model Licence | 6 attention + 28 Mamba-2 + 28 FFN hybrid | EXTERNAL |
| Granite 4 | tiny/small/micro | Apache-2.0 | hybrid Mamba-2 + transformer | EXTERNAL |
| OLMo 3 | 7B, 32B | Apache-2.0 | fully open (data+code+checkpoints+logs) | EXTERNAL |
| SmolLM3 | 3B | Apache-2.0 | GQA + NoPE 3:1, 11.2T tokens, hybrid thinking | EXTERNAL |
| Falcon-H1 / -3 | 0.5B–34B | Falcon licence / Apache-2.0 | hybrid Mamba-2 heads | EXTERNAL |
| InternLM 3 / 3.5 | 1.8B–8B | Apache-2.0 (⚠️ check 3.5) | — | EXTERNAL |
| RWKV-7 | 0.1B–2.9B | Apache-2.0 | linear RNN, constant memory | EXTERNAL |
| Jamba | 52B-A12B | Apache-2.0 | Transformer+Mamba hybrid, MoE | EXTERNAL |
| Liquid LFM2 | 0.35B–1.2B | LFM Open Licence | convolution+attention hybrid | EXTERNAL |
| BitNet b1.58 | 2B4T | MIT (code); weights ⚠️ | native ternary weights, ReLU², no biases | EXTERNAL |
| Pythia | 70M–12B | Apache-2.0 | fully public training order (research baseline) | EXTERNAL |
| Cerebras-GPT | 111M–13B | Apache-2.0 | compute-optimal SLM series | EXTERNAL |
| MiniCPM | 0.5B–4B | Apache-2.0 | WSD schedule, high data:param ratio | EXTERNAL |
| TinyLlama / MobileLLM | 1.1B / 125M–1.5B | Apache-2.0 | deep-and-thin, overtrained SLMs | EXTERNAL |
| StableLM 2 | 1.6B, 12B | Stability licence | — | EXTERNAL |

Count: 25 families with primary model cards or reports.

## 3. Benchmark anchors at the <1B and ~1B scale

These are the numbers a Neuron Nano must eventually be compared against. All
are author-reported (EXTERNAL), none independently reproduced by us.

| Model | Params | MMLU-Pro | GPQA-D | IFEval | Source |
|---|---:|---:|---:|---:|---|
| Qwen3.5-0.8B | 0.8B | 29.7 (non-think) | — | — | model card |
| Qwen3-1.7B | 1.7B | 40.2 | 31.8 | 74.0 | Qwen3 card / SmolLM3 card |
| Qwen3-4B-2507 | 4B | 69.6 | — | — | model card |
| SmolLM3-3B | 3B | 58.4 (think) | 41.7 (think) | 76.7 (no-think) | SmolLM3 card |
| BitNet-2B4T | 2B | — (avg 54.19 over 9 tasks) | — | — | arXiv 2504.12285 |
| Nemotron-Nano-9B-v2 | 9B | — | — | — | arXiv 2508.14444 |

**Reading.** The 0.8B–2B band in 2026 sits around MMLU-Pro 30–40. A 300M model
cannot reach that; its realistic target is coherent, instruction-following
Spanish/English text plus narrow tool use, which is what Nano is for.

## 4. What the landscape teaches

1. **Everyone at the frontier uses GQA or MLA, never plain MHA**, at every size.
   No counter-example in 2026.
2. **Hybrid linear attention is mainstream but not settled.** Qwen3.5 (3:1 GDN),
   Kimi Linear (3:1 KDA), Nemotron (Mamba-2), Granite 4, Falcon-H1 all ship
   hybrids. MiniMax went the other way at scale. So the direction is real and the
   exact recipe is not.
3. **MTP is now standard** in the strongest Chinese open models (DeepSeek V3,
   Qwen3.5, GLM-4.5) because it is cheap at training time and buys free
   speculative decoding at inference. It is the single best speed/quality trade
   available to us.
4. **Vocabulary inflation is a big-model phenomenon** (128K–256K). At 300M it is
   a tax: see `06-data-and-tokenization.md` §4.
5. **Fully-open recipes exist** (OLMo 3, SmolLM3, MiniCPM) and are the correct
   references for a small team, because they publish data mixtures and ablations,
   not just weights.

## 5. Applicability to ACARUS

| Observation | Applies to us? | Why |
|---|---|---|
| Hybrid GDN/KDA kernels | Partially | Flash-linear-attention Triton kernels exist for ROCm but are not validated on gfx90a in our stack; must be measured (Phase B) |
| MTP | Yes | Pure PyTorch, no exotic kernel; extra head is ~2–4% params |
| MLA | No | Best when KV cache dominates; at 300M/8K ctx it does not, and MLA kernels on gfx90a are less mature than GQA |
| MoE | No for now | Memory-bound decode + no P2P + small batch = routing overhead dominates |
| BitNet ternary | Later | Requires training from scratch with a custom kernel path; no MI210-optimised ternary GEMM available ⚠️ |

## 6. Sources read for this note

Qwen3.5 model cards (0.8B/2B) and `QwenLM/Qwen3.5`; Qwen3 card; DeepSeek-V3
report arXiv 2412.19437; DeepSeek-V3.2-Exp report + vLLM/SGLang day-0 posts;
Kimi Linear arXiv 2510.26692; MiniMax-01 arXiv 2501.08313 + MiniMax M2 blog
(29–30 Oct 2025); Nemotron Nano 2 arXiv 2508.14444; BitNet b1.58 2B4T
arXiv 2504.12285; OLMo 3 arXiv 2512.13961; SmolLM3 blog + card (8 Jul 2025);
Gemma 3, Llama 4, Mistral/Ministral, gpt-oss, Phi-4, Granite 4, Falcon-H1,
RWKV-7, Jamba, LFM2, Pythia, Cerebras-GPT, MiniCPM, TinyLlama/MobileLLM cards.

Full metadata in `research/sources/sources.yaml`.
