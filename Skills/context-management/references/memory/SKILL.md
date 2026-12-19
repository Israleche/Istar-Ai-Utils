---
name: memory-maintenance
description: "Workflow para mantener el sistema de memoria persistente. Usar cuando la memoria crezca desordenada, haya entradas obsoletas, o se necesite archivar. Define reglas de archivo, poda y consolidacion. No usar para tareas de codigo."
license: MIT
---

# Memory Maintenance Workflow

Skill para mantener el sistema de memoria limpio y util.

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

## Tipos de memoria

- De trabajo: el contexto de la tarea actual. No se persiste.
- Episodica: lo que paso y cuando (un fallo, una correccion, una decision puntual).
- Semantica: hechos consolidados ("el usuario prefiere DD/MM/YYYY", "el build necesita X").
- Procedimental: reglas y skills reutilizables.

Consolidar episodios repetidos en una sola entrada semantica (3 correcciones iguales → 1 regla), no anadir duplicados.

## Que nunca se persiste

- Secretos: claves, tokens, credenciales, cookies, PII.
- Estado transitorio: rama actual, todo abierto, siguiente paso, procesos en marcha.
- Salida cruda de herramientas (logs largos, dumps): guardar el resumen o la ruta.
- Especulacion no verificada: hipotesis sin evidencia reproducible.

## Ciclo de vida de una entrada

- Cada entrada lleva fecha (YYYY-MM-DD) y, si aplica, verificado: YYYY-MM-DD.
- Revalidar al tocar el tema: si el path ya no existe o la decision fue revertida, archivar.
- Una entrada que no cambio ninguna accion en 90 dias es candidata a archivo.

## Reglas de mantenimiento

### Archivado
- Mover entradas >90 dias a la carpeta mensual de archivo (memory/archived/YYYY-MM/).
- Nunca borrar memoria — siempre archivar.
- Mantener el archivo original con un puntero: > Archived: ver memory/archived/2026-08/

### Poda
- Eliminar entradas duplicadas (misma decision/fallo registrado 2 veces).
- Eliminar entradas que referencian archivos/paths que ya no existen.
- Consolidar entradas relacionadas en una sola con mas contexto.

### Consolidacion
- Si decisions_log tiene 5+ entradas sobre el mismo tema, consolidar en una.
- Si failures_log tiene 3+ entradas del mismo fallo, consolidar y marcar patron.

### Validacion
- Verificar que los paths referenciados existen.
- Verificar que las decisiones siguen vigentes (no fueron revertidas).
- Verificar que las convenciones siguen aplicando (el codebase no cambio).

## Anti-patrones

- NO borrar memoria sin archivar.
- NO archivar entradas recientes (<30 dias) salvo que sean erroneas.
- NO consolidar entradas que, aunque relacionadas, tienen contexto diferente.
- NO guardar secretos, estado transitorio ni especulacion (ver arriba).
- NO dejar que la memoria sustituya al todo list para el estado de la tarea.
