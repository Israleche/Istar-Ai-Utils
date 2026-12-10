# Inventario de Modelos — IstarClaw

> **Verificado en vivo el 2026-08-12.** Prueba de todos los modelos 
> disponibles por API key con una llamada mínima de generación.
>
> **Categorizado + benchmarks web el 2026-08-13** (ver sección final).

- **OpenRouter**: solo modelos `:free` (16 enumerados).

- **Groq / Cerebras / Gemini / NVIDIA NIM**: todos los modelos que la key permite.

- Timeout por modelo: 40s en la pasada inicial. Los modelos que dieron 
  `TIMEOUT` a 40s se re-probaron con **120s**: GLM-5.2, diffusiongemma y 
  mistral-nemotron responden <3s; otros 5 no responden ni a 120s (endpoint 
  no sirve chat o caído). `llama-3.3-70b` da 503 ResourceExhausted (límite 
  de capacidad del tier gratis de NIM).

## Leyenda de categorías

| Categoría | Significado | ¿Entra a pools de chat/code? |
|---|---|---|
| `chat` | Conversación general | ✅ |
| `code` | Coding / agente de software | ✅ |
| `reason` | Razonamiento profundo | ✅ |
| `light` | Ligero / rápido (tareas simples) | ✅ (tier light/search) |
| `search` | Búsqueda web / recuperación | ✅ (tier search) |
| `vision` | Multimodal / visión | ✅ (tier vision) |
| `agent` | Agente con tools (sistema compuesto) | ⚠️ solo search-agent |
| `guard` | Clasificador de seguridad (no conversacional) | ❌ excluido |
| `translate` | Traducción especializada | ❌ excluido |
| `calib` | Calibración de agentes (nicho) | ❌ excluido |
| `robot` | Embodied reasoning (nicho robotics) | ❌ excluido |
| `ar` | Árabe-first (nicho idiomático) | ❌ excluido |

## Resumen

| Proveedor | Key usada | Total | OK | Fallo |
|---|---|---|---|---|
| OpenRouter (solo :free) | `OPENROUTER_API_KEY (Tier1)` | 16 | 15 | 1 |
| Groq | `GROQ_API_KEY` | 15 | 11 | 4 |
| Cerebras | `CEREBRAS_API_KEY` | 3 | 2 | 1 |
| Gemini (Google AI Studio) | `GEMINI_API_KEY` | 36 | 13 | 23 |
| NVIDIA NIM (build.nvidia.com) | `NVIDIA_NIM_KEY_PRIMARY` | 102 | 31 | 71 |

## Gemini — key 2 (`GEMINI_API_KEY_2`) — verificado 2026-09-23

Key Google AI Studio nueva (`AQ.Ab8RN6...2g`), válida (auth OK, ListModels OK:
6 modelos de imagen visibles: `gemini-2.5-flash-image`, `gemini-3.1-flash-image`,
`gemini-3.1-flash-lite-image`, `gemini-3-pro-image`, `-preview`).

**Generación de imagen NO disponible en free tier**: los 4 modelos de imagen
devuelven 429 `RESOURCE_EXHAUSTED` con `limit: 0` (free tier de Gemini API ya
no incluye modelos de imagen desde 2026; requiere billing habilitado en el
proyecto). Texto/chat no probado con esta key (la key 1 ya cubre Gemini).

## OpenRouter (solo :free)

Key: `OPENROUTER_API_KEY (Tier1)` · 16 modelos · 15 OK.

| Modelo | Estado | Latencia | Categoría | Nota |
|---|---|---|---|---|
| `cohere/north-mini-code:free` | OK | 1078ms | code | AA Coding Index 33.4 (supera Nemotron 3 Super 120B) |
| `google/gemma-4-26b-a4b-it:free` | OK | 3260ms | chat, vision | MoE multimodal 26B-A4B |
| `google/gemma-4-31b-it:free` | OK | 2533ms | chat, vision | MoE multimodal 31B |
| `liquid/lfm-2.5-2.6b:free` | OK | 1419ms | light, agent | 2.6B dense reasoning, ToolSandbox 77.8 |
| `nvidia/nemotron-3-nano-30b-a3b:free` | OK | 593ms | light, chat | 30B-A3B MoE |
| `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | OK | 916ms | vision, reason | omni reasoning multimodal |
| `nvidia/nemotron-3-super-120b-a12b:free` | OK | 22121ms | chat, reason, code | 120B-A12B |
| `nvidia/nemotron-3-ultra-550b-a55b:free` | OK | 1130ms | reason, chat, code | 550B-A55B, ctx 1M |
| `nvidia/nemotron-3.5-content-safety:free` | OK | 401ms | guard | clasificador — NO conversacional, excluido |
| `nvidia/nemotron-3.5-lightning:free` | OK | 513ms | code, agent | 30B-A3B, SWE-bench V 51.6, GDPval-AA 824 |
| `nvidia/nemotron-nano-12b-v2-vl:free` | OK | 783ms | vision, light | 12B vision-language |
| `nvidia/nemotron-nano-9b-v2:free` | OK | 633ms | light, search | 9B rápido |
| `openai/gpt-oss-20b:free` | OK | 1648ms | chat, code, reason | 21B, SWE-bench V 52.4 |
| `poolside/laguna-s-2.1:free` | OK | 1816ms | code | coding agent 262k |
| `poolside/laguna-xs-2.1:free` | OK | 1803ms | code | coding agent xs 262k |
| `inclusionai/ling-3.0-tiny:free` | FAIL | 581ms | — | 429 rate-limit (transitorio) |

## Groq

Key: `GROQ_API_KEY` · 15 modelos · 11 OK.

| Modelo | Estado | Latencia | Categoría | Nota |
|---|---|---|---|---|
| `allam-2-7b` | OK | 489ms | ar | árabe-inglés (SDAIA), MMLU-Ar 69.2, ctx 4K — nicho árabe |
| `groq/compound` | OK | 458ms | agent | sistema con tools server-side (search/code exec/Wolfram) — NO LLM normal |
| `groq/compound-mini` | OK | 725ms | agent | 1 tool call, ~3x menor latencia que compound |
| `llama-3.1-8b-instant` | OK | 454ms | light, chat | rápido |
| `llama-3.3-70b-versatile` | OK | 433ms | chat, reason | default Groq |
| `meta-llama/llama-prompt-guard-2-22m` | OK | 464ms | guard | clasificador prompt-injection |
| `meta-llama/llama-prompt-guard-2-86m` | OK | 353ms | guard | clasificador prompt-injection |
| `openai/gpt-oss-120b` | OK | 290ms | chat, reason, code | 120B open-weight, razonamiento fuerte |
| `openai/gpt-oss-20b` | OK | 432ms | chat, code, light | 938 t/s en Groq (el más rápido del catálogo) |
| `openai/gpt-oss-safeguard-20b` | OK | 414ms | guard | clasificador de seguridad |
| `qwen/qwen3.6-27b` | OK | 532ms | chat, code, vision | multimodal, ~500 tps |
| `canopylabs/orpheus-arabic-saudi` | FAIL | 284ms | — | 400 requiere aceptar términos |
| `canopylabs/orpheus-v1-english` | FAIL | 315ms | — | 400 requiere aceptar términos |
| `whisper-large-v3` | FAIL | 369ms | — | 400 no es modelo de chat |
| `whisper-large-v3-turbo` | FAIL | 347ms | — | 400 no es modelo de chat |

## Cerebras

Key: `CEREBRAS_API_KEY` · 3 modelos · 2 OK.

| Modelo | Estado | Latencia | Categoría | Nota |
|---|---|---|---|---|
| `gemma-4-31b` | OK | 521ms | chat, vision | MoE multimodal 31B |
| `zai-glm-4.7` | OK | 335ms | code, reason | ⚠️ DEPRECADO Aug-2026 (sustituido por GLM-5); 939 t/s en Cerebras |
| `gpt-oss-120b` | FAIL | 338ms | — | 429 rate-limit (transitorio) |

## Gemini (Google AI Studio)

Key: `GEMINI_API_KEY` · 36 modelos · 13 OK.

| Modelo | Estado | Latencia | Categoría | Nota |
|---|---|---|---|---|
| `gemini-2.5-flash` | OK | 1041ms | chat, light, vision | default Gemini |
| `gemini-3-flash-preview` | OK | 1704ms | chat, reason | |
| `gemini-3.1-flash-lite` | OK | 7596ms | light, chat | |
| `gemini-3.1-flash-lite-preview` | OK | 6873ms | light, chat | |
| `gemini-3.5-flash` | OK | 1872ms | chat, code, reason | |
| `gemini-3.5-flash-lite` | OK | 1001ms | light, chat | |
| `gemini-3.6-flash` | OK | 1861ms | chat, code, reason | último flash (jun-2026) |
| `gemini-flash-latest` | OK | 2020ms | chat | alias |
| `gemini-flash-lite-latest` | OK | 874ms | light, chat | alias |
| `gemini-robotics-er-1.6-preview` | OK | 1776ms | robot | embodied reasoning — nicho robotics |
| `gemini-robotics-er-2-preview` | OK | 7659ms | robot | embodied reasoning — nicho robotics |
| `gemma-4-26b-a4b-it` | OK | 2652ms | chat, vision | MoE multimodal |
| `gemma-4-31b-it` | OK | 1993ms | chat, vision | MoE multimodal |
| `antigravity-preview-05-2026` | FAIL | 435ms | — | 400 solo Interactions API |
| `deep-research-max-preview-04-2026` | FAIL | 508ms | — | 400 solo Interactions API |
| `deep-research-preview-04-2026` | FAIL | 593ms | — | 400 solo Interactions API |
| `deep-research-pro-preview-12-2025` | FAIL | 619ms | — | 400 solo Interactions API |
| `gemini-2.5-computer-use-preview-10-2025` | FAIL | 418ms | — | 429 rate-limit (transitorio) |
| `gemini-2.5-flash-image` | FAIL | 541ms | — | 429 rate-limit (transitorio) |
| `gemini-2.5-flash-lite` | FAIL | 344ms | — | 404 no disponible / sin acceso |
| `gemini-2.5-flash-preview-tts` | FAIL | 447ms | — | 400 inválido |
| `gemini-2.5-pro` | FAIL | 468ms | — | 404 no disponible / sin acceso |
| `gemini-2.5-pro-preview-tts` | FAIL | 436ms | — | 429 rate-limit (transitorio) |
| `gemini-3-pro-image` | FAIL | 455ms | — | 429 rate-limit (transitorio) |
| `gemini-3-pro-image-preview` | FAIL | 331ms | — | 429 rate-limit (transitorio) |
| `gemini-3.1-flash-image` | FAIL | 437ms | — | 429 rate-limit (transitorio) |
| `gemini-3.1-flash-image-preview` | FAIL | 276ms | — | 429 rate-limit (transitorio) |
| `gemini-3.1-flash-lite-image` | FAIL | 440ms | — | 429 rate-limit (transitorio) |
| `gemini-3.1-flash-tts-preview` | FAIL | 450ms | — | 400 inválido |
| `gemini-3.1-pro-preview` | FAIL | 402ms | — | 429 rate-limit (transitorio) |
| `gemini-3.1-pro-preview-customtools` | FAIL | 455ms | — | 429 rate-limit (transitorio) |
| `gemini-omni-flash-preview` | FAIL | 413ms | — | 429 rate-limit (transitorio) |
| `gemini-pro-latest` | FAIL | 445ms | — | 429 rate-limit (transitorio) |
| `lyria-3-clip-preview` | FAIL | 378ms | — | 429 rate-limit (transitorio) |
| `lyria-3-pro-preview` | FAIL | 233ms | — | 429 rate-limit (transitorio) |
| `nano-banana-pro-preview` | FAIL | 397ms | — | 429 rate-limit (transitorio) |

## NVIDIA NIM (build.nvidia.com)

Key: `NVIDIA_NIM_KEY_PRIMARY` (= `NVIDIA_API_KEY` del usuario, `nvapi-pz...`) · 102 modelos · 31 OK **al 2026-08-12**.

> **⚠️ Re-probe 2026-08-21 (misma key):** el catálogo NIM cambió. Hallazgos:
> - **DeepSeek NO es llamable con esta key** — `deepseek-ai/deepseek-v4-flash` / `deepseek-v4-pro` devuelven **410 Gone** (están en la doc oficial de NIM pero filtrados por región/suscripción). El ID `deepseek-v4-flash-0731` que figuraba OK abajo ya no responde.
> - `openai/gpt-oss-120b` y `meta/llama-3.3-70b-instruct` ahora dan **timeout >120s** (no fiables para esta key), aunque figuraban OK el 08-12.
> - **`opencode.json` ahora expone NIM vía 2 paths:** provider `nim` (NIM directo, **17 modelos verificados 200**) y provider `nvidia` (OmniRoute gateway local, 6 modelos `nvidia/*`). Ver `CHANGELOG.md` v2.5.5.

| Modelo | Estado | Latencia | Categoría | Nota |
|---|---|---|---|---|
| `deepseek-ai/deepseek-v4-flash-0731` | OK | 659ms | code, reason, agent | 🔥 AA Int 51.8, SWE-bench V 79.0, LiveCodeBench 91.6, 284B/13B |
| `google/diffusiongemma-26b-a4b-it` | OK | 1426ms | light, speed | difusión: 4x más rápido, calidad < Gemma 4 |
| `meta/llama-3.1-70b-instruct` | OK | 1950ms | chat, reason | |
| `meta/llama-3.1-8b-instruct` | OK | 571ms | light, chat | |
| `meta/llama-3.2-11b-vision-instruct` | OK | 649ms | vision, chat | |
| `meta/llama-3.2-3b-instruct` | OK | 2241ms | light | |
| `meta/muse-glimmer-30b` | OK | 612ms | agent, chat | 🆕 Meta (10-ago-2026), Apache 2.0, MCP Atlas 75.5 |
| `minimaxai/minimax-m3` | OK | 736ms | code, agent, vision | 🆕 1M ctx (MSA), SWE-bench Pro 59.0, Terminal-Bench 66.0 |
| `mistralai/mistral-nemotron` | OK | 673ms | code, chat, agent | turbo enterprise: coding + tool calling |
| `nvidia/ising-calibration-1.5-31b` | OK | 838ms | calib | calibración de agentes — nicho |
| `nvidia/llama-3.1-nemoguard-8b-content-safety` | OK | 5098ms | guard | clasificador de seguridad |
| `nvidia/llama-3.1-nemotron-nano-vl-8b-v1` | OK | 953ms | vision, light | |
| `nvidia/llama-3.1-nemotron-safety-guard-8b-v3` | OK | 645ms | guard | clasificador de seguridad |
| `nvidia/llama-3.3-nemotron-super-49b-v1` | OK | 7065ms | chat, reason, code | |
| `nvidia/llama-3.3-nemotron-super-49b-v1.5` | OK | 799ms | chat, reason, code | v1.5 9x más rápido que v1 |
| `nvidia/nemotron-3-nano-30b-a3b` | OK | 4368ms | light, chat | |
| `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning` | OK | 722ms | vision, reason | |
| `nvidia/nemotron-3-super-120b-a12b` | OK | 17683ms | chat, reason, code | |
| `nvidia/nemotron-3-ultra-550b-a55b` | OK | 28711ms | reason, chat | ⚠️ free NIM >28s — inusable como fallback |
| `nvidia/nemotron-3.5-content-safety` | OK | 613ms | guard | clasificador — NO conversacional |
| `nvidia/nemotron-3.5-lightning-30b-a3b` | OK | 810ms | code, agent | 🆕 (11-ago-2026), SWE-bench V 51.6, GDPval-AA 824 |
| `nvidia/nemotron-mini-4b-instruct` | OK | 545ms | light | |
| `nvidia/nemotron-nano-12b-v2-vl` | OK | 705ms | vision, light | |
| `nvidia/nvidia-nemotron-nano-9b-v2` | OK | 571ms | light, search | |
| `nvidia/riva-translate-4b-instruct-v1.1` | OK | 503ms | translate | traducción — nicho |
| `nvidia/riva-translate-4b-instruct-v2` | OK | 525ms | translate | traducción — nicho |
| `openai/gpt-oss-120b` | OK | 11083ms | chat, reason, code | |
| `openai/gpt-oss-20b` | OK | 758ms | chat, code, light | |
| `stepfun-ai/step-3.7-flash` | OK | 1103ms | code, reason, agent | 198B MoE, SWE-bench Pro 56.3, Terminal-Bench 2.1 59.5 |
| `thinkingmachines/inkling` | OK | 4857ms | code, reason, agent, vision | 🆕 975B/41B act, SWE-bench V 77.6, Terminal-Bench 63.8 |
| `z-ai/glm-5.2` | OK | 2905ms | code, reason, chat | supremo (default NIM), ctx 1M, IndexShare DSA |
| `01-ai/yi-large` | FAIL | 340ms | — | 404 no disponible / sin acceso |
| `adept/fuyu-8b` | FAIL | 311ms | — | 404 no disponible / sin acceso |
| `ai21labs/jamba-1.5-large-instruct` | FAIL | 321ms | — | 404 no disponible / sin acceso |
| `aisingapore/sea-lion-7b-instruct` | FAIL | 360ms | — | 404 no disponible / sin acceso |
| `baai/bge-m3` | FAIL | 358ms | — | 404 no disponible / sin acceso |
| `bigcode/starcoder2-15b` | FAIL | 297ms | — | 404 no disponible / sin acceso |
| `databricks/dbrx-instruct` | FAIL | 343ms | — | 404 no disponible / sin acceso |
| `deepseek-ai/deepseek-coder-6.7b-instruct` | FAIL | 397ms | — | 404 no disponible / sin acceso |
| `google/codegemma-1.1-7b` | FAIL | 370ms | — | 404 no disponible / sin acceso |
| `google/codegemma-7b` | FAIL | 331ms | — | 404 no disponible / sin acceso |
| `google/deplot` | FAIL | 350ms | — | 404 no disponible / sin acceso |
| `google/gemma-2b` | FAIL | 302ms | — | 404 no disponible / sin acceso |
| `google/gemma-3-12b-it` | FAIL | 328ms | — | 404 no disponible / sin acceso |
| `google/gemma-3-4b-it` | FAIL | 369ms | — | 404 no disponible / sin acceso |
| `google/gemma-4-31b-it` | FAIL | 4750ms | — | 500 error interno del proveedor |
| `google/recurrentgemma-2b` | FAIL | 417ms | — | 404 no disponible / sin acceso |
| `ibm/granite-3.0-3b-a800m-instruct` | FAIL | 347ms | — | 404 no disponible / sin acceso |
| `ibm/granite-3.0-8b-instruct` | FAIL | 317ms | — | 404 no disponible / sin acceso |
| `ibm/granite-34b-code-instruct` | FAIL | 351ms | — | 404 no disponible / sin acceso |
| `ibm/granite-8b-code-instruct` | FAIL | 354ms | — | 404 no disponible / sin acceso |
| `meta/codellama-70b` | FAIL | 380ms | — | 404 no disponible / sin acceso |
| `meta/llama-3.2-1b-instruct` | FAIL | 122506ms | — | TIMEOUT (no respondió en 120s — endpoint no sirve chat o caído) |
| `meta/llama-3.2-90b-vision-instruct` | FAIL | 122338ms | — | TIMEOUT (no respondió en 120s — endpoint no sirve chat o caído) |
| `meta/llama-3.3-70b-instruct` | FAIL | 96530ms | — | 503 agotado (transitorio) |
| `meta/llama-guard-4-12b` | FAIL | 122315ms | — | TIMEOUT (no respondió en 120s — endpoint no sirve chat o caído) |
| `meta/llama2-70b` | FAIL | 371ms | — | 404 no disponible / sin acceso |
| `microsoft/kosmos-2` | FAIL | 363ms | — | 404 no disponible / sin acceso |
| `microsoft/phi-3-vision-128k-instruct` | FAIL | 399ms | — | 404 no disponible / sin acceso |
| `microsoft/phi-3.5-moe-instruct` | FAIL | 315ms | — | 404 no disponible / sin acceso |
| `mistralai/codestral-22b-instruct-v0.1` | FAIL | 334ms | — | 404 no disponible / sin acceso |
| `mistralai/mistral-7b-instruct-v0.3` | FAIL | 365ms | — | 404 no disponible / sin acceso |
| `mistralai/mistral-large` | FAIL | 384ms | — | 404 no disponible / sin acceso |
| `mistralai/mistral-large-2-instruct` | FAIL | 353ms | — | 404 no disponible / sin acceso |
| `mistralai/mixtral-8x22b-v0.1` | FAIL | 364ms | — | 404 no disponible / sin acceso |
| `moonshotai/kimi-k2.6` | FAIL | 359ms | — | 404 no disponible / sin acceso |
| `nv-mistralai/mistral-nemo-12b-instruct` | FAIL | 374ms | — | 404 no disponible / sin acceso |
| `nvidia/ai-synthetic-video-detector` | FAIL | 473ms | — | 500 error interno del proveedor |
| `nvidia/cosmos-reason2-8b` | FAIL | 430ms | — | 404 no disponible / sin acceso |
| `nvidia/embed-qa-4` | FAIL | 1638ms | — | 404 no disponible / sin acceso |
| `nvidia/llama-3.1-nemoguard-8b-topic-control` | FAIL | 122296ms | — | TIMEOUT (no respondió en 120s — endpoint no sirve chat o caído) |
| `nvidia/llama-3.1-nemotron-51b-instruct` | FAIL | 491ms | — | 404 no disponible / sin acceso |
| `nvidia/llama-3.1-nemotron-70b-instruct` | FAIL | 466ms | — | 404 no disponible / sin acceso |
| `nvidia/llama-3.1-nemotron-nano-8b-v1` | FAIL | 122297ms | — | TIMEOUT (no respondió en 120s — endpoint no sirve chat o caído) |
| `nvidia/llama-3.1-nemotron-ultra-253b-v1` | FAIL | 350ms | — | 404 no disponible / sin acceso |
| `nvidia/llama-3.2-nemoretriever-1b-vlm-embed-v1` | FAIL | 334ms | — | 404 no disponible / sin acceso |
| `nvidia/llama-3.2-nv-embedqa-1b-v1` | FAIL | 389ms | — | 404 no disponible / sin acceso |
| `nvidia/llama-nemotron-embed-1b-v2` | FAIL | 334ms | — | 404 no disponible / sin acceso |
| `nvidia/llama-nemotron-embed-vl-1b-v2` | FAIL | 396ms | — | 404 no disponible / sin acceso |
| `nvidia/llama3-chatqa-1.5-70b` | FAIL | 353ms | — | 404 no disponible / sin acceso |
| `nvidia/mistral-nemo-minitron-8b-8k-instruct` | FAIL | 382ms | — | 404 no disponible / sin acceso |
| `nvidia/nemoretriever-parse` | FAIL | 458ms | — | 400 no es modelo de chat |
| `nvidia/nemotron-3-embed-1b` | FAIL | 329ms | — | 404 no disponible / sin acceso |
| `nvidia/nemotron-4-340b-instruct` | FAIL | 378ms | — | 404 no disponible / sin acceso |
| `nvidia/nemotron-4-340b-reward` | FAIL | 397ms | — | 404 no disponible / sin acceso |
| `nvidia/nemotron-nano-3-30b-a3b` | FAIL | 521ms | — | 404 no disponible / sin acceso |
| `nvidia/nemotron-parse` | FAIL | 490ms | — | 400 no es modelo de chat |
| `nvidia/neva-22b` | FAIL | 396ms | — | 404 no disponible / sin acceso |
| `nvidia/nv-embed-v1` | FAIL | 311ms | — | 404 no disponible / sin acceso |
| `nvidia/nv-embedcode-7b-v1` | FAIL | 337ms | — | 404 no disponible / sin acceso |
| `nvidia/nv-embedqa-e5-v5` | FAIL | 339ms | — | 404 no disponible / sin acceso |
| `nvidia/nv-embedqa-mistral-7b-v2` | FAIL | 343ms | — | 404 no disponible / sin acceso |
| `nvidia/nvclip` | FAIL | 331ms | — | 404 no disponible / sin acceso |
| `nvidia/riva-translate-4b-instruct` | FAIL | 320ms | — | 404 no disponible / sin acceso |
| `nvidia/vila` | FAIL | 336ms | — | 404 no disponible / sin acceso |
| `poolside/laguna-xs-2.1` | FAIL | 487ms | — | 503 agotado (transitorio) |
| `snowflake/arctic-embed-l` | FAIL | 270ms | — | 404 no disponible / sin acceso |
| `writer/palmyra-creative-122b` | FAIL | 410ms | — | 404 no disponible / sin acceso |
| `writer/palmyra-fin-70b-32k` | FAIL | 350ms | — | 404 no disponible / sin acceso |
| `writer/palmyra-med-70b` | FAIL | 374ms | — | 404 no disponible / sin acceso |
| `writer/palmyra-med-70b-32k` | FAIL | 306ms | — | 404 no disponible / sin acceso |
| `zyphra/zamba2-7b-instruct` | FAIL | 311ms | — | 404 no disponible / sin acceso |

## Benchmarks web verificados (2026-08-13)

Búsqueda web del 2026-08-13. Fuente primaria: model cards oficiales, 
Artificial Analysis, BenchLM, GitHub. Fechas de release indicadas.

| Modelo | Release | Params (activos) | Ctx | Claves de benchmark | Fuente |
|---|---|---|---|---|---|
| `nemotron-3.5-lightning-30b-a3b` | 2026-08-11 | 30B (3B) MoE Mamba-2 | 1M | SWE-bench V 51.6, GPQA 76.9, Terminal-Bench 2.1 24.6 (3x Nano), GDPval-AA 824 (>Super y gpt-oss-120b) | NVIDIA model card |
| `liquid/lfm-2.5-2.6b` | 2026-08-04 | 2.6B dense | 128K | ToolSandbox 77.8 (vs Qwen3.5-9B 76.4, 4x mayor), IFBench 59.2, BrowseComp+ 26.9, 220 t/s | Liquid AI / VentureBeat |
| `cohere/north-mini-code` | 2026-06-09 | 30B (3B) MoE | 256K | AA Coding Index 33.4 (supera Nemotron 3 Super 120B), GPQA 75.7, TerminalBench-Hard 31.1, 2.8x throughput vs Devstral Small 2 | Cohere / AA / Raschka |
| `groq/compound` | 2025-08 | sistema con tools | — | NO LLM: usa gpt-oss-120b + Llama 4 Scout + Llama 3.3 70B con search/code exec/Wolfram server-side; supera GPT-4o-search en tools | GroqDocs |
| `thinkingmachines/inkling` | 2026-07-15 | 975B (41B) MoE | 1M | SWE-bench V 77.6 (vs Nemotron Ultra 71.9), Terminal-Bench 2.1 63.8, SWE-bench Pro 54.3, GPQA 87.2, AIME 97.1, multimodal | Thinking Machines / BenchLM |
| `meta/muse-glimmer-30b` | 2026-08-10 | 30B dense | 131K | MCP Atlas 75.5 (vs Gemma4-31B 54.2), SWE-bench Pro 51.2, AIME 94.7, IFBench 77, Apache 2.0, agente local | Meta / AA / BenchLM |
| `z-ai/glm-4.7` | 2025-12 | ~350B MoE | 131K | ⚠️ DEPRECADO Aug-2026 (usar GLM-5). SWE-bench V 73.8, LiveCodeBench 84.9, τ²-Bench 87.4, 939 t/s Cerebras | Cerebras / Z.ai |
| `minimaxai/minimax-m3` | 2026-06-01 | ~230B MoE (MSA) | 1M | SWE-bench Pro 59.0 (supera GPT-5.5), Terminal-Bench 2.1 66.0, MCP Atlas 74.2, AA Int #5/101, multimodal | MiniMax / AA / BenchLM |
| `mistralai/mistral-nemotron` | 2025-10 | turbo | — | excelente coding + instruction following + tool calling (enterprise agent) | NVIDIA blog |
| `deepseek-ai/deepseek-v4-flash` | 2026-07-31 | 284B (13B) MoE | 1M | 🔥 AA Int 51.8, Coding Index 69.1, SWE-bench V 79.0, LiveCodeBench v6 91.6, Terminal-Bench 56.9, GPQA 90.8, GDPval 1395, MIT | DeepSeek / AA / RankedAGI |
| `google/diffusiongemma-26b-a4b-it` | 2026-06-10 | 25.2B (3.8B) | 256K | generación por difusión: 1000+ t/s H100 (4x), MMLU Pro 77.6, GPQA 73.2 — calidad < Gemma 4 | Google DeepMind |
| `stepfun-ai/step-3.7-flash` | 2026-08 | 198B MoE | 256K | SWE-bench Pro 56.3, Terminal-Bench 2.1 59.5, 2º en SWE-bench Pro | StepFun |
| `qwen/qwen3.6-27b` | 2026 | 27B | 131K | multimodal, ~500 tps en Groq, AA Int 38 (vs Glimmer 35) | Groq / AA |
| `allam-2-7b` | 2025-07 | 7B | 4K | árabe-inglés (SDAIA), MMLU-Ar 69.2, MMLU-En 63.7, ~1800 tps — nicho árabe | GroqDocs / SDAIA |

### Conclusiones de la investigación

1. **NIM tiene 4 modelos nuevos de alto valor** para las escaleras de fallback:
   `deepseek-v4-flash-0731` (code/reason), `inkling` (code/reason), 
   `minimax-m3` (code/agent/vision), `step-3.7-flash` (code/reason/agent).
2. **`zai-glm-4.7` está deprecado** (Cerebras) → sustituir por GLM-5.x cuando 
   la key lo permita; mantener como fallback mientras responda.
3. **`groq/compound` y `compound-mini` NO son LLMs** — son sistemas con tools 
   server-side. Solo usables como search-agent explícito, nunca en pools de chat.
4. **`allam-2-7b`, `riva-translate-*`, `*guard*`, `ising-calibration`, 
   `gemini-robotics-*`, `nemotron-3.5-content-safety`**: especializados o 
   clasificadores → **excluidos de todos los pools** de chat/code.
5. **`nemotron-3-ultra-550b` en NIM free tarda >28s** → mantener excluido de la 
   escalera NIM (ya documentado en `config.py`); sí usarlo en OpenRouter.
