# Base de datos OpenCode

Fuente canónica: `docs/index.md`

## Ruta

`C:\Users\isral\.local\share\opencode\opencode.db`

## Contenido

| Dato | Cantidad |
|------|----------|
| Sesiones visibles en API | 7 |
| Tamaño | 88.4 MB |

## Migración realizada

- Se reemplazó `opencode.db` por el backup completo `opencode.db.bak-4096to3150`.
- Se limpiaron `opencode.db-wal` y `opencode.db-shm` para forzar un checkpoint limpio.
- Tamaño final tras la migración: 87.9 MB.
- Sesiones recuperadas en la migración: 39 visibles en API `/session` (el conteo actual por proyecto es menor).

## Backups

- `C:\Users\isral\.local\share\opencode\opencode.db.bak-4096to3150` — backup original antes de la migración.
- `C:\Users\isral\.local\share\opencode\backup\` — backups automáticos creados por el launcher antes de recuperaciones.
- `C:\Users\isral\AppData\Local\Temp\kilo\opencode-recovery\` — directorio de recuperación exportada.
- `index.html` — visor offline como fallback confiable.

## Estado actual

- Tamaño: 88.4 MB (92,712,960 bytes).
- Última escritura: 2026-08-08.
- Integridad: intacta, sin corrupción detectada.
- API `/session`: responde.

## Notas

- No se elimina ni se modifica la DB en operaciones normales del launcher.
- El launcher crea backups automáticos antes de operaciones de recuperación.
- Para exportar sesiones, usar `C:\Users\isral\Desktop\IstarClaw-Launcher.ps1 -BackupDb` o `.\IstarClaw-Launcher.ps1 -DbStats`.

## Referencias

- `docs/opencode/architecture.md` — componentes.
- `docs/opencode/launcher.md` — comandos y recuperación.
- `docs/opencode/opencode-web.md` — UI y sesiones.
- `docs/opencode/proxy-solution.md` — dominio fijo y proxy.
- `docs/opencode/setup-permanente.md` — auto-inicio y verificación.
- `docs/opencode/state.md` — estado actual.
- `docs/opencode/diagnostics.md` — errores observados.
