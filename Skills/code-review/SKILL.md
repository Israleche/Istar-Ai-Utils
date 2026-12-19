---
name: code-review
description: "Reviews a diff, PR or local changes before merge: correctness, security (OWASP Top 10:2025), measured performance, tests, maintainability and conventions, with P0-P3 findings, file:line locations and an explicit list of what was not verified. Use when asked to review code, a pull request, a diff or your own changes before commit/merge/deploy. Not for exploit or pentest work (→ security), benchmarking or profiling alone (→ performance), building a feature end to end (→ autonomous-workflow), or restyling code to the Istar house format (→ istarformat)."
license: MIT
---

# Code Review

Revisión de código antes de merge, deploy o commit. Aplica a PRs, diffs, parches y auto-revisión.

## Cómo usar

1. Delimita el diff: `git diff`, `git diff --staged` o el rango del PR. Revisa las líneas tocadas y el contexto inmediato; abre el archivo completo cuando el hunk no alcance a explicar el cambio.
2. Lee primero la intención (descripción del PR, nombre de la función, tests que cambian) y decide si el cambio tiene sentido *antes* de buscar bugs.
3. Recorre las secciones de abajo solo sobre lo que el diff toca. Marca PASS / FAIL / N/A por sección; un FAIL necesita `archivo:línea`, severidad y un fix concreto.
4. Cierra con veredicto y la sección "No verificado".

Regla de alcance: nunca reformatees ni "arregles" líneas fuera del diff. Si algo fuera del diff impide entender el cambio, se cita como contexto (`archivo:línea — contexto`) y se decide por separado.

Difícil de revisar = hallazgo: si el diff es enorme o mezcla reformateo con lógica, pide partirlo antes de seguir.

## 1. Corrección

- [ ] El comportamiento coincide con la intención declarada (nombre, descripción, tests).
- [ ] Off-by-one en loops, índices y slices (`<` vs `<=`, rangos inclusivos).
- [ ] Null/undefined/None y colecciones vacías manejados explícitamente.
- [ ] Tipos honestos: sin casts inseguros, sin `any` suelto, sin conversiones implícitas que pierdan datos.
- [ ] Edge cases: vacío, máximo, negativo, cero, duplicados, unicode, entrada malformada.
- [ ] Errores no tragados: sin `catch {}` vacío; se propagan con contexto o se manejan de verdad.
- [ ] Concurrencia: race conditions, deadlocks, estado compartido, `await` faltante, límites de transacción.
- [ ] Recursos liberados: archivos, conexiones, handles, locks (incluso en el camino de error).
- [ ] Sin dead code ni side effects ocultos (función "pura" que muta estado global).
- [ ] Invariantes que el código da por ciertas siguen cumpliéndose después del cambio.

## 2. Seguridad

Base: OWASP Top 10:2025. Revisa solo las que el diff puede tocar, pero nunca omitas authz, secrets, injection ni deserialización si hay entrada externa.

- [ ] **A01 Broken Access Control** (incluye SSRF): cada endpoint/recurso valida autorización; IDOR comprobado en servidor (no basta ocultarlo en la UI); URL saliente derivada de input del usuario pasa por allowlist y no alcanza la red interna; deny por defecto.
- [ ] **A02 Security Misconfiguration**: debug off, CORS sin `*` con credenciales, headers, credenciales por defecto, permisos de archivo.
- [ ] **A03 Software Supply Chain Failures**: dependencias nuevas justificadas, pinneadas y con lockfile; nombre legítimo (typosquat); scripts de instalación revisados.
- [ ] **A04 Cryptographic Failures**: librerías estándar, sin cripto propia, sin MD5/SHA1 para passwords, TLS verificado (sin `verify=False`), secrets fuera del código.
- [ ] **A05 Injection**: SQL/NoSQL/comando/plantilla/LDAP/XSS con queries parametrizadas y encoding por contexto; sin `eval`/`exec`/`Function()` con input no confiable; path traversal con normalización y confinamiento a un directorio base.
- [ ] **A06 Insecure Design**: límites de confianza, rate limiting, reglas de negocio no aplicadas solo en cliente.
- [ ] **A07 Authentication Failures**: sesiones, expiración/rotación de tokens, resets de password.
- [ ] **A08 Software or Data Integrity Failures**: deserialización de datos no confiables (`pickle`, serialización Java/.NET, `yaml.load` sin SafeLoader, `unserialize` de PHP), artefactos sin verificar.
- [ ] **A09 Security Logging and Alerting Failures**: eventos de seguridad registrados; secrets y PII fuera de logs.
- [ ] **A10 Mishandling of Exceptional Conditions**: falla cerrado (no abierto), errores sin bypass de auth, sin stack traces al usuario.
- [ ] Secrets: busca keys/tokens/passwords en el diff (y en `.env` commiteados). Si aparecen: reportar como P0, rotar, no solo borrar.
- [ ] Si el repo ya trae Semgrep, CodeQL o gitleaks configurados, corre o revisa su salida y cita el hallazgo. No instales herramientas nuevas sin pedirlo.

## 3. Performance (medir, no opinar)

- [ ] N+1: query o llamada dentro de un loop → proponer batch/join/`IN`.
- [ ] Complejidad evitable: O(n²) donde basta O(n) (búsqueda lineal dentro de loop, `list.Contains` en loop).
- [ ] I/O síncrono en path async (p. ej. `readFileSync` en un handler).
- [ ] Crecimiento sin límite: caches sin eviction, listas sin paginación, buffers acumulados.
- [ ] Índice o plan de query para patrones de acceso nuevos.
- [ ] Caching solo donde la invalidación está resuelta.

Cada hallazgo de performance debe decir el costo concreto (N+1 sobre N items, alloc en hot path, falta índice) y cómo medirlo. Si no lo mediste, se escribe `sospecha por lectura, no medido`; nunca "es lento" sin evidencia.

## 4. Tests

- [ ] Hay tests para la lógica nueva/modificada, en el mismo diff.
- [ ] Los tests verifican comportamiento, no implementación: sin asserts sobre funciones privadas ni mocks de todo lo que rodea al sujeto.
- [ ] ¿El test falla si rompo el código? Rompe mentalmente (o de verdad) una línea y comprueba que el test la detecta.
- [ ] Happy path y error paths; edge cases (vacío, máximo, inválido, unicode).
- [ ] Deterministas: sin red, reloj, orden de ejecución ni `sleep` arbitrarios.
- [ ] Asserts específicos (no "no crashea").
- [ ] Cobertura de las líneas nuevas no baja del umbral del repo.
- [ ] Los tests son código mantenible: nombres que describen comportamiento, setup legible.

## 5. Mantenibilidad

- [ ] Nombres que comunican intención; sin `x`, `data`, `temp` fuera de scopes de 3 líneas.
- [ ] Funciones de tamaño razonable; complejidad justificada por el problema, no por el autor.
- [ ] No over-engineering: se resuelve el problema actual, no el que podría llegar (YAGNI es criterio de review).
- [ ] Comentarios explican *por qué*, no *qué*; sin comentarios obvios ni código comentado.
- [ ] Sin magic numbers (constantes con nombre).
- [ ] DRY razonable: no copiar 50 líneas, pero no abstraer 3.
- [ ] Sin acoplamiento nuevo entre módulos que no lo necesiten.
- [ ] Dependencias nuevas: solo si ahorran más de lo que cuestan.

## 6. Convenciones (las del archivo tocado)

- [ ] Sigue el estilo del archivo/repo que edita (indentación, comillas, orden de imports), no el gusto global del revisor.
- [ ] No hay reformateo mezclado con cambio funcional.
- [ ] Naming consistente con el resto del codebase.
- [ ] Imports sin unused; sin archivos generados commiteados (`dist`, `build`, `__pycache__`).
- [ ] Mensaje de commit en Conventional Commits.
- En repos Istar, el formato de casa es `Skills/istarformat/SKILL.md` (web, PS1/TUI, tokens) y `Skills/istar-code-format/SKILL.md` (PowerShell/TUI/ASCII); los niveles de verificación V1-V6 están en `AGENTS.md`.

## 7. API, datos y contratos

- [ ] Cambio de API pública: breaking change documentado y versionado (semver: major si rompe, minor si agrega, patch si corrige).
- [ ] Cambio de schema/DB: migración presente, con plan de rollback y sin lock largo en tablas grandes.
- [ ] Endpoint modificado: OpenAPI/docs actualizados.
- [ ] Consumidores actualizados o deprecación gradual en vez de remoción.

## 8. Severidad

| Nivel | Nombre | Criterio | Bloquea |
|---|---|---|---|
| P0 | Bloqueante | Vulnerabilidad de seguridad, pérdida de datos, crash, invariante rota | Sí |
| P1 | Crítico | Bug de corrección, authz incompleta, test faltante en lógica riesgosa | Sí |
| P2 | Mayor | Mantenibilidad, performance con impacto medido o evidente, edge case débil | No (follow-up) |
| P3 | Menor | Estilo, naming, micro-optimización, nit | No |

Sin inflar severidad: un P0 es un P0 solo con impacto demostrable. Un detalle de estilo nunca es P0/P1.

## 9. Formato de salida

Cada hallazgo: severidad + categoría + `archivo:línea` + problema + fix concreto. Opcionalmente, etiquette de Conventional Comments (`issue`, `suggestion`, `nitpick`, `question`, `praise`) con decoración `(blocking)`/`(non-blocking)`.

```
VEREDICTO: APROBAR | CAMBIOS_REQUERIDOS | RECHAZAR
ALCANCE: revisados X de Y archivos del diff (excluidos: dist/, lockfile)

P0 (bloqueante):
- [seguridad] src/api.ts:88 — input llega crudo a exec(). Fix: spawn() con array de args + allowlist.

P1 (crítico):
- [correccion] src/foo.ts:42 — off-by-one: `<=` recorre uno de más. Fix: usar `<`.

P2 (mayor):
- [performance] src/db.ts:10 — N+1: query dentro de loop de 500 items (sospecha por lectura, no medido). Fix: batch con IN (...).

P3 (menor):
- [convenciones] src/baz.ts:3 — import unused. Fix: eliminar.

BIEN:
- [praise] src/auth.ts:30 — rate limit antes del check de password.

NO VERIFICADO:
- Tests no ejecutados (sin entorno); performance no medida; dist/ generado no revisado.
```

## Veredicto

- **APROBAR**: 0 P0/P1. Puede haber P2/P3 con follow-up anotado.
- **CAMBIOS_REQUERIDOS**: ≥1 P0/P1. Bloquea merge.
- **RECHAZAR**: diseño o modelo de seguridad fundamentalmente roto; hay que replantear, no parchear.

Criterio de aprobación: se aprueba cuando el cambio mejora el code health de forma definitiva, no cuando es perfecto. Pero nunca se aprueba algo que lo empeora.

## No verificado (obligatorio)

Toda review cierra con lo que NO se comprobó, para no fingir certeza:

- Archivos del diff no revisados y por qué (generado, lockfile, datos).
- Tests no ejecutados, build no corrido, herramientas SAST/secret-scan no disponibles.
- Comportamiento en runtime no observado; performance solo leída, no medida.
- Dependencias nuevas no auditadas (`npm audit` / `pip audit` no corridos).
- Sospechas marcadas como tal, nunca `debería funcionar` presentado como `funciona`.

## Reglas del revisor

- Hechos técnicos por encima de preferencias personales; el estilo del archivo manda sobre el gusto del revisor.
- Si no entiendes una parte del cambio, es un hallazgo: pide aclaración antes de aprobar.
- Deja al menos un `praise` sincero si hay algo bueno; nunca praise falso.
- Un comentario educativo que no bloquea se marca como nit.
- No reescribas el cambio del autor sin pedirlo: propone el fix, no el commit.
