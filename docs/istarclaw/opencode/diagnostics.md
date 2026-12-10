# Diagnósticos: errores, bugs upstream y workarounds

Fuente canónica: `docs/index.md`

## Bugs upstream resueltos

### 7.1 Bug de lista vacía en web UI — RESUELTO por actualización upstream

- El issue **#40399** ("Session history list is empty on the Web UI homepage", reportado en 1.18.12) está **cerrado** en el repo `anomalyco/opencode`.
- OpenCode se actualizó de **1.18.10 → 1.18.15** (npm global `opencode-ai`).
- El changelog de 1.18.15 incluye fixes de web UI ("Blob-based attachments load correctly in the web UI", "Session lists now sort by persisted activity time more reliably").
- **Verificado**: la API `GET /session` del servidor web devuelve sesiones con título, `projectID` y `directory` correctos. El frontend 1.18.15 las renderiza.

### 7.2 Binarios duplicados — RESUELTO

- `opencode-windows-x64` (el binario que devolvía exit code `-1073741819`) fue **desinstalado** de npm global. Solo queda `opencode-ai` como binario válido.
- La variable `OPENCODE_BIN_PATH` apunta al binario correcto: `C:\Users\isral\AppData\Roaming\npm\node_modules\opencode-ai\bin\opencode.exe`.
- Scoop `opencode` actualizado de 1.18.10 → 1.18.14 (ya no queda ninguna instalación con la versión bugueada).
- El launcher se actualizó para quitar el fallback al binario eliminado y usar el path directo de scoop.

### 7.3 Skills duplicadas — RESUELTO

- Las 15 skills de Anthropic duplicadas en `S:\Proyectos\IstarClaw\.agents\skills\` (mismas que en `~/.config/opencode/skills/`) ya no están presentes; solo queda `archived-skills/` vacío. Desaparece el warning de skills duplicadas en logs.

### 7.4 Health check del CLI — RESUELTO (era frágil y se colgaba)

- **Problema real encontrado**: el health check usaba `opencode run -m z-ai/glm-5.2 ping`, que requiere tool calls y una respuesta del LLM. GLM-5.2 tarda **~55s** por llamada (razonamiento xhigh) y el proceso podía colgarse indefinidamente. Además, los modelos flash (qwen3.5-flash, step-3.7-flash, gemini-3.5-flash-lite, nemotron-3-super) **fallan con tool calls vía OmniRoute** ("Unexpected server error").
- **Solución**: el health check del CLI ahora usa `opencode --version` (instantáneo, sin red). La conectividad con el LLM se valida con el health HTTP de OmniRoute, que ya cubría el launcher.
- Aplicado tanto en `IstarClaw-Launcher.ps1` como en `reiniciar-opencode.ps1`.

### 7.5 Error del launcher al reiniciar OpenCode web — RESUELTO

- **Problema**: `Restart-OpenCodeWebService` devolvía `System.Object[]` en vez de un hashtable, porque `Stop-OpenCodeWebService` generaba output adicional que se mezclaba con el resultado.
- **Solución**: se agregó `[void](Stop-OpenCodeWebService)` para suprimir el output extra.
- Ahora `-RestartWeb` muestra el resultado limpio sin error de transformación.

### 7.6 Sidebar vacío en web UI — WORKAROUND CONFIRMADO

- Aunque la API devuelve sesiones correctamente, el frontend puede mostrar "Aún no hay nada" en la página principal.
- Workaround: clic en icono de servidor → proyecto en "Recent projects".
- No se pierden datos; la DB y la API siguen respondiendo correctamente.

### 7.7 Selector de modelos oculta modelos del catálogo — FILTRO `visible()` (issue #28484)

- **Síntoma**: el picker de modelos (Ajustes → Servidor → Modelos y selector de sesión) solo mostraba 7 de los 16 modelos `:free` de OpenRouter, aunque la whitelist los tenía todos.
- **Causa raíz**: `packages/app/src/context/models.tsx` — `visible()` oculta silenciosamente todo modelo con `release_date` válida que NO sea "latest in family within 6 months" (models.dev) y que no esté marcado `show`. Los 7 visibles eran los "latest": Laguna S/XS, Gemma 4 31B, Liquid LFM, Nemotron 3.5 Lightning, North Mini Code, Lyria 3 Clip.
- **No hay config/env para desactivarlo** (feature request #28484 abierta; docs oficiales confirman).
- **Persistencia**: SOLO en `localStorage` del navegador (key `opencode.global.dat:model` → `user[]` con `visibility: "show"|"hide"`). **NO** en la DB `opencode.db` (no hay tabla de storage; `account_state` 0 filas; los eventos con "visibility" son solo tool-calls de sesiones). No hay endpoint REST de storage (todo `/storage*` devuelve HTML SPA).
- **Por qué "reinicié y sigue igual"**: el cambio vía Playwright fue en el localStorage del navegador headless de Playwright, no en el Chrome del usuario (localStorage aislado por navegador).
- **Workaround (navegador del usuario)**: script en Consola F12 que setea `visibility:"show"` en los modelos ocultos y `location.reload()`. Funciona. Alternativa: activar switches en Ajustes → Servidor → Modelos.
- **Detalle Playwright**: los clicks directos a switches fallan (div `[data-slot="switch-control"]` intercepta pointer events) → usar `control.click()` vía `page.evaluate`.

## Errores observados y eventos presenciados

- **OpenCode web no sobrevivía al arranque**: en intentos previos, el proceso se cerraba solo tras iniciar en puerto `4097`, sin logs de error fatal visibles.
- **Variable `OPENCODE_BIN_PATH` apuntando al binario incorrecto**: estaba seteada a `opencode-windows-x64`, que al ejecutarse devolvía código de salida `-1073741819` y no iniciaba el servicio.
- **Puerto `4096` ocupado por Kilo**: el launcher intentaba usar `4096` y fallaba porque Kilo ya escuchaba ahí; se agregó detección automática de puerto libre en rango `4097-4120`.
- **Sidebar de sesiones vacío en web UI**: a pesar de que la base de datos tenía datos, el frontend no cargaba las sesiones automáticamente por una condición de carrera SSE.
- **Warnings de skills duplicadas** en logs de OpenCode, sin bloqueo funcional.
- **Múltiples binarios de OpenCode instalados**: coexistían `opencode-ai` y `opencode-windows-x64` en `npm/node_modules`, generando ambigüedad en la resolución del binario.
- **Procesos Node huérfanos** en el sistema, sin relación directa con OmniRoute/OpenCode, que podían ocupar puertos o recursos.
- **OpenCode Desktop no aplica**: no se usó la versión Desktop, solo CLI y web.

Cosas presenciadas y confirmadas:

- **OmniRoute saludable** en `http://127.0.0.1:20128/` con HTTP `200` (PID 10476).
- **CLI de OpenCode operativo** con `opencode/nvidia/nemotron-3-ultra-550b-a55b:free` (OpenRouter :free) y `openrouter/z-ai/glm-5.2` (OmniRoute).
- **Base de datos intacta** en `C:\Users\isral\.local\share\opencode\opencode.db` con sesiones, mensajes y partes.
- **OpenCode web arrancando correctamente** desde `S:\Proyectos\IstarClaw` en puerto `3150`.
- **Logs de OpenCode sin errores fatales**; solo warnings esperados como `OPENCODE_SERVER_PASSWORD` sin setear.
- **Cambio de binario funcionando**: al usar `opencode-ai`, el CLI y web arrancan de forma estable.

## Diagnóstico definitivo: puerto 4096 bloqueado por entrada TCP zombie en Windows

Se intentó liberar el puerto 4096 para usarlo como puerto fijo de OpenCode web. Resultado:

- **PID 17280 no existe** como proceso (`Get-Process`, `tasklist`, `Get-CimInstance` devuelven vacío).
- **netstat / Get-NetTCPConnection siguen mostrando PID 17280** en 4096, con 1 `LISTEN`, 1 `ESTABLISHED` y 22 `CLOSE_WAIT`.
- No hay procesos `opencode`, `electron`, `node` ni `bun` responsables; los procesos Node vivos son MCPs/Kilo/Amazon Q/Playwright.
- `taskkill /F /T /PID 17280` falla porque el PID ya no existe.
- `netsh int ipv4 reset` se ejecutó, pero **requiere Administrador + reinicio** para aplicar; no libera el puerto en caliente.

Conclusión: el kernel de Windows mantiene una **entrada TCP zombie** en 4096. No se puede matar ni reemplazar sin reiniciar.

Decisión:

- Mantener **3150 como puerto fijo** de OpenCode web.
- No volver a intentar usar 4096 como puerto de OpenCode web en esta sesión.
- Si se requiere volver a 4096, hacerlo solo después de reiniciar Windows.

**Actualización 2026-08-08**: el puerto 4096 ahora lo ocupa **Kilo** (PID 15136, proceso real). La entrada zombie fue reemplazada tras el reinicio; 4096 queda reservado para Kilo y no debe usarse para OpenCode web.

**Actualización 2026-08-12 — RIESGO: `/instance/dispose` sobre la sesión activa corta el agente**:

- **Contexto**: se disparó `POST /instance/dispose` manualmente (curl) sobre el server web de opencode que aloja la sesión del agente. El server sobrevivió (PID intacto, MCP 6/6 conectados) pero el riesgo es real.
- **Documentación oficial** (anomalyco/opencode `server.ts`/`instance.ts`): `POST /instance/dispose` → `Instance.dispose()` → *"Clean up and dispose the current OpenCode instance, releasing all resources"*. El teardown se programa tras enviar la respuesta, pero **CIERRA LA INSTANCIA ACTUAL**. Si esa instancia es la del agente, lo corta.
- **`/config/reload` NO existe en 1.18.15** (PR #9871/#12101/#13409 posteriores o no mergeados): `POST /config/reload` devuelve HTML del SPA (Content-Type text/html), no JSON de API. No hay endpoint de reload nativo en esta versión.
- **Regla**: nunca disparar `curl POST /instance/dispose` sobre el server que corre tu propia sesión. El launcher lo protege con `Test-WebServerIsCurrentSession` (`self_session`). Para aplicar cambios de `opencode.json`, reiniciar opencode web **desde fuera** (launcher `-RestartWeb` en terminal propia, o reboot) — los cambios en disco se aplican al próximo arranque.
- **Fix aplicado 2026-08-12**: `opencode.json` actualizado con acceso total al filesystem (tools `filesystem_write_file`/`filesystem_edit`/`filesystem_create_directory` = true), plugin `opencode-subagent-statusline` removido (no instalado), rules muertos (`serena_serena_*`, `context7_context7_*`) removidos. Se aplican al reinicio.

**Actualización 2026-08-12 — ghost LISTEN al reiniciar opencode web (3150)**:

- **Síntoma reportado**: `-RestartWeb` nunca terminaba de iniciar tras matar el proceso web; el puerto 3150 quedaba zombie y el health check de 30s fallaba. Reiniciar Windows lo resolvía.
- **Causa raíz**: opencode web (Bun) **no tiene signal handlers en Windows** (issue anomalyco/opencode #9859). `Stop-Process -Force` mata el proceso pero el socket LISTEN queda como **ghost** (PID inexistente) en 3150; Bun no puede rebindearlo (`EADDRINUSE`) y el proceso muere al instante.
- **Bug en el launcher (corregido 2026-08-12)**: `Test-PortListening` y `Test-PortListeningEx` ignoraban sockets con PID inexistente (`if (-not $proc) { continue }`) y los reportaban como **libres**. El launcher saltaba la limpieza e intentaba bindear el puerto ghost → timeout.
- **Fix aplicado**: ambas funciones ahora reportan los zombies como **ocupados** (`Zombie = $true`), `Start-OpenCodeWebService` detecta el ghost explícitamente, `Stop-OpenCodeWebService` avisa de zombies residuales (`Get-ZombiePorts`) y el restart salta automáticamente al siguiente puerto libre del rango 3150-3160 actualizando Caddy.
- **Límite conocido**: `SetTcpEntry` (`-KillPortZombie`) **no limpia LISTEN ghosts** — solo CLOSE_WAIT/FIN_WAIT (error 317 en LISTEN; claude-mem #1023). El ghost de 3150 solo desaparece con reboot. Fix real upstream: PR anomalyco/opencode #9866 (`reusePort: true` en `Bun.serve()`, no publicado aún). Mientras tanto, el launcher usa puerto alternativo sin colgarse.

## Configuración optimizada — modelo principal y small_model

- `model` y `small_model` = `opencode/deepseek-v4-flash-free` (OpenCode Zen, 1M ctx, razonamiento) — DeepSeek V4 Flash como modelo principal.
- `openrouter` queda como fallback/catálogo: 16 modelos `:free` (Nemotron Ultra/Super/Nano, Gemma 4, GPT-OSS 20B, etc.).
- GLM-5.2 (`nvidia/z-ai/glm-5.2`) queda disponible vía OmniRoute para tareas supremas (reasoning xhigh, ~35s).

## Procesos node huérfanos — clasificados, sin acción destructiva

- **17 procesos node.exe** en el sistema; solo **1 tiene puertos en escucha** (PID 2720 = OmniRoute, puertos 20128-20132 + internos).
- Los otros 16 no ocupan puertos de OmniRoute/OpenCode — pertenecen a VS Code, Kilo y Amazon Q (legítimos). **No se matan** para no romper otros servicios.

## Integración de configuración original — COMPLETADA

### Cambios realizados

1. **Configuración fusionada**:
   - Se combinó `opencode.json` actual con `opencode.json.bak`.
   - Se eliminaron plugins rotos (`opencode-gitlab-auth`, `opencode-subagent-statusline`) y clave inválida `subagent_depth`.
   - Se preservaron `server.port: 3150` y los MCP ya probados.
   - Se agregaron ~20 MCP servers originales.
   - Se restauraron `subagent_depth: 2` y `tool_output: {max_lines: 5000, max_bytes: 200000}`.
   - **2026-08-08 (limpieza final)**: los ~17 servers rotos se eliminaron; quedan **6 verificados** con handshake JSON-RPC (chroma-mcp, context7, filesystem, memory, sequential-thinking, playwright). Backup: `opencode.json.bak-27mcp-2026-08-08`.

2. **Base de datos traspasada**:
   - Se reemplazó `opencode.db` por `opencode.db.bak-4096to3150`.
   - Se limpiaron `opencode.db-wal` y `opencode.db-shm`.
   - Tamaño final: 87.9 MB.
   - Sesiones recuperadas: visibles en API `/session`.

3. **Verificación**:
   - OpenCode web reiniciado en `http://opencode.localhost/`.
   - API de sesiones responde con sesiones completas.
   - Configuración aplicada sin errores de parseo.
   - Launcher funcional sin errores de visualización.

## Hallazgos nuevos — 2026-08-08

### Proveedores separados en opencode.json

- **`openrouter`**: solo modelos `:free`. GLM no está disponible en OpenRouter.
- **`nvidia`**: OmniRoute local con GLM, DeepSeek, Grok, Claude, MiniMax, Llama 4, Qwen, etc.
- IDs OmniRoute son **bare** (`z-ai/glm-5.2`, `auto/...`) — NUNCA prefijar con `openrouter/` ni `nvidia/` (400/404, verificado 2026-08-13).

### Verificación real de modelos

| Modelo | Provider | Estado |
|--------|----------|--------|
| `openrouter/nvidia/nemotron-3-ultra-550b-a55b:free` | OpenRouter :free | ✅ OK |
| `openrouter/z-ai/glm-5.2` | OmniRoute (NVIDIA NIM) | ✅ OK |
| `auto/best-chat` | OmniRoute alias | ⚠️ Falló (bug OpenCode) |
| `auto/glm` | OmniRoute alias | ⚠️ Falló (`database is locked`) |

### Tool calls con GLM

- Tool calls reales con GLM-5.2 vía OmniRoute fallan con `Unexpected server error` (bug upstream de OpenCode).
- Workaround: usar modelos OpenRouter :free para tool calls, o usar GLM solo para chat.

## Referencias

- `docs/opencode/architecture.md` — componentes.
- `docs/opencode/launcher.md` — comandos y recuperación.
- `docs/opencode/opencode-web.md` — configuración de OpenCode.
- `docs/opencode/omniroute.md` — backend y estado.
- `docs/opencode/database.md` — datos y backups.
- `docs/opencode/proxy-solution.md` — solución permanente.
- `docs/opencode/setup-permanente.md` — auto-inicio.
- `docs/opencode/state.md` — estado actual.

### 7.8 Shell hang en Windows (detached child) - ANALISIS 2026-08-26

**Problema:** el tool `bash` de opencode se queda `running` para siempre cuando el comando genera un hijo detached que hereda stdio (dev servers, playwright, `start /b`, gradle). Reportes upstream: #24731, #24784, #20902, #29822, #25038, #28697, #25938.

**Causa raiz (confirmada en PR #29831, Hona):** el spawner `cross-spawn` de opencode resolvía la finalización SOLO en el evento `close` (que dispara cuando TODOS los stdio cierran). Un hijo detached mantiene el pipe abierto -> `close` nunca dispara aunque el proceso principal ya terminó. NO es un bug de Bun ni del shell: es lógica de manejo de eventos en `packages/core/src/cross-spawn-spawner.ts` de opencode.

**Fix del PR #29831 (13 commits):**
- Resolver en el primero de `exit`/`close` (exit vuelve cuando el proceso principal muere; close se mantiene como backstop para el path ENOENT).
- Drenar output buffer post-exit con idle watcher acotado (100ms -> 1s bound) para no truncar output lento.
- Kill escalation para hijos atascados + bound post-SIGKILL.

**Estado del fix (verificado web 2026-08-26):**
- PR #29831: ABIERTO desde 29-may-2026, SIN merge a dev (comunidad presionando, confirmaciones de que funciona en Windows).
- Última release oficial: v1.18.23 (25-ago-2026). Changelog 1.18.15-1.18.23: CERO mención del fix de shell hang.
- Build local instalado: `1.18.14-pr29831.2` (canal prod, stamp del script comunitario `update-opencode.ps1` de asdasd070511 que rebasa dev + porta el PR con git merge-file 3-way).

**Conclusiones:**
1. La versión oficial (1.18.23) NO resuelve el hang. El build especial SÍ (vías: resolver-on-exit + drain acotado + kill escalation).
2. Bun 1.4 NO resuelve nada del hang: es bug de lógica de eventos en código de opencode, no del runtime. Bun solo compila/ejecuta; el fix tiene que estar en el código del spawner.
3. Trade-off del build especial: base 1.18.14 (9 patch versions atrás de 1.18.23) con el fix de hang. El script comunitario permite rebasar: actualizar repo a dev, re-portar el PR y recompilar (requiere git, bun, pwsh7; CLI opcional npm shim).
4. Mientras tanto, el protocolo del sistema (timeout explicito en todo bash >30s, no `&` sin disown, Start-Job con redirect de archivos) sigue siendo la defensa en profundidad.

**Próximos pasos sugeridos:** cuando #29831 se mergee a una release oficial, volver a opencode oficial (scoop/npm). Verificar con: `opencode --version` y grep del changelog. Alternativa: recompilar con el script comunitario para tener 1.18.23 + fix.

### 7.5 Sesiones vacías al reiniciar en 2.x — RESUELTO 2026-11-17/18

- Síntoma: tras reiniciar OpenCode la lista de sesiones aparecía vacía, aunque `session_v2` tenía 308 filas y `session_message` unos 33k mensajes. No se perdió ninguna sesión.
- Causa: 76 filas entre `session_v2` y `session` guardaban reglas de permisos en formato antiguo `{permission,pattern,action}`. El schema `Session.Info` de 2.x exige `{action,resource,effect}`; `SessionStore.list` lanzaba `Schema validation failed ... MissingKey resource` y `GET /api/session` respondía 500.
- Fix: migración de las reglas viejas dentro de una transacción `BEGIN IMMEDIATE` (76 filas en IsraLT, 63 en IsraPC). Quedan 0 reglas inválidas. Backups de las filas afectadas: `C:\Users\isral\AppData\Local\Temp\opencode\perm_backup_20261117-100846.json` y `C:\Users\Isra\AppData\Local\Temp\opencode\perm_backup_20261118*.json`.
- Verificación: `opencode session list` vuelve a listar sesiones en ambas máquinas.
- Prevención: escribir siempre permisos con `resource` (no `pattern`) y no restaurar copias antiguas de `opencode.db` encima de la DB viva: las copias disponibles solo contenían sesiones ya borradas intencionalmente en agosto.
- Alineación 2026-11-18: IsraPC tenía `opencode-ai` 1.18.31; se instaló `@opencode/cli` 2.0.27 para que la config v2 (MCP, agentes, proveedores) se interprete igual en ambos equipos. Los shims v1 se conservan como `opencode*.bak-v1`. La app de escritorio 2.3.2 usa su propio CLI embebido y se reinició para recargar la config.
