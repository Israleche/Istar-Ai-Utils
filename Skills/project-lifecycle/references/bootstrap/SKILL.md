---
name: project-bootstrap
description: 'Bootstrap de un proyecto nuevo: confirmar el stack con evidencia, layout mínimo, configs base por stack (tsconfig, uv/pyproject, Cargo, Go), decisión de monorepo y CI mínimo. Usar cuando se empieza desde cero o se reestructura un directorio vacío. No para proyectos existentes: eso es una migración.'
license: MIT
---

# Project Bootstrap Workflow

Crear la estructura inicial de un proyecto nuevo, con el stack confirmado y solo las herramientas que se van a usar.

## Cuándo usar

- El usuario pide crear un proyecto nuevo desde cero.
- No hay estructura previa y hay que fijar layout, configs y CI.
- No usar para un proyecto existente: eso es `references/migration` (migración).

## Paso 0: confirmar el stack (nunca asumir)

Antes de escribir un archivo, junta evidencia:

1. **Lo que ya existe en el directorio**: `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`, lockfiles, `.github/`, `.gitignore`, `AGENTS.md` del repo padre.
2. **Lo que dijo el usuario**: lenguaje, runtime, package manager, test runner, si es monorepo o si se empaqueta.
3. **El repo que lo contiene**: paquetes hermanos, CI existente y documentación. Si el repo ya usa pnpm, no introduzcas npm.

Si hay señales, síguelas. Si no hay ninguna, pregunta. No hay stack por defecto silencioso: no asumas TypeScript/Node solo porque es lo más común.

Confirma además:

- Versión de runtime (`engines`, `requires-python`, `rust-version`, `.python-version`) y versión mínima soportada.
- Si es monorepo o un solo paquete.
- Si el proyecto se empaqueta/publica o solo se ejecuta.
- Qué comando va a probar que "funciona" (el criterio de verificación).

## Layout mínimo

```text
proyecto/
  src/
  tests/
  .github/workflows/ci.yml
  .gitignore
  .env.example
  README.md
```

- **README de 5 líneas**: nombre, propósito, cómo correr, cómo testear, cómo verificar.
- **`.gitignore` por stack**: `node_modules`, `__pycache__`, `.venv`, `dist`, `target`, `*.exe`, `.env`.
- **`.env.example`** con nombres de variables y valores falsos; nunca secretos reales.
- `git init` y primer commit: `chore: bootstrap project structure`.

## Configs por stack

Estos son defaults razonados, no dogma: verifica la sintaxis contra la documentación oficial de la versión que instales.

### TypeScript / Node

- `packageManager` fijado en `package.json` + lockfile commiteado. Scripts: `dev`, `build`, `test`, `lint`, `format`, `typecheck`.
- `tsconfig.json`:
  - Base estricta: `strict: true`, `noUncheckedIndexedAccess: true`, `verbatimModuleSyntax: true`, `moduleDetection: "force"`, `skipLibCheck: true`.
  - Si Node ejecuta TS directo (type stripping estable desde Node 24.12/25.2): `module: "nodenext"`, `noEmit: true`, `erasableSyntaxOnly: true`, `rewriteRelativeImportExtensions: true`, `types: ["node"]`.
  - Si hay bundler (Vite, Next): `module: "esnext"` + `moduleResolution: "bundler"` (o `module: "preserve"`).
  - `exactOptionalPropertyTypes` gana en librerías; en apps suele ser ruidoso.
  - TypeScript 6+: `strict` ya es default, `types` es `[]`, `baseUrl` está deprecado y `moduleResolution: "node"` se elimina en 7. No los uses en un proyecto nuevo.
- Lint/format: Biome (menos piezas) o ESLint + Prettier. Un solo conjunto, sin reglas duplicadas.
- Tests: `vitest` (rápido, config cero) o `node --test` si no quieres dependencias.
- Verificación: `pnpm install --frozen-lockfile` (o `npm ci`), `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build`.

### Python

- `uv init` + `pyproject.toml` con `[project]` (`requires-python`), `[dependency-groups]` para dev y `[build-system]` solo si se empaqueta.
- `.python-version` y `uv.lock` commiteados.
- `ruff` (lint + format) + `pytest`; layout `src/<paquete>/` para librerías.
- Verificación: `uv sync --locked`, `uv run ruff check .`, `uv run pytest`.

### Rust

- Workspace virtual en la raíz: `[workspace] members = ["crates/*"]`, `resolver = "3"`, `[workspace.dependencies]` y `[workspace.lints]`; `Cargo.lock` commiteado en apps/binarios.
- Un crate por responsabilidad; el binario solo cablea, la lógica va en librerías.
- Verificación: `cargo check --workspace`, `cargo test --workspace`, `cargo clippy --workspace --all-targets -- -D warnings`.

### Go

- `go mod init`, layout `cmd/` + `internal/`, `golangci-lint` con `revive` + `errcheck` + `gofmt`.
- Verificación: `go build ./...`, `go test ./...`, `golangci-lint run`.

## Monorepo: decidir por dolor, no por número de paquetes

- Empieza simple: un paquete. Un workspace solo cuando hay más de un paquete real.
- JS/TS: `pnpm-workspace.yaml` con `apps/*` y `packages/*`, root `private: true`, deps internas con `workspace:*` y catálogo para versiones compartidas. TypeScript Project References para límites de tipos.
- Python: workspace de `uv`. Rust: workspace de Cargo.
- Turbo/Nx solo cuando el build o CI se vuelve el cuello de botella, o necesitas orquestación, cache remoto o `turbo prune` para Docker. No los instales solo porque hay 4 paquetes.
- Nunca importes entre paquetes por ruta relativa (`../otro`): usa el nombre del paquete y su campo `exports`.

## CI mínimo (GitHub Actions)

- Trigger: push a `main` + `pull_request`.
- `permissions: contents: read`, `concurrency` con `cancel-in-progress: true`, y `timeout-minutes` en el job.
- Cachea solo lo descargado (el cache del setup action, keyed por lockfile). No caches `node_modules` ya instalado.
- Lint antes que test con `needs: lint` cuando lint es rápido: falla en segundos.
- Matrix solo de las versiones realmente soportadas, con `fail-fast: false`.
- Instalación reproducible: `npm ci`, `pnpm install --frozen-lockfile`, `uv sync --locked`, `cargo test --workspace --all-targets`.
- Sin deploy/CD hasta que el usuario lo pida. CI (test) sí, CD no.
- Documenta en el README los mismos comandos que corre CI, para reproducir fallos en local.

## Reglas

- No instalar dependencias innecesarias: solo lo mínimo para que lint + typecheck + test corran.
- 1 linter + 1 formatter + 1 test runner.
- Pin de versiones y lockfile commiteado; nunca "lo que salga".
- No crear archivos vacíos "para después". YAGNI.
- Si el proyecto es Istar: sigue `AGENTS.md` (convenciones del hub) y reporta a los niveles V1–V6 de las reglas globales del agente.

## Anti-patrones

- Asumir un stack por defecto sin evidencia.
- Estructura de microservicios para un proyecto de un solo servicio.
- Docker/compose antes de necesitarlo.
- 17 herramientas de calidad a la vez.
- `any` como escape en el primer tipo que falla.
- Commitear `.venv`, `node_modules`, o no commitear el lockfile.
