---
name: doc-writer
description: "Skill para escribir documentacion tecnica clara y concisa. Usar cuando se necesite escribir README, CHANGELOG, API docs, arquitectura, decision records (ADR), o guias. Define estructura, tono, y formato."
license: MIT
---

# Doc Writer Workflow

Skill para escribir documentacion tecnica de calidad.

## Cuando usar

- Escribir o mejorar un README
- Crear CHANGELOG con formato Keep a Changelog
- Documentar APIs (endpoints, parametros, respuestas)
- Escribir ADRs (Architecture Decision Records)
- Guias de contribucion, setup, o deployment
- Comentarios de codigo complejo (no trivial)

## Estructura por tipo

### README.md
```markdown
# Project Name

> 1 linea describiendo que hace el proyecto

## Features
- Bullet points de features clave

## Quick Start
\`\`\`bash
# Comando de instalacion
# Comando de ejecucion
\`\`\`

## Usage
Ejemplos de uso con codigo

## Configuration
Tabla o lista de opciones de configuracion

## Contributing
Link a CONTRIBUTING.md o instrucciones basicas

## License
Tipo de licencia
```

### CHANGELOG.md (Keep a Changelog)
```markdown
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
```

### ADR (Architecture Decision Record)
```markdown
# ADR-001: Titulo de la decision

## Status
Accepted (o Proposed, Deprecated, Superseded)

## Context
Por que necesitamos esta decision? Que problema resuelve?

## Decision
Que decidimos? Descripcion tecnica.

## Consequences
- Positivas: ...
- Negativas: ...
- Neutras: ...

## Alternatives Considered
- Opcion A: por que no se eligio
- Opcion B: por que no se eligio
```

### API Docs
```markdown
## POST /api/endpoint

Descripcion breve

### Request
| Param | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | yes | Nombre del recurso |

### Response
\`\`\`json
{ "id": "123", "name": "example" }
\`\`\`

### Errors
| Status | Cause |
|--------|-------|
| 400 | Parametros invalidos |
| 404 | Recurso no encontrado |
```

## Reglas de tono

- **Conciso:** Una idea por parrafo. Max 4 lineas por parrafo.
- **Activo:** "El sistema envia" no "es enviado por el sistema".
- **Presente:** "El endpoint retorna" no "retornara".
- **Directo:** Sin fluff. "Para instalar, ejecuta" no "Para poder instalar el proyecto, lo primero que debes hacer es ejecutar".
- **Ejemplos:** Siempre incluir ejemplos de codigo. Mas vale un ejemplo que 100 palabras.

## Anti-patrones

- NO documentes lo obvio (// incrementa i en 1)
- NO repitas el nombre del archivo en el primer heading
- NO uses emojis salvo que el proyecto los use
- NO escribas parrafos de 10 lineas
- NO documentes codigo que no existe todavia
