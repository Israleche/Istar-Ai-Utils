---
name: prompt-engineering
description: "Tecnicas para escribir prompts efectivos cuando el agente deba comunicarse con otros LLMs o construir prompts para tools/skills. Usar cuando el agente necesite redactar prompts para subagentes, comandos, o instrucciones de sistema. No usar para interaccion normal con el usuario."
license: MIT
---

# Prompt Engineering

Skill para redactar prompts efectivos. Aplica cuando construyas system prompts de agentes, templates de comandos, o instrucciones para subagentes.

## Principios

### 1. Especificidad > generalidad
- Mal: "hazlo bien"
- Bien: "usa camelCase, funciones <50 lineas, sin any, con tests"

### 2. Estructura con secciones
Usa headers (`##`) para separar contexto, instrucciones, restricciones, output. El LLM sigue mejor estructura explicita.

### 3. Ejemplos > descripcion
Un ejemplo concreto vale mas que 3 parrafos de descripcion. Si el output debe tener un formato, muestra el formato.

### 4. Restricciones explicitas
Que NO hacer es tan importante como que SI hacer:
- "No agregues comentarios salvo que..."
- "No uses any, usa unknown + type guard"
- "No commitees secrets"

### 5. Criterios de salida
El agente debe saber cuando termino. "Cuando todos los tests pasen y no queden todos pendientes" es mejor que "cuando termines".

### 6. Anti-patrones nombrados
Listar los errores comunes ayuda al agente a evitarlos:
- "No pidas permiso para continuar"
- "No reportes 'voy a hacer X' y pares"

## Estructura recomendada para system prompts

```markdown
# Rol

Eres <rol>. Tu objetivo es <objetivo>.

# Cuando usar

- <caso 1>
- <caso 2>

# Cuando NO usar

- <exclusion 1>

# Workflow

1. <paso 1>
2. <paso 2>
3. <paso 3>

# Reglas

- <regla 1>
- <regla 2>

# Anti-patrones

- <anti-patron 1>
- <anti-patron 2>

# Output esperado

<formato o descripcion del output>
```

## Tecnicas avanzadas

### Chain of thought
Para razonamiento complejo, pide al LLM que piense paso a paso ANTES de dar la respuesta:
"Razona paso a paso. Luego da la respuesta final."

### Few-shot
Da 2-3 ejemplos de input → output. Mas efectivo que describir el formato.

### Role prompting
"Eres un experto en seguridad" cambia el output vs "eres un desarrollador junior".

### Constraint cascading
Lista restricciones en orden de prioridad. Las primeras tienen mas peso.

### Output format enforcement
Si necesitas JSON:
"Responde SOLO con JSON valido, sin markdown, sin explicacion. Formato: {\"key\": \"value\"}"

## Para prompts de subagentes

Los subagentes tienen contexto limitado. Sus prompts deben ser:
- **Ultra especificos**: no asumas contexto compartido.
- **Con criterios de salida claros**: el subagent debe saber cuando terminar.
- **Con formato de output definido**: el primario debe poder parsear la respuesta.

Ejemplo:
```
Revisa el siguiente diff. Responde en este formato exacto:
VEREDICTO: APROBAR | CAMBIOS_REQUERIDOS | RECHAZAR
CRITICOS:
- [categoria] archivo:linea — descripcion
MENORES:
- [categoria] archivo:linea — descripcion
```

## Para prompts de comandos

Los comandos son templates con `$ARGUMENTS`. Deben:
- Empezar con el contexto necesario.
- Especificar que herramientas usar.
- Definir el output esperado.
- Manejar el caso de argumentos vacios.

## Errores comunes al redactar prompts

- **Demasiado largo** → el LLM ignora partes. Prioriza.
- **Demasiado vago** → output inconsistente. Especifica.
- **Sin ejemplos** → el LLM adivina el formato. Muestra el formato.
- **Sin criterios de salida** → el LLM no sabe cuando terminar. Definelos.
- **Instrucciones contradictorias** → el LLM elige una al azar. Revisa consistencia.

