---
name: prompt-engineering
description: "Diseña y revisa los prompts que un agente escribe para otros modelos, subagentes o tools: anatomía, delimitadores, contrato de salida, ejemplos, presupuesto de contexto, descomposición y autocorrección. Úsala cuando delegues a un subagente, redactes un system prompt o la descripción de una tool, encadenes prompts o conviertas una instrucción vaga en una ejecutable. No para crear o evaluar skills (skill-authoring), delegar trabajo a un CLI de coding (cli-delegation) ni stress-testear una decisión con varios modelos (decision-support)."
license: MIT
---

# Prompt engineering

Prompts que el agente escribe para **otros** modelos, subagentes o tools: system prompts, templates de comandos, descripciones de tools, handoffs. No aplica a la conversación normal con el usuario.

## Regla base

El prompt es código que corre en otro modelo: cada token compite por su atención. Escribe el conjunto mínimo de tokens de alta señal que maximiza la probabilidad del resultado esperado, y verifícalo con casos reales, no con intuición.

## Anatomía de un prompt de agente

Orden recomendado. Los datos largos van arriba; la pregunta y las instrucciones, al final.

1. **Rol** — una frase: quién es y para qué. `Eres un revisor de seguridad de código.` Evita "experto mundial que nunca se equivoca": los roles exagerados limitan más de lo que ayudan.
2. **Contexto** — qué pasó antes, quién leerá el output, por qué importa. El *por qué* deja que el modelo generalice a casos que no enumeraste: "se leerá en voz alta por TTS, así que evita los puntos suspensivos" > "NUNCA uses puntos suspensivos".
3. **Tarea** — verbo directo y alcance: qué hacer, sobre qué input, hasta dónde.
4. **Restricciones** — en orden de prioridad; las primeras pesan más.
5. **Contrato de salida** — formato exacto, schema o plantilla; qué hacer con campos ausentes o errores.
6. **Ejemplos** — solo si el formato o el criterio es más fácil de mostrar que de describir.
7. **Criterios de parada** — cuándo está terminado y qué hacer si no se puede.

Plantilla mínima:

```markdown
# Rol
Una frase.

# Contexto
Quién leerá esto, qué pasó antes, por qué importa.

# Tarea
Verbo directo + alcance.

# Restricciones
- <la más importante primero>

# Contrato de salida
<formato exacto, schema o plantilla>

# Criterios de parada
<cuándo terminar; qué hacer si falta información>
```

## Claridad y especificidad

- Verbo directo, sin preámbulos: "Escribe", "Analiza", "Devuelve".
- Test del colega: muéstrale el prompt a alguien sin contexto. Si se confunde siguiéndolo, el modelo también.
- Límites concretos, no adjetivos: "<50 líneas", "máximo 3 tool calls", "solo los 5 hallazgos más graves".
- Una instrucción por concepto. Si el orden o la completitud importan, numera los pasos.
- Especifica lo que quieres que haga, no solo sobre qué trabajar: "sugiere cambios" produce sugerencias; "haz estos cambios" produce ediciones.

## Delimitadores y estructura

- Headers `##` para secciones; XML tags cuando mezcles instrucciones, datos y ejemplos en el mismo prompt.
- Nombres descriptivos y estables: `<documentos>`, `<document index="n">`, `<source>`, `<instructions>`. No `<data>`.
- Anida según la jerarquía natural (documentos dentro de `<documents>`, cada uno con su índice y fuente).
- Si el API acepta schema estructurado, decláralo ahí y en el prompt solo di "cumple el schema". Duplicar el schema (API + prompt) degrada el output.
- Consistencia: los mismos nombres de tag en todos los prompts de un pipeline.

## Positivo antes que negativo

- Di qué hacer, no solo qué evitar: "Responde en prosa fluida" > "No uses markdown".
- Si necesitas el negativo, añade la alternativa y el motivo: "No uses `any`; usa `unknown` + type guard porque el output se valida en runtime".
- Un "nunca" sin alternativa deja al modelo elegir otra cosa igual de indeseada.

## Contrato de salida

- Prefiere el mecanismo del API (structured outputs, JSON schema, `response_format`) a pedir JSON en prosa; la plantilla en el prompt es el fallback.
- Si es texto: plantilla exacta, enums cerrados (`VEREDICTO: APROBAR | CAMBIOS_REQUERIDOS | RECHAZAR`) y un ejemplo de salida válida.
- Declara el caso degenerado: campo ausente → `null`, lista vacía → `[]`, error → `{"error": "..."}`.
- Enums y tipos en el schema previenen estados inválidos: `toggle(on: bool, off: bool)` permite llamadas imposibles.
- Valida el output en código y reintenta pasándole el error como feedback; el modelo no garantiza lo que el prompt pide.

## Ejemplos (few-shot)

- 3-5 ejemplos relevantes, diversos y canónicos, envueltos en `<example>` / `<examples>` para no confundirlos con instrucciones.
- Cubre los edge cases que ya fallaron, no una lista exhaustiva de reglas.
- Para modelos de razonamiento, demasiados ejemplos de *proceso* pueden limitarlos; prefiere ejemplos de formato y de entrada→salida.
- Revisa tus ejemplos por patrones no deseados: el modelo imita todo, incluidos los vicios.
- Si el formato se describe mejor de lo que se muestra, muestra.

## Chain of thought: cuándo pedirlo

- Modelos con razonamiento entrenado: no pidas "piensa paso a paso". Diles *para qué* usar el pensamiento ("usa tu razonamiento para planear qué buscar antes de actuar") y da presupuestos ("consultas simples: ≤5 tool calls").
- Modelos sin razonamiento o tareas de clasificación: "razona primero, luego responde en `<answer>`".
- Separa el razonamiento de la respuesta final si el output se parsea.
- Ojo con los efectos secundarios: "sigue buscando hasta encontrar la fuente perfecta" sin tope agota el contexto. Define "suficientemente bueno" y un presupuesto.

## Contexto largo

- La ventana es finita: más tokens no mejoran la precisión (*context rot*); cada token compite por atención.
- Datos largos arriba; pregunta e instrucciones al final.
- Grounding: pide citar lo relevante antes de responder ("encuentra quotes en `<quotes>` y luego diagnostica").
- Divulgación progresiva: no pegues lo que el modelo puede leer con una tool; pasa rutas o IDs y deja que recupere.
- Tareas largas: compacta, toma notas estructuradas o delega a subagentes con ventana limpia (ver `Skills/context-management/SKILL.md`).

## Subagentes

- Handoff autocontenido: objetivo, alcance, restricciones, criterios de aceptación y contrato de retorno. No asumas contexto compartido.
- Retorno condensado: "devuelve el resumen, no el transcript crudo" (1-2k tokens, no 50k).
- Define cuándo parar y qué hacer si falla.
- Contrato de retorno parseable, por ejemplo:

```
VEREDICTO: APROBAR | CAMBIOS_REQUERIDOS | RECHAZAR
CRITICOS:
- [categoria] archivo:linea — descripcion
MENORES:
- [categoria] archivo:linea — descripcion
```

## Tool descriptions

- Nombre por propósito, no por tipo: `knowledge_search` > `corpora_search`.
- Descripción: qué hace, cuándo usarla, cuándo NO, qué devuelve, y el formato de cada argumento (`location`: "ciudad y país, p. ej. Bogotá, Colombia").
- Test del interno: si un humano no puede decidir cuándo usarla con lo que escribiste, el modelo tampoco.
- Pocas tools y sin solapamiento: si dos hacen lo mismo, el modelo elige al azar; consolida o elimina.
- Enum en el schema en vez de la lista de valores en la descripción.

## Descomposición y autocorrección

- Encadena cuando hay etapas inspeccionables: borrador → revisión contra criterios → refinamiento. Cada paso, su propia llamada, con log y eval.
- Bucle de validación: hacer → validar (script, checklist o referencia) → corregir → repetir hasta que pase.
- Plan-validate-execute para operaciones destructivas o en lote: plan estructurado → validar contra la fuente de verdad → ejecutar.
- Self-check explícito antes de entregar: "re-corre el source y corrige omisiones" funciona mejor que "revisa que esté bien".
- No lo captures todo en un prompt gigante: si la tarea tiene fases con contextos distintos, divide.

## Eficiencia de tokens

- Por cada bloque pregúntate: "¿el modelo se equivocaría sin esto?". Si no, córtalo.
- No expliques lo que el modelo ya sabe (qué es un PDF, cómo funciona HTTP).
- Altitud correcta: ni if-else frágil hardcodeado ni vaguedades que asumen contexto compartido.
- Prefiere heurísticas de alta señal ("cuando encuentres la respuesta, para") a enumerar todos los casos.
- La longitud no es rigor: un prompt de 300 líneas suele ser 3 prompts de 100 mal fusionados.

## Iteración con evals

- Empieza mínimo con el mejor modelo disponible, prueba casos reales y añade instrucciones o ejemplos solo por fracasos observados.
- Colecciona los casos fallidos como regresiones antes de tocar el prompt.
- Cambia una cosa a la vez y re-corre el set completo.
- Calibra el celo: instrucciones "anti-lazy" heredadas de modelos viejos sobre-disparan tools en modelos nuevos; revisa y elimina las que ya no hacen falta.
- Un prompt para otro proveedor se re-testea: una técnica medida en un modelo no se asume en otro.

## Para prompts de comandos

Los comandos son templates con `$ARGUMENTS`. Deben:

- Empezar con el contexto necesario (repo, convenciones, estado).
- Decir qué tools usar y para qué.
- Definir el output esperado y el criterio de parada.
- Manejar argumentos vacíos: preguntar o usar un default explícito.

## Anti-patrones

- **Instrucciones contradictorias** → el modelo gasta razonamiento reconciliándolas o elige una al azar. Revisa consistencia antes de culpar al modelo.
- **Sin criterio de parada** → "hasta que esté perfecto" agota el contexto. Da presupuesto y escape hatch ("si no hay fuente perfecta, para a las 5 calls y reporta").
- **Sin ejemplos cuando el formato importa** → el modelo adivina. Muestra.
- **Ejemplos sobre-prescritos** → copia el proceso y se limita. Ejemplos canónicos, no recetas rígidas.
- **Rol exagerado** → "experto mundial que nunca falla" constriñe más de lo que ayuda; una frase basta.
- **Demasiados edge cases enumerados** → ruido. Cura 3-5 canónicos y deja generalizar.
- **Asumir contexto compartido** → el subagente no vio tu conversación. Autocontenido o falla.
- **Negativos sin alternativa** → evita X y hace Y, peor.
- **Schema duplicado** (API + prompt) → degrada el output. Uno solo.
- **"No pidas permiso" junto a "confirma acciones"** → define la frontera exacta: reversible → actúa; irreversible → confirma.
