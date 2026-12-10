---
name: project-bootstrap
description: 'Workflow for bootstrapping new projects with the right structure for vibe coding. Use when starting from scratch. Defines directory layout, base configs (tsconfig, eslint, prettier, git), minimal CI and conventions. Not for existing projects.'
license: MIT
---

# Project Bootstrap Workflow

Skill para crear la estructura inicial de un proyecto nuevo optimizado para vibe coding autonomo.

## Cuando usar

- El usuario pide crear un proyecto nuevo desde cero.
- No hay estructura previa y se necesita un setup rapido y correcto.

## Stack por defecto (segun lenguaje)

### TypeScript/Node (default si no se especifica)
```
project/
  src/
    index.ts
  tests/
    *.test.ts
  .github/workflows/ci.yml
  tsconfig.json
  package.json
  .eslintrc.json
  .prettierrc
  .gitignore
  README.md
```

- **package.json**: scripts `dev`, `build`, `test`, `lint`, `format`, `typecheck`.
- **tsconfig.json**: `strict: true`, `noUncheckedIndexedAccess: true`, `exactOptionalPropertyTypes: true`.
- **eslint**: `@typescript-eslint/recommended` + `prettier` (no conflictos).
- **vitest** para tests (mas rapido que jest, config zero).
- **CI**: install + lint + typecheck + test en push.

### Python
- `pyproject.toml` con `ruff` (lint+format) + `pytest`.
- `.python-version` con la version establecida.
- `tests/` con `test_*.py`.

### Go
- `go mod init`, `cmd/` + `internal/` layout.
- `.golangci.yml` con `revive` + `errcheck` + `gofmt`.

## Pasos del bootstrap

1. **Detectar lenguaje**: si no se especifica, inferir del contexto o preguntar.
2. **Crear estructura de directorios** segun stack.
3. **Escribir configs base** con valores sensibles por defecto (no inventar, usar templates probados).
4. **Git init** + `.gitignore` apropiado al stack (node_modules, __pycache__, *.exe, .env).
5. **Primer commit**: `chore: bootstrap project structure`.
6. **Verificar**: correr `lint` + `typecheck` + `test` (deben pasar en vacio).

## Reglas

- NO instalar dependencias innecesarias. Solo lo minimo para que lint+test corran.
- NO crear README extenso. Un README de 5 lineas con: nombre, proposito, como correr, como testear.
- NO configurar deploy/CD hasta que el usuario lo pida. CI (test) si, CD (deploy) no.
- Usar `context7` para verificar sintaxis de configs si hay duda (ej: tsconfig exact options).
- Si el proyecto es monorepo, usar `turbo.json` o `nx` solo si >3 packages. Si no, estructura simple.

## Anti-patrones

- NO crear estructura de microservicios para un proyecto de un solo servicio.
- NO anadir Docker/compose hasta que se necesite.
- NO configurar 17 herramientas de calidad. 1 linter + 1 formatter + 1 test runner. Punto.
- NO crear archivos vacios "para despues". YAGNI.
