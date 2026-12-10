---
name: debug-loop
description: "Workflow para investigar y resolver bugs complejos de forma sistematica. Usar cuando un bug no es obvious, requiere reproduccion, aislamiento de causa raiz o biseccion de commits. Define el ciclo reproducir-aislar-hipotesis-verificar-fix-regression."
license: MIT
---

# Debug Loop Workflow

Skill para investigar bugs complejos de forma sistematica. No es para typos o null-checks obvious — esos se arreglan directo.

## Cuando usar

- Bug no reproducible a primera vista.
- Stack trace confuso o con multiples capas.
- Race condition o bug intermitente.
- Bug aparecido despues de un merge/upgrade sin causa clara.
- Comportamiento diferente entre dev y prod.

## El loop

```
1. REPRODUCIR  →  caso reproducible minimal
2. AISLAR      →  reducir scope, encontrar linea exacta
3. HIPOTESIS    →  2-3 causas posibles, ordenadas por probabilidad
4. VERIFICAR    →  experimento por hipotesis (log/breakpoint/test)
5. FIX          →  cambio minimo
6. REGRESSION   →  test que cubre el caso
7. RE-EJECUTAR  →  confirmar verde
```

Max 3 iteraciones del loop. Si despues de 3 hipotesis no hay causa raiz, escala al primario con lo aprendido.

## Tecnicas

### Biseccion de commits
Si el bug aparecio recientemente y no sabes en que commit:
```
git bisect start
git bisect bad          # commit actual con bug
git bisect good <hash>  # ultimo commit conocido bueno
# git te guia, prueba en cada commit y marca good/bad
git bisect reset
```

### Logs estrategicos
Anade logs temporales en puntos clave del flujo. NO prints random — ponlos en:
- Entry/exit de funciones sospechosas.
- Antes/despues de operaciones async.
- En branches de error (catch blocks).
- En loops, para ver iteraciones.
**Borra los logs temporales antes de terminar.**

### Stack trace analysis
1. Lee el stack trace COMPLETO, no solo la primera linea.
2. Identifica `archivo:linea` del crash.
3. Sube por el call stack: quien llama a esa funcion? Con que args?
4. El bug suele estar en el caller (args invalidos), no en el callee.

### Minimal repro
Reduce el input/config al minimo que reproduzca el bug:
- Si falla con un dataset grande, reduce a 1-2 items.
- Si falla con config compleja, reduce a defaults.
- Si falla en prod pero no en dev, compara envs/configs.

### Diff con estado bueno
- `git stash` + test → si funciona, el bug esta en tus cambios.
- Compara con un commit/tag conocido bueno: `git diff <good>..HEAD -- path/to/file`.

## Anti-patrones

- **"Cambiar cosas al azar a ver si se arregla"** → no. Formula hipotesis primero.
- **"Arreglar el sintoma no la causa"** → si haces un catch para ignorar el error, estas tapando la causa. Investigala.
- **"No anadir test de regression"** → si arreglaste un bug y no anades test, volvera.
- **"Commitear logs temporales"** → borralos siempre antes de commit.

## Output esperado

### Causa raiz
(1-3 lineas, el "por que" real)

### Fix
(archivo:linea + cambio)

### Test de regression
(archivo + nombre del test)

### Verificacion
(tests pasando)

### Hipotesis descartadas
(para que no se repitan)
