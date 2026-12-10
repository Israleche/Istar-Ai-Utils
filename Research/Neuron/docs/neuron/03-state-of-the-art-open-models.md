# 03 — State of the art: open models (2025–2026)

Deep version with per-family tables lives in `research/notes/01-open-model-landscape.md`
(25 families, evidence-labelled). This document is the compressed decision-relevant view.

## What the frontier teaches

| Finding | Instance | Consequence |
|---|---|---|
| GQA or MLA everywhere, at every size | Llama-4, Qwen3/3.5, Gemma-3, SmolLM3 | GQA is not optional |
| Hybrid linear attention is mainstream, not settled | Qwen3.5 (3:1 GDN), Kimi Linear (3:1 KDA), Nemotron-H, Granite-4, Falcon-H1 | hybrid is an *experiment*, not a default |
| Hybrid was abandoned at the largest scale | MiniMax M2 reverted from 7:1 lightning to full attention (29–30 Oct 2025 blog) | do not adopt hybrid on faith |
| Multi-Token Prediction is standard in strong open models | DeepSeek V3 (D=1), Qwen3.5, GLM-4.5 | MTP is the cheapest inference lever |
| Oversized vocabularies are big-model practice only | 128K–256K at ≥7B; NeurIPS 2024 vocabulary scaling law | keep 32K for Nano |
| Fully open recipes exist and are the right references | OLMo 3 (data+code+checkpoints), SmolLM3 (nanotron+datatrove+TRL) | study their stacks, not only their weights |
| Overtrained small models beat chincilla-matched ones | MiniCPM; SmolLM3 3B/11.2T;OLMo 3 7B/5.9T | Nano is undertrained at 30B tokens — that is the point of llama.cpp/GGUF evaluation |

## Benchmark anchors at our scale (author-reported)

| Model | Params | MMLU-Pro | GPQA-Diamond | IFEval |
|---|---:|---:|---:|---:|
| Qwen3.5-0.8B | 0.8B | 29.7 (non-think) | — | — |
| Qwen3-1.7B | 1.7B | 40.2 | 31.8 | 74.0 |
| Qwen3-4B (2507) | 4B | 69.6 | 55.3 | — |
| SmolLM3-3B | 3B | 58.4 (think) | 41.7 (think) | 76.7 (no-think) |
| BitNet-2B4T | 2B | — (avg 54.19 / 9 tasks) | — | — |

Honest read: a 300M model will be far below these. Nano's objective is a coherent,
instruction-following, tool-using model with excellent latency — it is not a
reasoning model. This must remain true in every document that mentions it.

## Licence census (primary source read)

| Family | Licence | Open source? |
|---|---|---|
| Qwen3.5 | Apache-2.0 | yes |
| OLMo 3 | Apache-2.0 | yes (data+code+weights) |
| SmolLM3 | Apache-2.0 | yes |
| Gemma 3 | Gemma Terms of Use | no (restricted) |
| Llama 3/4 | Llama Community Licence | no (restricted) |
| Nemotron Nano 2 | NVIDIA Open Model Licence | no (restricted) |
| DeepSeek-V3/3.2 | DeepSeek model licence | no (verification pending) |

For a publishable release, the safe teachers are **Apache-2.0 models only**
(Qwen3.5 instruct, OLMo 3 instruct, SmolLM3) — see 12-licensing-reproducibility-risks.md.

## What we did not verify and will not claim

- Independent replication of any cited benchmark (none found in the registry).
- Exact GLM/Kimi/MiniMax licence texts as of their latest release (marked ⚠️ in sources.yaml).
- Any 2026 model released after 2026-11-11.
