---
name: quick-fix
description: 'Fast, mechanical fixes for lint, typecheck, formatting, import and typo errors. Use when compilation or lint errors can be resolved one by one without complex logic.'
license: MIT
---

# Quick Fix Workflow

Skill para correcciones rapidas y mecanicas.

## Cuando usar

- Errores de lint (eslint, ruff, golangci-lint)
- Errores de typecheck (tsc, mypy, pyright)
- Imports no usados o faltantes
- Errores de formato (prettier, black, gofmt)
- Typos en nombres de variables o funciones
- Errores de sintaxis simples

## Frontera: que sigue siendo mecanico

Un fix es del fast lane solo si:

- El diagnostico dice que hacer (unused import, missing annotation, formatting, typo, sintaxis simple).
- El cambio es local: no cambia el comportamiento observable.
- Puedes explicar en una frase por que aparece el diagnostico.

Se va al investigation lane (debug-loop) en cuanto:

- El error de tipo revela un modelo equivocado: un union mal armado, un null que no deberia existir, un contrato roto.
- Un test falla, aunque el error parezca de tipos.
- El mismo diagnostico reaparece tras dos fixes.
- Arreglar uno crea errores nuevos en otro sitio.
- El "fix" necesita `any`, `@ts-ignore`, `eslint-disable`, `# type: ignore`, un cast o un catch vacio: eso es suprimir, no corregir.
- Tendrias que cambiar logica para que compile.

Regla: nunca mezcles un fix mecanico con un cambio de comportamiento en el mismo pase.

## Workflow

### 1. Listar todos los errores

```powershell
# Ejecutar el linter/typechecker del proyecto
npm run lint 2>&1 | Tee-Object -FilePath lint-errors.txt
# o
npx tsc --noEmit 2>&1 | Tee-Object -FilePath tsc-errors.txt
```

### 2. Categorizar errores

Agrupar por tipo para fix en batch:

- **Formato:** `prettier --write .` (auto-fix)
- **Imports:** `eslint --fix` o manual
- **Types:** Revisar uno por uno
- **Typos:** Find & replace con cuidado

### 3. Fix en orden

1. **Auto-fix primero:** `prettier --write`, `eslint --fix`, `ruff --fix`
2. **Imports:** Eliminar no usados, anadir faltantes
3. **Types:** Corregir anotaciones, casts, generics
4. **Typos:** Rename con find references

Un error a la vez: arregla, re-ejecuta el mismo check, repite. Si dos fixes seguidos del mismo diagnostico no lo eliminan, para: el problema no es mecanico.

### 4. Verificar

Re-ejecutar linter/typechecker. Debe dar 0 errores.

### 5. Revisar el diff antes de commit

Cada hunk debe ser mecanico. Si un hunk cambia una condicion, un valor por defecto o una rama, ya no es quick fix: separalo y justificalo como cambio de comportamiento.

## Patrones por lenguaje

### TypeScript

```bash
# Auto-fix formato
npx prettier --write "src/**/*.{ts,tsx}"

# Auto-fix eslint
npx eslint --fix "src/**/*.{ts,tsx}"

# Typecheck
npx tsc --noEmit
```

### Python

```bash
# Auto-fix formato
ruff format .
black .

# Auto-fix lint
ruff check --fix .

# Typecheck
mypy .
pyright
```

### Go

```bash
# Formato
gofmt -w .
goimports -w .

# Vet
go vet ./...
```

## Anti-patrones

- NO uses `any` o `// @ts-ignore` para silenciar errores (corrige el tipo)
- NO uses `eslint-disable` sin justificacion
- NO hagas fix de logica en esta skill (solo mecanico)
- NO renombres sin verificar todas las referencias
- NO dejes `catch {}` vacio
- NO mezcles en el mismo pase un fix de formato y un cambio de comportamiento
