# Reporte de diagnóstico e implementación: OmniRoute + OpenCode

Fecha: 2026-08-06
Última actualización: 2026-08-08 22:53 PDT (fix modelos rotos + verificación endpoints)

> Documento histórico completo. Para la información actualizada organizada por tema, usar el índice en `docs/index.md`.

## Resumen de integración realizada

### Configuración fusionada

- Se combinó `opencode.json` actual con el backup original (`opencode.json.bak`).
- Se preservó el puerto `3150` y los MCP ya probados.
- Se agregaron los MCP servers originales que faltaban (~20 adicionales).
- **2026-08-08 (limpieza final)**: se eliminaron los ~17 servers rotos y quedaron **10 verificados con handshake JSON-RPC real** (chroma-mcp, context7, filesystem, memory, sequential-thinking, playwright). Backup: `opencode.json.bak-27mcp-2026-08-08`.
- Se restauraron `subagent_depth: 2` y `tool_output: {max_lines: 5000, max_bytes: 200000}`.
- Se mantuvo `snapshot: false` por rendimiento.

### Proveedores separados (2026-08-08)

- **`openrouter`**: OpenRouter directo. Solo modelos `:free` confirmados funcionan en esta instancia de OmniRoute.
- **`nvidia`**: OmniRoute local con modelos verificados (`nvidia/nemotron-3-ultra-550b-a55b:free`, `nvidia/nemotron-3-super-120b-a12b:free`).
- IDs OpenRouter con prefijo `openrouter/` **no funcionan** en este OmniRoute (404 en `/v1/chat/completions`).
- GLM **no** está disponible actualmente en esta instancia de OmniRoute; requiere conexión NVIDIA `anthropic-compatible-cc-*` activa.

### Plugins rotos eliminados

- `opencode-gitlab-auth` — removido
- `opencode-subagent-statusline` — removido
- Clave inválida `subagent_depth` del backup viejo — corregida a `2`

### Verificación real (2026-08-08)

| Prueba | Resultado |
|--------|-----------|
| `opencode run -m nvidia/nemotron-3-ultra-550b-a55b:free` | OK (antes fallaba con prefijo `openrouter/`) |
| OmniRoute `/v1/chat/completions` con `nvidia/nemotron-3-ultra-550b-a55b:free` | HTTP 200 |
| OmniRoute `/v1/models` | HTTP 200, catálogo extenso |
| `opencode.json` JSON válido | ✅ |
| Modelos `openrouter/z-ai/glm-5.2`, `openrouter/meta-llama/llama-4-scout`, etc. | 404 (no enrutables en esta instancia) |
| `auto/glm` | 502 (sin conexión GLM activa en OmniRoute) |

### Limitaciones confirmadas

- Tool calls con GLM vía OmniRoute fallan con `Unexpected server error` (bug upstream OpenCode).
- Aliases `auto/*` pueden fallar con `database is locked` (bug upstream OpenCode).
- Modelos con prefijo `openrouter/` o `nvidia/` no son enrutables en esta instancia de OmniRoute (400/404); usar IDs **bare** (`z-ai/glm-5.2`, `auto/...`) o modelos `:free` de OpenRouter directo.
- GLM-5.2 no está disponible hasta agregar una conexión NVIDIA activa en OmniRoute.

## Base de datos traspasada

- Se reemplazó `opencode.db` por el backup completo `opencode.db.bak-4096to3150`.
- Se limpiaron `opencode.db-wal` y `opencode.db-shm` para forzar un checkpoint limpio.
- Tamaño final: 87.9 MB.
- Sesiones recuperadas: 39 visibles en API `/session`.

## Verificación

- OpenCode web reiniciado correctamente en `http://opencode.localhost/`.
- API de sesiones responde con 39 sesiones completas.
- Configuración aplicada sin errores de parseo.
- Launcher funcional sin errores de visualización.

## Script unificado

- `IstarClaw-Launcher.ps1` ahora incluye verificación post-reinicio (`-Verify`) integrada.
- `verify-opencode-after-reboot.ps1` es un wrapper que delega al launcher.
- Menú interactivo con opción 14: "Verificación post-reinicio".

## Limitaciones conocidas

- OpenCode web 1.18.x puede mostrar el sidebar vacío aunque la API devuelva sesiones. Workaround: clic en icono de servidor → proyecto en "Recent projects".
- El puerto `4096` quedó con entrada TCP zombie irrecuperable sin admin + reinicio.
- OmniRoute es opcional; si no responde, el launcher lo intenta arrancar pero no bloquea el uso de OpenCode.

## Referencias

- `docs/index.md` — índice de documentación actualizada.
- `docs/opencode/architecture.md` — arquitectura del sistema.
- `docs/opencode/launcher.md` — documentación del launcher.
- `docs/opencode/opencode-web.md` — configuración de OpenCode web.
- `docs/opencode/proxy-solution.md` — solución permanente de origen.
- `docs/opencode/setup-permanente.md` — auto-inicio y verificación.
- `docs/opencode/diagnostics.md` — errores y bugs upstream.
- `docs/opencode/state.md` — estado actual.
- `docs/opencode/database.md` — base de datos y backups.
- `docs/opencode/omniroute.md` — backend OmniRoute y estado.
