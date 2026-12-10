---
name: memory-maintenance
description: "Workflow para mantener el sistema de memoria persistente. Usar cuando la memoria crezca desordenada, haya entradas obsoletas, o se necesite archivar. Define reglas de archivo, poda y consolidacion. No usar para tareas de codigo."
license: MIT
---

# Memory Maintenance Workflow

Skill para mantener el sistema de 6 archivos de memoria limpio y util.

## Cuando usar

- Un archivo de memoria supera 50 lineas.
- Hay entradas obsoletas (decisiones revertidas, fallos ya no reproducibles).
- Se necesita consolidar entradas duplicadas.
- Al iniciar una sesion nueva, para revisar memoria stale.

## Estructura de memoria

```
memory/
  user_preferences.md    # Preferencias durables del usuario
  project_profile.md     # Stack y estructura del proyecto actual
  decisions_log.md       # Decisiones tecnicas significativas
  failures_log.md        # Fallos reproducibles con fix
  conventions.md         # Patrones verificados en codebases
  skill_usage_stats.md   # Tracking de uso de skills
  archived/              # Entradas archivadas (no borradas)
```

## Reglas de mantenimiento

### Archivado
- Mover entradas >90 dias a `memory/archived/YYYY-MM/`.
- Nunca borrar memoria — siempre archivar.
- Mantener el archivo original con un puntero: `> Archived: ver memory/archived/2026-08/`

### Poda
- Eliminar entradas duplicadas (mismo decision/fallo registrado 2 veces).
- Eliminar entradas que referencian archivos/paths que ya no existen.
- Consolidar entradas relacionadas en una sola con mas contexto.

### Consolidacion
- Si `decisions_log.md` tiene 5+ entradas sobre el mismo tema, consolidar en una.
- Si `failures_log.md` tiene 3+ entradas del mismo fallo, consolidar y marcar patron.

### Validacion
- Verificar que los paths referenciados existen.
- Verificar que las decisiones siguen vigentes (no fueron revertidas).
- Verificar que las convenciones siguen aplicando (el codebase no cambio).

## Anti-patrones

- NO borrar memoria sin archivar.
- NO archivar entradas recientes (<30 dias) salvo que sean erroneas.
- NO consolidar entradas que, aunque relacionadas, tienen contexto diferente.
- NO mantener memoria que referencie secrets/keys/creds.
