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

### 4. Verificar
Re-ejecutar linter/typechecker. Debe dar 0 errores.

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
