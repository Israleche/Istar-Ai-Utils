# Launcher: IstarClaw-Launcher.ps1

Fuente canónica: `docs/index.md`

## Ruta

`C:\Users\isral\Desktop\IstarClaw-Launcher.ps1`

## Modos de uso

| Comando | Acción |
|---------|--------|
| `.\IstarClaw-Launcher.ps1` | Menú interactivo por defecto. |
| `.\IstarClaw-Launcher.ps1 -Interactive` | Menú interactivo explícito. |
| `.\IstarClaw-Launcher.ps1 -Auto` | Modo automático con auto-recuperación y apertura de navegador. |
| `.\IstarClaw-Launcher.ps1 -Status` | Solo estado. |
| `.\IstarClaw-Launcher.ps1 -Verify` | Verificación post-reinicio (Caddy, proxy, puerto, hosts, binario, OmniRoute). |
| `.\IstarClaw-Launcher.ps1 -Logs` | Solo logs. |
| `.\IstarClaw-Launcher.ps1 -Diagnose` | Solo diagnóstico. |

## Características

- Comprueba HTTP en los puertos locales.
- Intenta arrancar OmniRoute si no responde.
- Valida OpenCode primero por CLI (`opencode --version`).
- Si el puerto web preferido está ocupado, busca alternativas en el rango configurado.
- Por defecto **no fuerza login** en OpenCode web.
- Usa logs en `C:\Users\isral\AppData\Local\IstarClaw\service-logs`.
- No elimina la base de datos de OpenCode ni toca `C:\Users\isral\.local\share\opencode\`.
- En modo automático abre el navegador cuando los servicios están listos.
- Inicia Caddy automáticamente antes que OpenCode web.
- Monitoreo automático cada ~30 segundos con hasta 3 reintentos por caída.
- Verificación post-reinicio integrada (`-Verify`) con checks de Caddy, proxy, puerto 3150, hosts, binario y OmniRoute.

## Modo automático (`-Auto`)

1. Inicia Caddy.
2. Inicia OmniRoute con `npm run dev` desde el clon local de `https://github.com/diegosouzapw/OmniRoute`.
3. Inicia OpenCode web con `opencode web --hostname 127.0.0.1 --port 3150` desde `S:\Proyectos\IstarClaw`.
4. Verifica CLI con `opencode --version`.
5. Abre el navegador en `http://opencode.localhost/`.
6. Entra en bucle de monitoreo cada ~30s:
   - Si OmniRoute cae, reintenta hasta 3 veces.
   - Si OpenCode web cae, reintenta hasta 3 veces.
   - Si agota los 3 intentos, sale del modo automático.

## Comandos rápidos

| Comando | Acción |
|---------|--------|
| `.\IstarClaw-Launcher.ps1 -Auto` | Inicia todo y abre navegador |
| `.\IstarClaw-Launcher.ps1 -Status` | Muestra estado actual |
| `.\IstarClaw-Launcher.ps1 -Verify` | Verificación post-reinicio |
| `.\IstarClaw-Launcher.ps1 -Diagnose` | Diagnóstico completo |
| `.\IstarClaw-Launcher.ps1 -RestartWeb` | Reinicia OpenCode web |
| `.\IstarClaw-Launcher.ps1 -RestartOmni` | Reinicia OmniRoute |
| `.\IstarClaw-Launcher.ps1 -Restart` | Reinicia todo |
| `.\IstarClaw-Launcher.ps1 -ReloadConfig` | Recarga config. Intenta `POST /config/reload` si el endpoint existe (PR #9871, versiones futuras); en 1.18.x hace fallback a **reinicio del server web** (stop+start), único mecanismo seguro para aplicar `opencode.json`. Nunca usa `/instance/dispose` (dispone la instancia y puede cortar la sesión). |
| `.\IstarClaw-Launcher.ps1 -ReloadWeb` | Reinicia el server web (stop+start) para aplicar config. Se auto-omite si el server aloja la sesión actual (protección `self_session`). |
| `.\IstarClaw-Launcher.ps1 -KillPortZombie [-Port N]` | Libera socket TCP zombie con SetTcpEntry (elevado, sin reiniciar PC) |
| `.\IstarClaw-Launcher.ps1 -DbStats` | Estadísticas de la base de datos |
| `.\IstarClaw-Launcher.ps1 -ClearWal` | Limpia archivos WAL/SHM |
| `.\IstarClaw-Launcher.ps1 -RecoverDb` | Recupera sesiones de la DB |
| `.\IstarClaw-Launcher.ps1 -BackupDb` | Crea backup de la DB |

## Recuperación ante caídas

### Aplicar cambios de config sin reiniciar (reload nativo)

1. Ejecutar `.\IstarClaw-Launcher.ps1 -ReloadConfig` desde una **terminal propia** (fuera de la web).
2. Detecta automáticamente si el endpoint nativo `POST /config/reload` existe (PR #9871, **no mergeado en 1.18.x** — verificado en 1.18.15: devuelve HTML del SPA, no JSON).
3. Si existe → lo usa (recarga `opencode.json`, MCP, agents, skills sin reiniciar el proceso HTTP).
4. Si no existe (1.18.x) → **fallback automático a reinicio del server web** (`Restart-OpenCodeWebService`: stop+start). Es el único mecanismo seguro para aplicar `opencode.json` en 1.18.15. **Ya no usa `POST /instance/dispose`** (que dispone la instancia y puede cortar la sesión).
5. **⚠️ RIESGO CRÍTICO — NO disparar endpoints sobre la sesión activa**: `POST /instance/dispose` llama `Instance.dispose()` y según la documentación oficial de opencode (`server.ts`/`instance.ts`) *"Clean up and dispose the current OpenCode instance, releasing all resources"* — puede **cerrar la instancia que aloja la sesión actual** y cortar la ejecución del agente. El launcher lo protege con `Test-WebServerIsCurrentSession` (`self_session`): si el server web es la sesión actual, omite el reload. **Nunca ejecutes `curl POST /instance/dispose` manualmente sobre el server que corre tu propia sesión.**
6. Si el server aloja la sesión actual, el launcher lo omite con aviso (`self_session`) — ejecutar desde terminal propia.
7. Verificar: `.\IstarClaw-Launcher.ps1 -Verify`.

### OpenCode web caído

1. Ejecutar `.\IstarClaw-Launcher.ps1 -RestartWeb`.
2. Si el puerto 3150 está ocupado, el launcher detecta el conflicto y busca alternativas.
3. **Sockets zombie (bug opencode web Windows)**: al matar el proceso web con `Stop-Process -Force`, opencode (Bun) no tiene signal handlers en Windows (issue anomalyco/opencode #9859) y deja el socket LISTEN como **ghost** (PID inexistente) en 3150. El launcher detecta estos zombies (`Test-PortListeningEx` con flag `Zombie`), los reporta al parar (`Get-ZombiePorts`) y **salta al siguiente puerto libre del rango al reiniciar** en lugar de intentar bindear un puerto ghost (Bun falla con `EADDRINUSE`).
4. **Nota**: `SetTcpEntry` (`-KillPortZombie`) **no limpia LISTEN ghosts** (solo CLOSE_WAIT/FIN_WAIT; error 317 en LISTEN — claude-mem #1023). El ghost de 3150 solo desaparece con **reboot** o al actualizar opencode cuando el PR #9866 (`reusePort: true` en Bun.serve()) esté publicado. Mientras tanto el launcher usa puerto alternativo y actualiza Caddy automáticamente.
5. Verificar que `opencode.db` no esté corrupta: revisar tamaño y fecha de modificación.
6. Si el sidebar aparece vacío, es un bug conocido de OpenCode web. Workaround: clic en icono de servidor → proyecto en "Recent projects".

### OmniRoute caído

1. Ejecutar `.\IstarClaw-Launcher.ps1 -RestartOmni`.
2. Si el launcher no puede iniciarlo, revisar que el clon local de `https://github.com/diegosouzapw/OmniRoute` exista y que `npm run dev` funcione manualmente.

### OpenCode CLI no responde

1. Verificar que `opencode --version` devuelva `opencode v2.0.27` (debe resolver a `%APPDATA%\npm\node_modules\@opencode\cli\bin\opencode.exe`).
2. Si el comando apunta al paquete legacy 1.x, respaldar `opencode`, `opencode.cmd` y `opencode.ps1` en `%APPDATA%\npm` como `*.bak-v1`, borrarlos y reinstalar con `npm i -g @opencode/cli@2.0.27 --allow-scripts=@opencode/cli` (sin el flag, npm bloquea el postinstall y deja un `opencode.exe` de 229 bytes que no arranca).
3. No apuntar `OPENCODE_BIN_PATH` a `opencode-ai`; el binario vigente es `@opencode/cli`. Si el fallo es de sesiones vacías, ver `diagnostics.md` §7.5 antes de tocar la DB.

## Correcciones aplicadas

- `Restart-OpenCodeWebService` suprime el output de `Stop-OpenCodeWebService` para evitar `System.Object[]` en el resultado.
- `Get-CurrentHealth` usa siempre `http://opencode.localhost/` como URL pública.
- Inicio automático de Caddy integrado en `Start-AllServices`.
- Auto-apertura de navegador endurecida para no saltarse `opencode.localhost`.
- Verificación post-reinicio integrada (`-Verify`) con checks de Caddy, proxy, puerto 3150, hosts, binario y OmniRoute.

## Archivos relacionados

- `C:\Users\isral\Desktop\IstarClaw-Launcher.settings.json` — configuración persistente del launcher.
- `C:\Users\isral\AppData\Local\IstarClaw\service-logs\` — logs de servicios.
- `C:\Users\isral\AppData\Roaming\Caddy\Caddyfile` — configuración del proxy.
- `C:\Users\isral\Desktop\verify-opencode-after-reboot.ps1` — wrapper del launcher para verificación.

## Referencias

- `docs/opencode/architecture.md` — componentes y alcance.
- `docs/opencode/opencode-web.md` — configuración de OpenCode web.
- `docs/opencode/proxy-solution.md` — URL pública y dominio fijo.
- `docs/opencode/setup-permanente.md` — auto-inicio y verificación.
- `docs/opencode/state.md` — estado actual.
