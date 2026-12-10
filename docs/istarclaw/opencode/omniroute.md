# OmniRoute

Fuente canónica: `docs/index.md`

## Backend local

OmniRoute es el gateway local que expone los proveedores LLM en formato compatible con OpenAI.

## Repo y comando

- **Repo**: `S:\Proyectos\OmniRoute` — clon de `https://github.com/diegosouzapw/OmniRoute` (movido dentro de IstarClaw 2026-08-10; `.git` conservado para updates)
- **Comando**: `npm run dev`
- **Puerto**: `20128`
- **URL**: `http://127.0.0.1:20128/`
- **`.env`**: copia del runtime local (`~/.omniroute/.env`) — PORT, secrets, NVIDIA_API_KEY, OPENCODE_BIN_PATH. Cubierto por `.gitignore` (`omniroute/`).

## Configuración en OpenCode

- **Proveedor**: `nvidia`
- **Base URL**: `http://127.0.0.1:20128/v1`
- **API Key**: `not-used` (OmniRoute no requiere auth local)
- **Modelo supremo**: `z-ai/glm-5.2` (ID **bare**, 100K ctx en config, reasoning xhigh)
- **Small model** (global): `opencode/deepseek-v4-flash-free` (OpenCode Zen)
- **Aliases disponibles**: `auto/best-reasoning`, `auto/best-coding`, `auto/best-coding-fast`, `auto/best-fast`, `auto/best-vision`, `auto/best-chat`, `auto/best-free`, `auto/smart`, `auto/chat`

### IDs correctos de modelos (verificado en vivo 2026-08-13)

Los IDs OmniRoute son **bare** — el gateway NO acepta prefijo de provider (`nvidia/` ni `openrouter/` → 400/404). En la config de OpenCode (provider `nvidia`):

- `z-ai/glm-5.2` — GLM-5.2 supremo (👑)
- `auto/best-reasoning` — routing razonamiento (🧠)
- `auto/best-coding` — routing coding (💻)
- `auto/best-coding-fast` — coding rápido (⚡)
- `auto/best-fast` — rápido (🏃)
- `auto/best-vision` — visión (👁️)
- `auto/best-chat` — chat (💬)
- `auto/best-free` — free (🆓)
- `auto/smart` — smart (+10% exploración) (🎓)
- `auto/chat` — chat rápido (🗨️)

**Importante**: usar SIEMPRE IDs bare (`z-ai/glm-5.2`, `auto/...`). Los prefijos `nvidia/` o `openrouter/` devuelven 400/404. Los aliases `auto/*` son routing dinámico (scoring sobre ~60 modelos conectados), NO modelos fijos; pueden dar `database is locked` transitorio — reintentar o usar modelo directo.

## Estado actual

| Componente | Estado | Detalle |
|------------|--------|---------|
| OmniRoute | ✅ OPERATIVO | v3.8.50 en `S:\Proyectos\OmniRoute`, dashboard 200 (PID variable, webpack mode) |
| `/v1/models` | ✅ responde | 401 = auth requerida (esperado); dashboard/login 200 |
| Repo | ✅ Existe | `S:\Proyectos\OmniRoute` (clon diegosouzapw/OmniRoute v3.8.50) |

## Nota histórica

- **2026-08-10 (resolución)**: Re-clonado `diegosouzapw/OmniRoute` v3.8.50 → `S:\Proyectos\OmniRoute` (200 MB clon + 3.4 GB node_modules, `.git` conservado; `omniroute/` añadido al `.gitignore` de IstarClaw). `.env` copiado de `~/.omniroute/.env`. Launcher L313 corregido (repo + Desktop, hash idéntico). **2 bugs del upstream corregidos localmente** (v3.8.50, commit b4fc835 TinyCMS #8736):
  - `src/shared/components/modelSelectModalHelpers.ts`: faltaba `}` al cerrar `isProviderModelHidden` → fallo de parseo `import/export cannot be used outside of module code` (500 en API). Fix: 1 línea.
  - `open-sse/executors/wasm_signer_bg.wasm`: binario referenciado por `tinycmsSigner.ts` **nunca commiteado** (404 en repo y npm) → `Module not found`. Fix local: placeholder vacío (solo afecta provider TinyCMS). ⚠️ `git pull` sobrescribirá ambos fixes.
  - **Arranque**: `npm install` + `npm approve-scripts` (allow-scripts de npm bloqueaba postinstall de better-sqlite3/koffi/onnxruntime/tls-client/opencode-ai/core-js/bun) + `OMNIROUTE_USE_TURBOPACK=0` (bug Next 16.2.12 en dev; webpack OK).

## Recuperación

1. Ejecutar `.\IstarClaw-Launcher.ps1 -RestartOmni`.
2. Si el launcher no puede iniciarlo, revisar que el repo exista y que `npm run dev` funcione manualmente.

## Notas

- OmniRoute es el backend principal para GLM y modelos NVIDIA NIM.
- GLM **no** está disponible en OpenRouter; solo vía OmniRoute local.
- Los modelos OpenRouter de pago fallan con tool calls vía OmniRoute ("Unexpected server error").
- Tool calls con GLM vía OmniRoute pueden fallar con `Unexpected server error` (bug OpenCode, no config).
- Aliases `auto/*` pueden fallar con `database is locked` en algunas llamadas (bug OpenCode).
- El health check del launcher usa HTTP local, no tool calls, para evitar colgarse.
- OmniRoute es opcional; si no responde, el launcher lo intenta arrancar pero no bloquea el uso de OpenCode.

## Proveedores separados

| Provider | Origen | Modelos |
|----------|--------|---------|
| `openrouter` | OpenRouter directo | Solo modelos `:free` (Nemotron, HY3, Laguna, Gemma, GPT-OSS, etc.) |
| `nvidia` | OmniRoute local | GLM, DeepSeek, Grok, Claude, MiniMax, Llama 4, Qwen, etc. |

## Referencias

- `docs/opencode/architecture.md` — componentes.
- `docs/opencode/launcher.md` — comandos y recuperación.
- `docs/opencode/opencode-web.md` — configuración de OpenCode.
- `docs/opencode/proxy-solution.md` — dominio fijo y proxy.
- `docs/opencode/setup-permanente.md` — auto-inicio.
- `docs/opencode/state.md` — estado actual.
- `docs/opencode/diagnostics.md` — errores observados.
