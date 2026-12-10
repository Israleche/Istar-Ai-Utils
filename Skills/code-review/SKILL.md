---
name: code-review
description: "Checklist exhaustivo para revisar codigo antes de merge/deploy. Usar cuando el agente deba revisar un PR, diff o cambios propios. Cubre correccion, seguridad, performance, mantenibilidad, tests, convenciones. No usar para cambios triviales de 1-2 lineas."
license: MIT
---

# Code Review Checklist

Checklist para revision de codigo. Aplica a PRs, diffs grandes, o auto-revision antes de commit.

## Como usar

Recorre cada seccion. Para cada item, marca PASS / FAIL / N/A. Si hay FAILs, reportalos con `archivo:linea` y severidad. Al final, da un veredicto.

## 1. Correccion

- [ ] La logica hace lo que el nombre/descripcion dice.
- [ ] No hay off-by-one errors (loops, indices, slices).
- [ ] Null/undefined/None manejado explicitamente (no asumes que existe).
- [ ] Tipos correctos (no casts inseguros, no `any` suelto).
- [ ] Edge cases cubiertos: empty input, max input, input negativo, unicode.
- [ ] No hay dead code (variables sin usar, funciones nunca llamadas).
- [ ] No hay side effects ocultos (funcion pura que modifica estado global).

## 2. Seguridad

- [ ] No hay secrets/keys/tokens hardcodeados.
- [ ] Input del usuario sanitizado (SQL injection, XSS, path traversal).
- [ ] No hay `eval`, `exec`, `Function()` con input no confiable.
- [ ] Authz check en cada endpoint que toca datos sensibles.
- [ ] No se loguean secrets ni PII.
- [ ] Dependencias sin vulnerabilidades conocidas (ver `npm audit` / `pip audit`).
- [ ] Crypto usa librerias estandar, no implementacion propia.

## 3. Performance

- [ ] No hay N+1 queries (loop con query adentro).
- [ ] No hay allocations innecesarios en hot paths.
- [ ] No hay O(n^2) donde basta O(n) (busquedas lineales en loops).
- [ ] Caching aplicado donde corresponde (no re-computar lo inmutable).
- [ ] No hay sync I/O en paths async (Node: no `fs.readFileSync` en handler).
- [ ] Lazy loading donde aplique (no cargar todo al inicio si no se usa).

## 4. Mantenibilidad

- [ ] Funciones pequenas (<50 lineas ideal, <100 max).
- [ ] Nombres descriptivos (no `x`, `data`, `temp`, `foo` salvo scope de 3 lineas).
- [ ] No hay comentarios obvios (// incrementa i). Si hay comentarios, justifican algo no trivial.
- [ ] No hay magic numbers (usar constantes con nombre).
- [ ] DRY razonable (no copiar 50 lineas, pero no over-abstract 3 lineas).
- [ ] Composicion sobre herencia profunda (>3 niveles es sospechoso).
- [ ] No hay acoplamiento innecesario entre modulos.

## 5. Tests

- [ ] Hay tests para la logica nueva/modificada.
- [ ] Tests cubren happy path Y error paths.
- [ ] Tests cubren edge cases (empty, max, invalid input).
- [ ] Tests son deterministicos (no flaky, no dependen de red/orden).
- [ ] No hay tests que solo verifican que no crashea (assert algo especifico).
- [ ] Coverage no baja respecto al commit anterior (ver `npm test -- --coverage`).
- [ ] Tests se ejecutan en <30s (si tardan mas, son lentos o hay I/O).

## 6. Convenciones

- [ ] Sigue el estilo del archivo que edita (indentacion, comillas, punto y coma).
- [ ] Naming consistente (camelCase en JS/TS, snake_case en Python, PascalCase en C#).
- [ ] Imports ordenados y sin unused.
- [ ] No introduce dependencias nuevas sin necesidad.
- [ ] Mensajes de commit siguen Conventional Commits.
- [ ] No hay archivos generados commiteados (dist, build, __pycache__).

## 7. API / Contratos

- [ ] Si cambia una API publica, hay breaking change documentado.
- [ ] Si cambia un schema/DB, hay migracion.
- [ ] Si cambia un endpoint, actualiza docs/OpenAPI.
- [ ] Versionado correcto (semver: major si breaking, minor si feat, patch si fix).

## Veredicto

Despues de recorrer el checklist:

- **APROBAR**: 0 FAILs criticos. Puede haber FAILs menores con accion sugerida.
- **CAMBIOS_REQUERIDOS**: 1+ FAILs criticos (correccion, seguridad, tests faltantes). Bloquea merge.
- **RECHAZAR**: Falla fundamental de diseno o seguridad. Replantear.

### Formato de reporte

```
VEREDICTO: APROBAR | CAMBIOS_REQUERIDOS | RECHAZAR

CRITICOS:
- [correccion] src/foo.ts:42 — off-by-one en loop, deberia ser < no <=
- [seguridad] src/api.ts:88 — input no sanitizado, riesgo XSS

MENORES:
- [mantenibilidad] src/bar.ts:15 — magic number 86400, extraer constante SECONDS_PER_DAY
- [convenciones] src/baz.ts:3 — import unused

N/A: performance (cambio trivial), api (no toca contrato)

ACCION SIGUIENTE: aplicar fixes criticos, re-revisar.
```

