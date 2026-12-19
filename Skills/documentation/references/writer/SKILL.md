---
name: doc-writer
description: "Skill para escribir documentación técnica clara y concisa. Usar cuando se necesite escribir README, CHANGELOG, API docs, arquitectura, decision records (ADR), runbooks o guías. Define estructura, tono, y formato."
license: MIT
---

# Doc Writer Workflow

Documentación técnica que un lector puede seguir sin preguntar.

## Cuándo usar

- Escribir o mejorar un README
- Crear un CHANGELOG (Keep a Changelog)
- Documentar APIs (endpoints, parámetros, respuestas, errores)
- Escribir ADRs (Architecture Decision Records)
- Escribir runbooks de alertas e incidentes
- Guías de contribución, setup, despliegue o how-to
- Comentarios de código no obvios

## Estructura por tipo

### README.md

````markdown
# Nombre del proyecto

<Una línea: qué hace y para quién.>

## Requisitos
- <runtime y versión, dependencias externas>

## Quick start
1. Instalar: `<comando>`
2. Ejecutar: `<comando>` -> <salida esperada>

## Uso
<El ejemplo real más corto, con salida.>

## Configuración
| Opción | Default | Qué hace |
|---|---|---|

## Documentación
<Enlaces a guías más profundas.>

## Contribuir / Licencia
<Una línea o enlace.>
````

El quick start debe funcionar copiado y pegado. Si hacen falta pasos previos, son parte del quick start.

### CHANGELOG.md (Keep a Changelog)

````markdown
# Changelog

## [Unreleased]
### Added
- Nueva feature X

### Changed
- Cambio en Y

### Fixed
- Bug Z arreglado

## [1.0.0] - 2026-08-04
### Added
- Feature inicial
````

### ADR

````markdown
# ADR-001: <la decisión en una frase>

- Estado: propuesto | aceptado | reemplazado por ADR-002
- Fecha: <YYYY-MM-DD>
- Decisores: <roles, no nombres>

## Contexto
<Las fuerzas: restricción, incidente, plazo, la parte que duele.>

## Opciones
| Opción | Ventajas | Costos |
|---|---|---|

## Decisión
Elegimos <opción> porque <el criterio que cumple>.

## Consecuencias
- Positivas: ...
- Negativas: ... (y quién paga el costo)
- Seguimiento: ...
- Reversión: <qué costaría deshacerla y qué señal la dispararía>
````

### API Docs

````markdown
## POST /api/endpoint

<Una línea: qué hace.> Auth: <esquema>.

### Request
| Param | Tipo | Requerido | Descripción |
|---|---|---|---|

```bash
curl -X POST <base-url>/api/endpoint -d '{"name": "example"}'
```

### Response
```json
{ "id": "123", "name": "example" }
```

### Errors
| Status | Código | Causa y solución |
|---|---|---|
````

Cada endpoint lleva un ejemplo ejecutable y una tabla de errores con la causa real, no "error genérico".

### Runbook

````markdown
# Runbook: <Alerta>

Owner: <equipo o rotación> | Última revisión: <YYYY-MM-DD> | Severidad: <page | ticket>

## Qué significa esta alerta
<Métrica y umbral en una frase. Qué siente el usuario en otra.>

## Triage (< 2 min)
- Dashboard o query: <enlace o comando> -> <cómo se ve sano | roto>

## Mitigar (primero lo reversible)
1. Si <condición>: `<comando>` -> éxito: <señal>
2. Irreversible: <paso> (requiere aprobación de <rol>)

## Verificar recuperación
- <métrica> por debajo de <umbral> durante <duración>

## Escalar
- Sin mitigar en <N> minutos: paginar a <rotación> por <herramienta>

## Rollback
<comando>
````

Regla: mitigar antes de diagnosticar. Los pasos seguros y reversibles van primero; cada paso es un comando copiable con su señal de éxito.

### Guía / how-to

````markdown
# Cómo <tarea>

<Una línea: el resultado y para quién.>

## Antes de empezar
- <prerrequisitos, permisos, versiones>

## Pasos
1. `<comando>` -> <resultado esperado>
2. ...

## Verificar
<Cómo saber que salió bien.>

## Problemas comunes
| Síntoma | Causa | Solución |
|---|---|---|
````

## Reglas de tono

- **Segunda persona:** "ejecuta", "abre" (según el proyecto: tú o usted). Nunca "nosotros".
- **Activo:** "el sistema envía", no "es enviado por el sistema".
- **Presente:** "el endpoint retorna", no "retornará".
- **Imperativo en pasos:** "ejecuta el comando", no "el comando debería ser ejecutado".
- **Condición antes de la instrucción:** "Para instalar, ejecuta X", no "Ejecuta X si quieres instalar".
- **Conciso:** una idea por párrafo, máximo 4 líneas.
- **Directo:** "Para instalar, ejecuta", no "Para poder instalar el proyecto, lo primero que debes hacer es ejecutar".
- **Ejemplos:** código real y ejecutable. Un ejemplo vale más que cien palabras.
- **Títulos:** sentence case, y que digan la pregunta que responde la sección.
- **Un término por concepto:** el del proyecto, no sinónimos.
- **Sin relleno:** nada de "En esta sección veremos", "Es importante notar que", "Como sabemos".

## Anti-patrones

- NO documentes lo obvio (`i++` incrementa i).
- NO repitas el nombre del archivo en el primer heading.
- NO uses emojis salvo que el proyecto los use.
- NO escribas párrafos de 10 líneas.
- NO documentes código que no existe todavía.
- NO mezcles tipos en una página: un tutorial con tablas de referencia se parte en dos.
- NO anuncies lo que viene; escribe el contenido.
- NO uses "clic aquí": el texto del enlace describe el destino.
- NO dejes placeholders (`<TBD>`, `TODO`) en un documento publicado.

## Antes de publicar

- Cada enlace relativo existe.
- Cada comando se ejecutó y la salida pegada es real.
- Versiones, flags y defaults salen del repo o de la documentación oficial, no de memoria.
- El documento y el código cambian en el mismo commit.
