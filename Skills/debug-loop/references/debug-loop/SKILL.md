---
name: debug-loop
description: "Workflow para investigar y resolver bugs complejos de forma sistematica. Usar cuando un bug no es obvious, requiere reproduccion, aislamiento de causa raiz o biseccion de commits. Define el ciclo reproducir-aislar-hipotesis-verificar-fix-regression."
license: MIT
---

# Debug Loop Workflow

Skill para investigar bugs complejos de forma sistematica. No es para typos o null-checks obvious: esos van por el fast lane (quick-fix).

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
3. HIPOTESIS   →  2-3 causas posibles, ordenadas por probabilidad
4. VERIFICAR   →  experimento por hipotesis (log/breakpoint/test)
5. FIX         →  cambio minimo
6. REGRESSION  →  test que cubre el caso
7. RE-EJECUTAR →  confirmar verde
```

Max 3 iteraciones del loop. Si despues de 3 hipotesis no hay causa raiz, escala al primario con lo aprendido (ver "Cuando parar y escalar").

## 1. Reproducir primero

Un bug sin repro es una opinion. Antes de tocar codigo:

- **Comando exacto que falla**, con su salida roja completa. Si el test ya estaba en verde, no reproduce nada: revisa el filtro, el archivo, el entorno.
- **Reduce el caso**: input minimo, config minima, un solo test. Si falla con un dataset grande, baja a 1-2 items (o aplica biseccion de datos, mas abajo).
- **Fija el entorno**: version, OS, env vars, seed, datos. Anotalo junto al repro.
- **Intermitente**: un repro no es una corrida sino una tasa (ej. 2/100). Corre en loop, guarda seed y log de cada corrida fallida, y no cambies condiciones mientras investigas: puedes esconder el bug (heisenbug).
- **Dev vs prod**: compara entorno, config, versiones y datos antes de hipotetizar.

## 2. Aislar

Reduce la superficie hasta que el fallo quede en la rebanada mas pequena:

- Comenta o desactiva mitades del sistema hasta ver que lado mantiene el fallo.
- Biseca el input (mitad del dataset, mitad de la config).
- Biseca commits (seccion 5) si aparecio despues de un cambio.
- Instrumenta solo fronteras: entrada/salida de funciones sospechosas, antes/despues de async, catch blocks, iteraciones de loops.

## 3. Hipotesis: una a la vez, en un log escrito

Manten un log corto por bug. Cada entrada:

| Campo | Ejemplo |
|---|---|
| Hipotesis | "El total se redondea dos veces antes de guardarse" |
| Prediccion | "Si imprimo el total antes de aplicar impuesto, ya viene redondeado" |
| Sonda | breakpoint en la linea 122, `p total` |
| Resultado | total = 42.505 (no redondeado) |
| Conclusion | Rechazada: la causa esta mas arriba |

Reglas:

- Una hipotesis viva a la vez. No apiles un segundo fix sobre uno sin confirmar.
- Cada hipotesis debe ser falsable: enuncia que evidencia la mataria.
- Las descartadas se quedan en el log: evitan repetirlas.
- Si no se puede probar con una sonda barata, divide la hipotesis.
- El log es tambien el handoff: si escalas, se entrega completo.

## 4. Recolectar evidencia por stack

### Python (pdb)

```powershell
# post-mortem: entra a pdb en la excepcion, sin re-ejecutar a mano
python -m pdb -c continue script.py
# pytest: pdb en el primer fallo
pytest -x --pdb tests/test_x.py
```

Dentro del codigo y del debugger:

```
breakpoint()                  # se detiene en esa linea
b archivo.py:120              # breakpoint puntual
b archivo.py:120, total > 0   # condicional: solo cuando importa
p total                       # inspeccionar (pp para pretty)
w                             # stack completo
u / d                         # subir / bajar frames
```

### Node / JS

```powershell
node --inspect-brk src/index.js   # espera antes de la primera linea
node --test                      # corre el test en rojo
```

- `debugger;` en el codigo; DevTools o el inspector del editor.
- Logpoints y conditional breakpoints en vez de `console.log` temporal.
- Pausa en excepciones: `uncaught` primero, `all` si hace falta.

### Chrome DevTools (frontend)

- Sources: conditional breakpoint, logpoint (no toca el codigo), breakpoints de XHR/fetch y de mutacion DOM.
- Network: throttle, block o resend de un request para reproducir el 500 a demanda.
- Local overrides para probar un fix sin deployar.
- Console: `$0` (elemento inspeccionado), `monitor(fn)` / `debug(fn)` para ver quien llama.

### PowerShell

```powershell
Set-PSDebug -Trace 1                 # traza linea a linea
Wait-Debugger                       # se detiene si hay debugger
Set-PSBreakpoint -Script x.ps1 -Line 42
Set-PSBreakpoint -Variable total -Mode Write
$Error[0] | Format-List * -Force     # error completo con stack
```

### Nativo (gdb / rr)

En Linux, rr graba y repite una ejecucion determinista; el reverse debugging va del sintoma a la causa:

```bash
rr record ./bin --arg
rr replay
# (gdb) dentro del replay:
watch -l obj->field
reverse-continue      # hacia atras hasta el write que corrompio el valor
reverse-step
reverse-next
```

En Windows, WinDbg/cdb con Time Travel Debugging (TTD) cumple el mismo rol.

### Logs y sistemas distribuidos

- Log estructurado (JSON) con campos estables: timestamp UTC, level, service, env, trace_id/span_id, mensaje constante y variables en campos, no interpoladas en el texto.
- Correlation id generado en el borde, devuelto al cliente y propagado por HTTP (`X-Request-ID` o `traceparent`), colas (metadata del mensaje) y jobs en background.
- Investiga buscando un trace id, no grepeando mensajes: un id recupera la historia completa.
- Nunca logees secretos ni datos personales.

## 5. Biseccion: commits y datos

### Biseccion de commits

Si el bug aparecio recientemente y no sabes en que commit:

```bash
git bisect start
git bisect bad            # commit actual con bug
git bisect good <hash>    # ultimo commit conocido bueno
# git te guia: prueba cada commit y marca good/bad
git bisect reset
```

Automatizado cuando hay un test o comando que detecta el fallo:

```bash
git bisect start HEAD v1.0.0
git bisect run pytest tests/test_x.py::test_y
git bisect reset
```

- Exit 0 = good; 1-127 = bad; 125 = skip (no compila, no se puede probar). Marca skip, no bad.
- Antes de confiar en el primer commit malo, mira el diff entero y entiende el cambio.
- Si el repo es ruidoso, combina con `git stash` + test para separar tus cambios del commit.

### Biseccion de datos (delta debugging)

Misma idea aplicada al input, la config o el entorno:

- Falla con N items: prueba con N/2. Si falla, sigue con la mitad; si pasa, el fallo necesita ambos lados y pruebas complementos (ddmin).
- Config: enumera las diferencias entre el entorno bueno y el malo y copia una a la vez desde el bueno al malo (isolating).
- Cada paso necesita un test automatico que diga pasa/falla; sin eso la biseccion es adivinar.

## 6. Causa raiz vs sintoma

Zeller separa *infeccion* de *defecto*: un valor malo infecta el estado y se propaga; el defecto es donde nacio. Recorre el valor hacia atras: quien produjo este valor? quien se lo paso? Para cuando el valor anterior era correcto.

- Sintoma: el crash, el 500, el test rojo.
- Causa raiz: el primer punto donde el estado se vuelve incorrecto.
- Confirma con un toggle: toca la causa y el bug se apaga; revierte y vuelve.
- Si el fix es un try/catch que ignora, un retry, un clamp o un `?? default`, es sintoma: sigue investigando.

## 7. Fix + test de regresion

- Cambio minimo en la causa. Sin refactors "de paso".
- Test que falla con el fix revertido y pasa con el fix: verificalo en ambos sentidos.
- El test entra por el mismo camino que el bug (CLI, handler, parser), no llamando la funcion con args que ningun caller produce.
- Re-corre la suite afectada completa.
- Borra logs y breakpoints temporales antes de terminar.

## Cuando parar y escalar

- 3 hipotesis rechazadas o 3 fixes fallidos: cambia de estrategia (delega, replantea, representa el problema de otra forma). No insistas con la variante 4 de la misma idea.
- Cada fix destapa un problema nuevo en otro sitio: huele a arquitectura. Para y plantéalo antes de tocar mas.
- Escala cuando: no reproduces en la sesion, necesitas datos o acceso de produccion, sospechas perdida de datos o seguridad, o el bug vive en una dependencia externa.
- Al escalar entrega: repro, log de hipotesis, evidencia recolectada y lo ya descartado. Nunca "deberia funcionar".

## Anti-patrones

- **"Cambiar cosas al azar a ver si se arregla"** → no. Formula hipotesis primero.
- **"Arreglar el sintoma no la causa"** → si haces un catch para ignorar el error, estas tapando la causa. Investigala.
- **"No anadir test de regression"** → si arreglaste un bug y no anades test, volvera.
- **"Commitear logs temporales"** → borralos siempre antes de commit.
- **"Es heisenbug, ya no existe"** → cambiaste la observacion, no el bug. Reduce instrumentacion o graba y repite.

## Gotchas: errores de diagnostico clasicos

- Culpar al callee cuando el caller pasa args invalidos.
- Concluir por correlacion: dos eventos juntos no son causa.
- Confundir "no reproduce" con "no existe".
- Asumir que el ultimo commit es el culpable sin bisecar.
- Declarar el test equivocado sin explicar por que.
- Arreglar un caso y no buscar los demas callers del mismo defecto.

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
