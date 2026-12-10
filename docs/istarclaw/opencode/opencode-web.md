# OpenCode Web

Fuente canónica: `docs/index.md`

## Configuración

### opencode.json

`C:\Users\isral\.config\opencode\opencode.json`

#### Provider `opencode` (OpenCode Zen — modelo principal)

- **Modelo principal**: `opencode/deepseek-v4-flash-free` (DeepSeek V4 Flash, 1M ctx, razonamiento)
- **Small model**: `opencode/deepseek-v4-flash-free`
- Zen es proveedor nativo de opencode (`https://opencode.ai/zen/v1`); no requiere bloque custom en `provider`.

#### Provider `openrouter` (solo modelos :free)

- **Catálogo**: 16 modelos `:free` verificados (Nemotron Ultra/Super/Nano/Lightning/Omni, Gemma 4 31B/26B, GPT-OSS 20B, North Mini Code, Laguna S/XS, Liquid LFM, Content Safety, `openrouter/free`)
- **API Key**: `OPENROUTER_API_KEY`
- **Base URL**: `https://openrouter.ai/api/v1`

#### Provider `nvidia` (OmniRoute local)

- **Base URL**: `http://127.0.0.1:20128/v1`
- **API Key**: `not-used`
- **Modelo supremo**: `z-ai/glm-5.2`
- **Aliases**: `auto/best-reasoning`, `auto/best-coding`, `auto/best-coding-fast`, `auto/best-fast`, `auto/best-vision`, `auto/best-chat`, `auto/best-free`, `auto/smart`, `auto/chat`

### Separación de proveedores

- **OpenCode Zen**: modelo principal DeepSeek V4 Flash (nativo).
- **OpenRouter**: solo modelos `:free`. GLM no está disponible en OpenRouter.
- **NVIDIA (OmniRoute)**: GLM, DeepSeek, Grok, Claude, MiniMax, Llama 4, Qwen, etc.
- Los IDs de modelos OmniRoute son **bare** (`z-ai/glm-5.2`, `auto/...`) — NUNCA prefijar con `nvidia/` ni `openrouter/` (400/404, verificado 2026-08-13).

### Migración aplicada

- Se fusionó `opencode.json` actual con `opencode.json.bak`.
- Se eliminaron plugins rotos (`opencode-gitlab-auth`, `opencode-subagent-statusline`).
- Se eliminó clave inválida `subagent_depth` del backup viejo (restaurada como `2`).
- Se preservó puerto `3150` y los MCP ya probados.
- Se agregaron los MCP servers originales que faltaban.
- Se restauraron `subagent_depth: 2` y `tool_output: {max_lines: 5000, max_bytes: 200000}`.

### Plugins activos

- `opencode-context`
- `opencode-skills`
- `@langfuse/opencode-observability-plugin`

### MCP servers (10 verificados con handshake 2026-08-08)

chroma-mcp, context7, filesystem, memory, sequential-thinking, playwright.

> Los ~17 servers previos (docmancer, reposkein, orangepro, argot, reflex, martin-loop, patchwarden, ai-loop-library, enconvert, zeropath, seamless, lore, amber, mem0, argent, bernstein, autoevolve, covalent-bond, modelbound, needle, redis-mcp, ejentum-mcp, ozbridge) fueron eliminados por inexistentes/rotos. Backup: `opencode.json.bak-27mcp-2026-08-08`. Verificar con handshake antes de re-añadir cualquiera.

## WorkingDirectory

OpenCode web se lanza desde `S:\Proyectos\IstarClaw` para preservar el contexto del proyecto.

- Si esa ruta no existe, cae a `$env:USERPROFILE`.
- Esto asegura que la UI abra en el proyecto correcto y comparta la misma vista de sesiones.

## URL pública estable

El launcher expone OpenCode web en:

- `http://opencode.localhost/`

Detrás del proxy, el puerto interno real es `3150`.

## Estado actual

| Componente | Estado | Detalle |
|------------|--------|---------|
| OpenCode Web | ✅ HTTP 200 | `http://opencode.localhost/` |
| Puerto interno | ✅ 3150 | Escucha en `127.0.0.1:3150` |
| Auth | ⚪ Desactivado | Sin login por defecto |
| Config | ✅ separada | `opencode` = Zen (DeepSeek V4 Flash); `openrouter` = solo `:free`; `nvidia` = OmniRoute |
| Plugins | ✅ limpios | 8 plugins activos, sin rotos |
| MCP | ✅ 6 servidores | Verificados con handshake 2026-08-14 |

## Base de datos

- Ruta: `C:\Users\isral\.local\share\opencode\opencode.db`
- Tamaño: 88.4 MB
- Sesiones visibles en API: 7
- Backup: `opencode.db.bak-4096to3150`
- Backups automáticos: `C:\Users\isral\.local\share\opencode\backup\`

## Filtro `visible()` del selector de modelos (issue #28484)

El picker de modelos de la web UI (Ajustes → Servidor → Modelos y el selector de sesión)
**no muestra todos los modelos del catálogo**: oculta silenciosamente cualquier modelo con
`release_date` válida que NO sea "latest in family within 6 months" (según models.dev) y que
no esté marcado como `show` por el usuario.

- **Código** (`packages/app/src/context/models.tsx`): `visible(k) = I==="hide" ? false : (I==="show" || c().has(k) || !a().get(k)?.isValid)` donde `u()` = visibilidad del usuario, `c()` = "latest in family", `a()` = release_date.
- **No hay config ni env para desactivarlo** (feature request #28484 abierta; docs oficiales confirman que no existe toggle).
- **El estado de visibilidad persiste SOLO en `localStorage` del navegador** (key `opencode.global.dat:model` → `user[]` con `providerID`/`modelID`/`visibility: "show"|"hide"`). **NO** se guarda en la DB `opencode.db` (no hay tabla de storage; `account_state` vacío). Cada navegador tiene su localStorage aislado — cambios vía Playwright/headless **no** afectan al navegador del usuario.
- **Workaround (navegador del usuario)**: abrir Consola (F12) y ejecutar un script que setee `visibility:"show"` en los modelos ocultos y `location.reload()`. Alternativa: activar el switch de cada modelo en Ajustes → Servidor → Modelos (persiste igual en localStorage).
- **Regla**: si un modelo está en la whitelist pero no aparece en el selector, es este filtro — no un problema de config. El whitelist controla el catálogo; la visibilidad del picker se controla en localStorage.

## Limitaciones conocidas

- Tool calls con GLM vía OmniRoute fallan con `Unexpected server error` (bug OpenCode, no config).
- Aliases `auto/*` pueden fallar con `database is locked` en algunas llamadas (bug OpenCode).
- Sidebar vacío en web UI: workaround = clic icono servidor → proyecto en "Recent projects".
- Puerto 4096 lo ocupa Kilo (PID 15136) — no usar para OpenCode web.
- El selector de modelos oculta modelos por el filtro `visible()` (ver sección anterior).

## Referencias

- `docs/opencode/architecture.md` — componentes.
- `docs/opencode/launcher.md` — comandos y recuperación.
- `docs/opencode/proxy-solution.md` — solución permanente.
- `docs/opencode/database.md` — persistencia de sesiones.
- `docs/opencode/setup-permanente.md` — auto-inicio y verificación.
- `docs/opencode/state.md` — estado actual.
- `docs/opencode/diagnostics.md` — errores observados.
