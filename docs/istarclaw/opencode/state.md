# Estado actual verificado

Fuente canónica: `docs/index.md`

Fecha: 2026-08-28 (holístico: 17 MCPs + portal Rive/Lenis/GSAP + runtime-context branch)

## Tabla resumen

| Servicio | Estado | Detalle |
|----------|--------|---------|
| OmniRoute | ✅ OPERATIVO | `http://127.0.0.1:20128/` responde, `/v1/models` 200 |
| OpenRouter | ✅ :free models | GLM no va por OpenRouter; OpenRouter solo para modelos `:free` |
| OpenCode CLI | ✅ v1.18.23 | `scoop` x64-baseline (backup arm64 guardado, DB única 106 sesiones) |
| OpenCode Web | ✅ HTTP 200 | `http://opencode.localhost/` → puerto interno `3150` |
| API sesiones | ✅ responde | `GET /session` → 106 sesiones (DB única web/cli/desktop) |
| DB | ✅ intacta | `opencode.db` 761 MB (compartida, handoff §6 completo) |
| Config | ✅ separada | `opencode` = Zen (DeepSeek V4 Flash); `openrouter` = solo `:free`; `nvidia` = OmniRoute (GLM supremo) + `nim` |
| MCP | ✅ 17 servidores | Verificados 2026-08-28: replit, lovable, v0, monday 90t, github 44t, chroma, context7, filesystem, memory, sequential-thinking, playwright, fetch, zread, zai-vision, web-search-prime, web-reader, cloudflare |
| Plugin runtime-context | ✅ activo | 4 líneas densas con branch + tool `get_runtime_context` full |
| Launcher | ✅ con fallback | `-KillPortZombie`, fallback 3150-3160, Caddy auto-update |
| Caddy | ✅ activo | v2.11.4, `opencode.localhost` → `127.0.0.1:3150` |
| Portal istarcloud.uk | ✅ pulido | Hero Rive `vehicles.riv` bumpy + Lenis smooth scroll + GSAP stagger + health probes 30s con latencia |

## Proveedores configurados en opencode.json

### opencode (OpenCode Zen — modelo principal)

- **Modelo principal**: `opencode/deepseek-v4-flash-free` (DeepSeek V4 Flash, 1M ctx, razonamiento)
- **Small model**: `opencode/deepseek-v4-flash-free`
- Zen es proveedor nativo de opencode (`https://opencode.ai/zen/v1`), no requiere bloque custom.

### openrouter (solo :free)

- **Catálogo**: 16 modelos `:free` verificados (Nemotron Ultra/Super/Nano/Lightning/Omni, Gemma 4 31B/26B, GPT-OSS 20B, North Mini Code, Laguna S/XS, Liquid LFM, Content Safety, `openrouter/free`)
- **API Key**: `OPENROUTER_API_KEY`

### nvidia (OmniRoute local)

- **Base URL**: `http://127.0.0.1:20128/v1`
- **Modelo supremo**: `z-ai/glm-5.2` (ID bare, 100K ctx en config, reasoning xhigh)
- **Aliases**: `auto/best-reasoning`, `auto/best-coding`, `auto/best-coding-fast`, `auto/best-fast`, `auto/best-vision`, `auto/best-chat`, `auto/best-free`, `auto/smart`, `auto/chat`

## MCP servers (10 verificados 2026-08-08)

chroma-mcp, context7, filesystem, memory, sequential-thinking, playwright.

Los ~17 servers previos (docmancer, reposkein, orangepro, argot, reflex, martin-loop, patchwarden, ai-loop-library, enconvert, zeropath, seamless, lore, amber, mem0, argent, bernstein, autoevolve, covalent-bond, modelbound, needle, redis-mcp, ejentum-mcp, ozbridge) fueron eliminados por inexistentes/rotos. Backup: `opencode.json.bak-27mcp-2026-08-08`.

## Estado de puertos

| Puerto | Estado | Nota |
|--------|--------|------|
| 3150 | ✅ OPERATIVO | OpenCode web (PID 18632) |
| 20128 | ✅ OPERATIVO | OmniRoute (PID 13684) |
| 4096 | ⚠️ OCUPADO | Kilo (PID 15136) — no usar para OpenCode web |

## Soluciones aplicadas

1. **Launcher actualizado** con `-KillPortZombie` que intenta:
   - `Stop-Process` si el PID existe
   - `SetTcpEntry` (iphlpapi.dll, `MIB_TCP_STATE_DELETE_TCB`) como fallback elevado
   - Relanzamiento automático elevado via helper externo

2. **Fallback automático de puerto**: si `3150` está ocupado, el launcher busca el siguiente puerto libre en el rango `3150-3160`, inicia OpenCode ahí y actualiza Caddy automáticamente.

3. **Caddy actualizado** para apuntar a `3150` (2026-08-08): el Caddyfile apuntaba a `3152` (puerto muerto) y `opencode.localhost` devolvía 502; corregido a `reverse_proxy 127.0.0.1:3150` y recargado.

## Limitaciones conocidas

- **Tool calls con GLM vía OmniRoute** fallan con `Unexpected server error` (bug OpenCode, no config).
- **Aliases `auto/*`** pueden fallar con `database is locked` (bug OpenCode).
- **Sidebar vacío en web UI**: workaround = clic icono servidor → proyecto en "Recent projects".
- **Puerto 4096**: lo ocupa Kilo (PID 15136); no usar para OpenCode web.
- **Selector de modelos oculta modelos** por el filtro `visible()` (issue #28484): solo muestra "latest in family" + los marcados `show` en `localStorage["opencode.global.dat:model"]`. No hay config para desactivarlo; workaround = script en Consola F12 o activar switches en Ajustes → Servidor → Modelos. Ver `docs/opencode/opencode-web.md`.

## Comandos útiles

```powershell
# Verificar estado
.\IstarClaw-Launcher.ps1 -Status

# Verificación post-reinicio
.\IstarClaw-Launcher.ps1 -Verify

# Verificar proxy
Invoke-WebRequest -Uri 'http://opencode.localhost/' -UseBasicParsing
```

## Referencias

- `docs/opencode/launcher.md` — comandos y recuperación
- `docs/opencode/omniroute.md` — backend y estado
- `docs/opencode/diagnostics.md` — errores y bugs upstream