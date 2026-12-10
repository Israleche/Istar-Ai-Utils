# Handoff — Parche opencode: sesiones web/cli/desktop compartidas

> **Para pegar en la sesión del desktop de OpenCode.** Estado al 2026-08-28T00:00Z — swap roto reparado, sesiones migradas, queda alinear y verificar hang de tools.

## 1. Contexto

Estábamos trabajando en el PR `29831` (`1.18.14-pr29831.2` / `0.0.0-build-29831-202608280147`) que hace que **web / CLI / desktop compartan la misma DB de sesiones** (`opencode.db` global en `~/.local/share/opencode/`).
El build nightly del PR aísla su DB como `opencode-build-29831.db` → eso ROMPE el objetivo de compartir. El asar del desktop fue swapeado por el build 29831 y dejó de resolver un `node_modules` (`app.asar.unpacked` quedó del original) → crash:

```
Error: Cannot find package '...app.asar\node_modules\...\index.js'
  imported from app.asar\out\main\index.js  (legacyMainResolve)
```

Sesión del parche vive en `opencode-build-29831.db` con título **"Sesiones compartidas opencode error paquete"** (IDs `ses_fb9d...`, `ses_fb9e...`, `ses_fb9e...` en `S:/Proyectos/IstarClaw`). La DB oficial `opencode.db` (761 MB, 103 sesiones) es la que usan web/cli/desktop estables `1.18.23`.

## 2. Qué ya se hizo (automático, no repetir)

- [x] Backup: `opencode-build-29831.db*` + `opencode-build-29831.exe` en `C:\Users\isral\AppData\Local\Temp\opencode\bk-20260827\`
- [x] Restaurado `app.asar.original-1.18.23 → app.asar` (desktop `1.18.23` vuelve a abrir, PID 14556 con ventana `OpenCode`)
- [x] Script de migración listo: `C:\Users\isral\AppData\Local\Temp\opencode\migrate_sessions.py` — migra `session/message/part/todo/event/event_sequence` por `session_id` con `INSERT OR IGNORE` (misma migración 38 en ambas DBs, seguro). **Se interrumpió antes de completar** → re-ejecutar.
- Procesos desktop colgados matados; se preservó el árbol `19180→10816→11440` (host de esta sesión CLI build-29831).

Backups del asar en `scoop/apps/opencode-desktop/1.18.23/resources/`:
`app.asar.patched-29831` (parcheado), `app.asar.original-1.18.23`, `app.asar.replaced`.

## 3. Trabajo pendiente

1. **Migrar sesiones** `opencode-build-29831.db → opencode.db`:
   ```powershell
   python C:\Users\isral\AppData\Local\Temp\opencode\migrate_sessions.py
   # Espera: "sesiones a migrar: 3" + "OK Sesiones compartidas..." con mensajes
   ```
   Si falla por lock, cerrar desktop o usar `PRAGMA busy_timeout` ya incluido.

2. **Alinear CLI a 1.18.23** (usa `opencode.db` como desktop/web):
   ```powershell
   scoop update opencode          # baja 1.18.23, recambia junction `current` (proceso vivo sigue con handle viejo, seguro)
   opencode --version             # debe dar 1.18.23, no build-29831
   ```
   Reiniciar la TUI después. El binario parcheado queda en `bk-*/opencode-build-29831.exe`.

3. **Verificar sesión compartida** (las 3 superficies leen `opencode.db`):
   ```powershell
   python C:\Users\isral\AppData\Local\Temp\opencode\inspect_dbs.py
   # opencode.db debe mostrar entre sus últimas sesiones "Sesiones compartidas opencode error paquete"
   ```

4. **Verificar desktop/web** — abrir desktop (ya vivo) debe listar la sesión migrada en la lista de sesiones. `opencode web` / `opencode serve` con `1.18.23` debe listarla también.

## 4. Hang de tools (web/cli/desktop) — causa y fix

> Reportado: las tools se quedan colgadas (hangout) en las 3 superficies.

Causa raíz confirmada en opencode: shells sin timeout + pipes heredados por hijos en background (`detached:true` + `handle.all` sin EOF) — bugs `sst/opencode` relacionados con `anomalyco/opencode#30816`, `#20902`, `#29294`, `#32504`. En Windows: dev servers / `nohup ... &` heredan el pipe y el agent queda `running` para siempre.

**Fix aplicado por el parche 29831** (verificar que el PR lo incluye; si no, añadir):

- Todo `bash` >30s con `timeout` explícito (default 2 min, builds 5 min) + heartbeat 30s:
  ```powershell
  $sw=[Diagnostics.Stopwatch]::StartNew()
  $hb=Start-Job -ScriptBlock { while($true){ Start-Sleep 30; Write-Host "[HEARTBEAT $(Get-Date -Format HH:mm:ss)] sigue..." } }
  <comando largo con timeout del tool>
  Stop-Job $hb; Remove-Job $hb -Force
  Write-Host "[TIMER] $($sw.ElapsedMilliseconds) ms"
  ```
- Windows: nunca `Start-Process python -NoNewWindow` sin redirect. Usar:
  `Start-Job { python -m http.server 8766 *> log.txt }` o `Start-Process -RedirectStandardOutput out.log -RedirectStandardError err.log`.
- Evitar `nohup ... &` sin `disown`+redirect; si hace falta: `nohup cmd >out.log 2>&1 & disown; sleep 2`.

**Para reproducir/verificar el hang**: pedir a opencode en cualquier superficie que corra un comando largo (>60s) sin timeout — debe quedarse `running` sin heartbeat si el fix no está.

## 5. Prompt para pegar en la sesión del desktop

> Copiar tal cual en OpenCode desktop (sesión nueva o la migrada):

```
Retoma el parche PR 29831 — sesiones web/cli/desktop compartidas.

Estado: desktop 1.18.23 reparado (asar restaurado), backup del build-29831 en C:\Users\isral\AppData\Local\Temp\opencode\bk-20260827\, script de migración en ...\migrate_sessions.py (interrumpido, re-ejecutar).

Tu tarea:
1. Ejecuta `python C:\Users\isral\AppData\Local\Temp\opencode\migrate_sessions.py` y confirma 3 sesiones migradas (incluye "Sesiones compartidas opencode error paquete").
2. `scoop update opencode` → verifica `opencode --version` = 1.18.23.
3. Verifica que la sesión migrada aparece listada en desktop, CLI (`opencode` TUI) y `opencode web` (misma opencode.db). Captura `python ...\inspect_dbs.py` como prueba.
4. Aplica/verifica el fix anti-hang de tools: todo bash >30s con timeout + heartbeat 30s, sin pipes heredados en Windows (Start-Job con redirect). Si el PR no lo trae, parchéalo y prueba con un comando largo que antes se colgaba — debe terminar con [TIMER] y sin hang.

Criterio de done: las 3 superficies listan las mismas sesiones desde opencode.db y ningún tool se queda en running >60s sin heartbeat.
```

## 6. Rollback

- Desktop: `Copy-Item app.asar.patched-29831 app.asar -Force` en `.../1.18.23/resources/`
- CLI: `Copy-Item bk-*/opencode-build-29831.exe scoop/apps/opencode/1.18.14/opencode.exe -Force`
- DB: `DELETE FROM session WHERE id IN ('ses_fb9d127deffe2MK63B5Mjq7oDu','ses_fb9e9b2f2ffew8KHrS47coPcTP','ses_fb9ebddc5ffe0NjB8eBLOkL0E5')` + cascada en `message/part/todo/event` por `session_id`.

## 7. Referencias

- Scoop: `opencode 1.18.14 → 1.18.23 disponible`, `opencode-desktop 1.18.23` (extras). `app.asar` tamaños: original 143844185, parcheado 143687758.
- DB: `~/.local/share/opencode/opencode.db` (oficial) vs `opencode-build-29831.db` (577 KB + WAL 4 MB).
- Proyecto: `9570774e4be63ea8459efd8b4d91d65d5332a34b` = `S:/Proyectos/IstarClaw`.
