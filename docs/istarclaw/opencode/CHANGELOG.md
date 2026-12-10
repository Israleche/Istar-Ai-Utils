# Changelog de documentación

Cambios organizados por fecha en la carpeta `docs/`.

## 2026-08-14 — v4.7.1

- **Corregida contradicción de prefijos OmniRoute en 5 docs**: `omniroute.md`, `opencode-web.md`, `state.md`, `diagnostics.md`, `reporte-opencode-omniroute.md` decían que los IDs usaban prefijo `openrouter/` (unos) o `nvidia/` (otros) — **ambos incorrectos**. Verificado en vivo 2026-08-13: los IDs OmniRoute son **bare** (`z-ai/glm-5.2`, `auto/*`); cualquier prefijo da 400/404. `omniroute.md` reescrito con la lista real de 10 modelos del provider `nvidia`.
- **Actualizado `omniroute.md`**: modelo supremo `z-ai/glm-5.2` (ID bare, 100K ctx en config — no 1M), aliases `auto/*` reales (best-reasoning/best-coding/best-coding-fast/best-fast/best-vision/best-chat/best-free/smart/chat), nota de routing dinámico de `auto/*`.
- **Actualizado `state.md`**: ctx de GLM-5.2 corregido (100K, no 1M).
- **Actualizado system prompt `IstarCode.md`** (v3.1.0): escaleras de modelos verificadas 2026-08-13 — fila Codigo `laguna-m.1`→`laguna-s-2.1` (delistado), removido `hy3` (deprecado) de fallbacks/gotchas, GLM-5.2 supremo con ID bare, lista 404 ampliada (hy3, laguna-m.1, slugs `openrouter/`), lección 429≠404.
- **Actualizado `AGENTS.md` global**: lista 404 conocidos ampliada (hy3, laguna-m.1, slugs `openrouter/`), gotchas OmniRoute bare, 26 modelos configurados (16 OR + 10 OmniRoute).
- **Actualizado `CHANGELOG.md` raíz**: entrada v2.5.4 (reorganización total de modelos 2026-08-13).

## 2026-08-14 — v4.7.0

- **Modelo principal cambiado a OpenCode Zen DeepSeek V4 Flash**: `model` y `small_model` = `opencode/deepseek-v4-flash-free` (nativo Zen, 1M ctx, razonamiento). Agente `IstarCode` actualizado al mismo modelo.
- **Corregido `opencode.json` inválido**: reescrito con la estructura canónica (`provider` con `npm`/`options`/`models`). JSON validado.
- **Provider `openrouter` ampliado a 16 modelos `:free`** (agregados: Nemotron 3 Nano Omni 30B reasoning, Nemotron 3.5 Content Safety, alias `openrouter/free`). Eliminado `nvidia-nim` (pago).
- **Provider `nvidia` (OmniRoute)**: agregado `z-ai/glm-5.2` (supremo) + 9 aliases `auto/*`.
- **Actualizado `update-opencode-config.ps1`**: snapshot 2026-08-14, 26 modelos, modelo principal DeepSeek V4 Flash, agente IstarCode.
- **Actualizado `docs/opencode/state.md`** y **`docs/opencode/opencode-web.md`**: nuevo modelo principal, 16 modelos openrouter, separación de proveedores (`opencode`/`openrouter`/`nvidia`), MCP 6, plugins 8.

### 2026-08-14 (continuación) — retirada de Lyria + filtro `visible()` del picker

- **Retirada de Lyria del catálogo**: los 2 modelos de audio `google/lyria-3-clip-preview:free` y `google/lyria-3-pro-preview:free` (no-chat, ERR en chat) eliminados de la whitelist `openrouter` (18 → **16**). Requiere reiniciar `opencode web` para que el catálogo lo refleje. Actualizado `docs/benchmark/opencode-config-models-cleanup-2026-08-13.md` (sección 8).
- **Diagnosticado el filtro `visible()` del selector de modelos** (issue #28484): el picker de la web UI oculta modelos que no son "latest in family" ni están marcados `show`. La visibilidad persiste **solo en `localStorage`** del navegador (key `opencode.global.dat:model`), **no** en la DB. No hay config para desactivarlo. Workaround: script en Consola F12.
- **Actualizado `docs/opencode/opencode-web.md`**: nueva sección "Filtro visible() del selector de modelos" con código del filtro, persistencia y workaround.
- **Actualizado `docs/opencode/diagnostics.md`**: nuevo bug 7.7 (filtro `visible()`), incluye gotcha de Playwright (clicks a switches interceptados por `[data-slot="switch-control"]`).
- **Actualizado `docs/opencode/state.md`**: limitación del filtro `visible()` añadida a "Limitaciones conocidas".

## 2026-08-08 — v4.2.0

- **MCP servers limpiados a 10 verificados** (handshake JSON-RPC real): chroma-mcp, context7, filesystem, memory, sequential-thinking, playwright. Eliminados ~17 rotos/inexistentes. Backup: `opencode.json.bak-27mcp-2026-08-08`.
- **Bug corregido**: Caddyfile apuntaba a `3152` (puerto muerto) → `opencode.localhost` devolvía 502. Corregido a `reverse_proxy 127.0.0.1:3150` y recargado (HTTP 200 verificado).
- **Actualizado `docs/opencode/state.md`**: puerto 3150 operativo (no 3152), 4096 ocupado por Kilo (no zombie), DB 88.4 MB, 7 sesiones, MCP 10.
- **Actualizado `docs/opencode/opencode-web.md`**: MCP 10, DB 88.4 MB, sesiones 7, puerto 4096 = Kilo.
- **Actualizado `docs/opencode/architecture.md`**: MCP 10 verificados (no ~30).
- **Actualizado `docs/opencode/database.md`**: tamaño 88.4 MB, sesiones 7.
- **Actualizado `docs/opencode/omniroute.md`**: small_model real (`openrouter/nvidia/nemotron-3-super-120b-a12b:free`), PID 13684.
- **Actualizado `docs/opencode/diagnostics.md`**: small_model/model principal reales, 4096 = Kilo, limpieza MCP.
- **Actualizado `docs/agente-local/guia-de-uso-agente-local.md`**: 78+ tools / 9 agentes, multi-provider, comandos desde raíz del repo.
- **Actualizado `docs/agente-local/checklist-tecnico.md`**: modelos `:free` reales (hy3), puerto 6767 (no 8080).
- **Actualizado `ARCHITECTURE.md`**: 9 dominios de agentes (no 8).

## 2026-08-08 — v4.1.0

- **Script unificado**: integrada verificación post-reinicio en `IstarClaw-Launcher.ps1` (`-Verify`, opción 14 en menú interactivo).
- **`verify-opencode-after-reboot.ps1`**: reescrito como wrapper que delega al launcher.
- **Bug corregido**: `Write-Op` no definido en funciones de DB recovery del launcher → cambiado a `Write-Step`.
- **Actualizado `docs/opencode/state.md`**: estado real verificado (OmniRoute operativo, OpenRouter free OK, GLM vía OmniRoute OK).
- **Actualizado `docs/opencode/omniroute.md`**: OmniRoute operativo, IDs correctos de modelos (`openrouter/z-ai/glm-5.2`), aliases `auto/*`, separación de proveedores.
- **Actualizado `docs/opencode/opencode-web.md`**: proveedores separados (`openrouter` = solo `:free`, `nvidia` = OmniRoute), plugins limpios, IDs correctos.
- **Actualizado `docs/opencode/diagnostics.md`**: hallazgos nuevos (proveedores separados, verificación real de modelos, tool calls GLM fallan).
- **Actualizado `docs/opencode/setup-permanente.md`**: referencia a verificación unificada en launcher.
- **Actualizado `docs/opencode/launcher.md`**: agregado comando `-Verify`, sección de verificación post-reinicio.
- **Actualizado `docs/opencode/reporte-opencode-omniroute.md`**: secciones de proveedores separados, verificación real, script unificado.

## 2026-08-07 — v4.0.0

- Agregado `docs/opencode/setup-permanente.md` para auto-inicio, verificación post-reinicio y troubleshooting permanente.
- Actualizado `docs/index.md` con nueva estructura de navegación y referencia a `setup-permanente.md`.
- Actualizado `docs/opencode/architecture.md`:
  - Agregadas secciones de flujo de inicio, limitaciones conocidas y referencias ampliadas.
  - Ajustados componentes y alcance a la configuración actual.
- Actualizado `docs/opencode/launcher.md`:
  - Modos de uso corregidos: `-Interactive` como default, `-Auto` como modo automático explícito.
  - Agregados comandos rápidos de DB (`-DbStats`, `-ClearWal`, `-RecoverDb`, `-BackupDb`).
  - Agregada sección de archivos relacionados y referencias ampliadas.
- Actualizado `docs/opencode/opencode-web.md`:
  - Estado actualizado a 39 sesiones.
  - Agregadas referencias a `setup-permanente.md` y `proxy-solution.md`.
  - Ajustada última escritura de la DB.
- Actualizado `docs/opencode/omniroute.md`:
  - Agregadas notas sobre OmniRoute opcional y referencias ampliadas.
- Actualizado `docs/opencode/database.md`:
  - Contenido actualizado a 39 sesiones, 1373 mensajes, 4921 parts.
  - Agregada referencia a backups automáticos del launcher.
- Actualizado `docs/opencode/proxy-solution.md`:
  - Agregada sección de troubleshooting y referencias ampliadas.
- Actualizado `docs/opencode/diagnostics.md`:
  - Agregado bug #7.6 sidebar vacío como workaround confirmado.
  - Ajustados números de sesiones a 39.
  - Referencias ampliadas.
- Actualizado `docs/opencode/state.md`:
  - Estado actualizado a 39 sesiones.
  - Agregada sección de cambios de esta sesión y comando de verificación.
- Actualizado `docs/opencode/reporte-opencode-omniroute.md`:
  - Fecha de última actualización corregida.
  - Agregadas secciones de configuración permanente y limitaciones conocidas.
  - Sesiones actualizadas a 39.

## 2026-08-06 — v3.1.0

- Creado `docs/opencode/architecture.md` con componentes, configuración y alcance.
- Creado `docs/opencode/launcher.md` con modos de uso, comandos rápidos y recuperación.
- Creado `docs/opencode/opencode-web.md` con configuración, WorkingDirectory y URL pública.
- Creado `docs/opencode/omniroute.md` con backend, repo, comando y estado.
- Creado `docs/opencode/database.md` con ruta, contenido, migración y backups.
- Creado `docs/opencode/proxy-solution.md` con solución permanente Caddy + dominio fijo.
- Creado `docs/opencode/diagnostics.md` con bugs upstream, errores observados y workarounds.
- Creado `docs/opencode/state.md` con tabla resumen de estado por componente.
- Creado `docs/opencode/reporte-opencode-omniroute.md` como documento histórico unificado.
- Creado `docs/index.md` como índice general de navegación.
