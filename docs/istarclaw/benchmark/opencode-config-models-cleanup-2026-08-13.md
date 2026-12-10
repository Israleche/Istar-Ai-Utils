# OpenCode Config Models Cleanup - IstarClaw

**Fecha:** 2026-08-13 · **Entorno:** Windows 11 / PowerShell 7
**Autor:** Istar (vibe coding puro total) · **Verificación:** empírica (OpenRouter API viva + OmniRoute local + código interno del gateway)

---

## 1. Resumen

| Item | Antes | Después |
|------|-------|---------|
| Modelos `provider.openrouter.models` | 9 | **13** (4 añadidos verificados) |
| Modelos `provider.nvidia.models` (OmniRoute) | 30 | **9** (21 removidos: IDs inválidos/rotos) |
| Total modelos config | 39 | **22** |
| Modelos con emojis + categorías | 0 | **22** |
| MCP servers conectados | 6/6 | 6/6 ✓ |
| Config válido (JSON parse) | ✓ | ✓ |
| Script regenerador sincronizado | ✗ (versión vieja con muertos) | ✓ |

> **Actualización 2026-08-14:** la whitelist de OpenRouter se amplió a **18** free (todos los que devuelve `/api/v1/models` con pricing 0) y luego se redujo a **16** al retirar los 2 modelos Lyria (audio, no-chat, no sirven chat). Ver sección 8.

**Método:** cada modelo se verificó **en vivo** contra su endpoint real (OpenRouter `chat/completions` o OmniRoute `127.0.0.1:20128/v1`, max_tokens=1). Los IDs del gateway se confirmaron leyendo el código interno de OmniRoute (`builtinCatalog.ts`, `registry/zai`, `executors/glm.ts`) — no de memoria.

---

## 2. Modelos añadidos a OpenRouter (4) — verificados 200 en vivo

| Modelo | Respuesta API | Rol |
|--------|---------------|-----|
| `google/gemma-4-31b-it:free` | **200** | CHAT (gemma-4-31b-it:free LIVE en OpenRouter, verif. 2026-08) |
| `poolside/laguna-s-2.1:free` | **200** | CODING (favorito escalera server) |
| `nvidia/nemotron-3.5-lightning:free` | **200** | FAST (pool code del server) |
| `liquid/lfm-2.5-2.6b:free` | **200** | ULTRA LIGHT (pool light del server) |

---

## 3. Modelos removidos del provider `nvidia` (OmniRoute) — 21

### 3a. IDs con prefijo `nvidia/...` (17) — 400/404: formato inválido

El gateway OmniRoute **no acepta el prefijo `nvidia/`** en el ID del modelo — sus IDs son **bare** (`glm-5.2`, `auto/...`, `zai/glm-5.2`). Todos estos daban 400/404:

`nvidia/z-ai/glm-5.2`, `nvidia/z-ai/glm-5.2-xhigh`, `nvidia/z-ai/glm-5`, `nvidia/z-ai/glm-5.1`, `nvidia/z-ai/glm-4.7`, `nvidia/minimax/minimax-m2.1`, `nvidia/minimax/minimax-m3`, `nvidia/x-ai/grok-4.3`, `nvidia/anthropic/claude-sonnet-4.6`, `nvidia/openai/gpt-5`, `nvidia/meta-llama/llama-4-maverick`, `nvidia/meta-llama/llama-4-scout`, `nvidia/cohere/north-mini-code:free`, `nvidia/tencent/hy3`, `nvidia/qwen/qwen3-coder`, `nvidia/openai/gpt-oss-20b:free`

### 3b. `auto/glm` — 502/500 (roto)

El alias `auto/glm` (familia GLM) devuelve 502/500 — la conexión GLM no está operativa en el gateway. **Excluido.**

### 3c. `auto/*` no verificados (4) — fuera por regla "solo lo verificado"

`auto/fast`, `auto/reasoning`, `auto/coding`, `auto/vision` no se verificaron en vivo → fuera. (El catálogo `builtinCatalog.ts` los soporta, pero la regla es: solo entra lo probado.)

---

## 4. GLM-5.2 (SUPREMO) — excluido, requiere conexión GLM en OmniRoute

| ID probado | Auth | Respuesta |
|------------|------|-----------|
| `z-ai/glm-5.2` | `not-used` (opencode) | **404** |
| `z-ai/glm-5.2` | NVIDIA key | **401** |
| `glm-5.2` (bare) | NVIDIA key | **401** (existe, rechaza auth) |
| `glm-5.2` (bare) | `not-used` | **404** |
| `zai/glm-5.2` | `not-used` | **404** |

**Diagnóstico (código interno):** `GlmExecutor` usa IDs bare `glm-5.2` / `glm-5.2-high` / `glm-5.2-max` (effort tiers → `{baseModel: "glm-5.2", effort}`). El 401 con key NVIDIA = el gateway **reconoce** el modelo pero rechaza la auth de esa key para GLM. Con `not-used` (la apiKey real de opencode) da 404 = no hay conexión GLM configurada accesible.

**Para activarlo:** configurar una conexión GLM (Z.AI) en el dashboard de OmniRoute con su API key, y usar el ID **bare** `glm-5.2` (o `glm-5.2-high`/`glm-5.2-max` para effort tiers) — **nunca** `z-ai/glm-5.2` ni `nvidia/z-ai/glm-5.2`.

---

## 5. Modelos que quedan en la config (22)

### `provider.openrouter` (13) — todos verificados 200 en vivo

| Modelo | Emoji | Rol |
|--------|-------|-----|
| `nvidia/nemotron-3-ultra-550b-a55b:free` | 🧠 | MAIN (razonamiento) |
| `nvidia/nemotron-3-super-120b-a12b:free` | ⚡ | SMALL |
| `nvidia/nemotron-3-nano-30b-a3b:free` | 🚀 | SPEED |
| `nvidia/nemotron-3.5-lightning:free` | 🔥 | FAST |
| `nvidia/nemotron-nano-12b-v2-vl:free` | 👁️ | VISION |
| `nvidia/nemotron-nano-9b-v2:free` | 🪶 | LIGHT |
| `liquid/lfm-2.5-2.6b:free` | 💧 | ULTRA LIGHT |
| `google/gemma-4-31b-it:free` | 💬 | CHAT |
| `google/gemma-4-26b-a4b-it:free` | 💬 | CHAT LIGHT |
| `openai/gpt-oss-20b:free` | 🐋 | OPEN |
| `cohere/north-mini-code:free` | 💻 | CODING |
| `poolside/laguna-s-2.1:free` | 🌴 | CODING |
| `poolside/laguna-xs-2.1:free` | 🌴 | CODING LIGHT |

### `provider.nvidia` → OmniRoute local (9) — todos verificados 200 en vivo

| Modelo | Emoji | Rol |
|--------|-------|-----|
| `auto/best-reasoning` | 🧠 | SUPREMO (1M ctx) |
| `auto/best-coding` | 💻 | CODING |
| `auto/best-coding-fast` | 💻⚡ | CODING FAST |
| `auto/best-fast` | ⚡ | FAST |
| `auto/best-vision` | 👁️ | VISION |
| `auto/best-chat` | 💬 | CHAT |
| `auto/best-free` | 🆓 | FREE |
| `auto/smart` | 🧠 | SMART |
| `auto/chat` | 💬 | CHAT |

> **Nota:** el provider se llama `nvidia` en la config pero apunta a **OmniRoute local** (`http://127.0.0.1:20128/v1`, apiKey `not-used`). El nombre es histórico; el `name` del provider ya dice "OmniRoute local".

---

## 6. Verificación

```
JSON parse → VALID (22 modelos: 13 openrouter + 9 omniroute)
default_agent → IstarCode (top-level)
model → nvidia/nemotron-3-ultra-550b-a55b:free (MAIN)
small_model → nvidia/nemotron-3-super-120b-a12b:free
Script update-opencode-config.ps1 → sintaxis OK, modelos idénticos (22/22), ejecutado OK
Backups → opencode.json.pre-cleanup-20260813-070417 + pre-script-20260813-072307
```

> **Importante:** opencode **no hace hot-reload** de la config — hay que **reiniciar opencode** para que tome los cambios.

---

## 7. Consistencia con el server (`src/openrouter.py`)

Los 13 modelos del config OpenCode son subconjunto de la lista LIVE del server
(verificada 2026-08-12/13): nemotron ultra/super/nano-9b/nano-30b/nano-12b-vl,
nemotron-3.5-lightning, gemma-4-26b, gemma-4-31b, north-mini-code, gpt-oss-20b,
laguna-s-2.1, laguna-xs-2.1, lfm-2.5-2.6b — todos presentes en `_POOLS`/`_GLOBAL_POOL`.
Sin drift entre config OpenCode y server.

---

## 8. Ampliación a 18 y retirada de Lyria (2026-08-14)

### 8a. Ampliación a 18 free

El usuario pidió TODOS los free de OpenRouter, no solo 13. `GET /api/v1/models` devuelve
**18 modelos con pricing prompt=0/completion=0**. Se amplió la whitelist a 18 añadiendo:

| Modelo | Verificación | Rol |
|--------|--------------|-----|
| `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | ✅ 200 | VISION/REASON (omni multimodal) |
| `nvidia/nemotron-3.5-content-safety:free` | ✅ 200 | GUARD (clasificador, no conversacional) |
| `openrouter/free` | ✅ 200 | ALIAS (routing automático) |
| `google/lyria-3-clip-preview:free` | ⚠️ ERR en chat | AUDIO (no-chat, solo visible) |
| `google/lyria-3-pro-preview:free` | ⚠️ ERR en chat | AUDIO (no-chat, solo visible) |

Configs añadidas para los 3 nuevos de chat (16 configs totales).

### 8b. Retirada de Lyria (18 → 16)

Los 2 modelos Lyria (`google/lyria-3-clip-preview:free`, `google/lyria-3-pro-preview:free`)
son de **audio, no conversacionales** (ERR en chat). El usuario pidió quitarlos del JSON:

- Whitelist `openrouter`: **18 → 16** modelos.
- Nombre del provider actualizado a "OpenRouter — 16 modelos free verificados (2026-08-13)".
- `models` keys = 16 (nunca incluyeron Lyria).
- **Requiere reiniciar `opencode web`** para que el catálogo refleje la whitelist de 16 (opencode no hace hot-reload).

### 8c. Filtro `visible()` del picker (issue #28484)

Aunque la whitelist tiene los 16, el selector de la web UI solo mostraba 7 (los "latest in
family" según models.dev). El filtro `visible()` oculta el resto salvo que se marquen `show`
en `localStorage["opencode.global.dat:model"]`. No hay config para desactivarlo. Workaround:
script en Consola F12 (setear `visibility:"show"` + `location.reload()`) o activar switches en
Ajustes → Servidor → Modelos. Detalle completo en `docs/opencode/opencode-web.md`.