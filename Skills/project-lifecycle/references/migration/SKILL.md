---
name: migration
description: "Migración grande de código: framework, versión mayor, JS a TS, cambio de librería o refactor de arquitectura. Usar cuando el cambio atraviesa muchos archivos y puede romper compatibilidad: inventario, tests de caracterización, codemods, cuts incrementales, rollback y limpieza. No usar para un cambio aislado de uno o dos archivos."
license: MIT
---

# Migration Workflow

Migrar un proyecto a otro stack, otra versión mayor o otra arquitectura sin romper lo que ya funciona.

## Cuándo usar

- Upgrade de versión mayor (React 18→19, Next 14→15, Python 3.11→3.12, Rust edition).
- Migración JS→TS en un proyecto existente.
- Cambio de librería (moment→dayjs, express→fastify, axios→fetch).
- Refactor de arquitectura (monolito→modular, REST→GraphQL).
- Cambio de build tool (webpack→vite, gulp→npm scripts).

No usar para un cambio aislado de uno o dos archivos: eso es `debug-loop` o una edición normal.

## Fase 0: confirmar el objetivo (nunca asumir)

1. **Versión actual y objetivo** desde manifests, lockfiles y CI del repo. No de memoria.
2. **El migration guide y el changelog oficiales** de la versión exacta. Lista cada breaking change.
3. **Alcance**: ¿todo el repo o un módulo? ¿Se mantiene la compatibilidad de API pública?
4. Si el guide no cubre un caso, verifícalo con la doc de esa versión o con un test; nunca por intuición.

## Fase 1: inventario (antes de tocar código)

1. **Scope**: archivos y funciones afectados con `grep`/`glob`; cuenta archivos. Call graph: `madge` (JS), `pydeps` (Python), `cargo tree -i` (Rust), o grep de imports.
2. **Dependencias**: `npm ls <pkg>`, `uv tree`, `cargo tree -i <crate>`; quién depende de lo que migras.
3. **Breaking changes**: lista concreta desde el guide, cada una con su archivo afectado.
4. **Tests existentes**: ¿cubren lo que migras? Los huecos se cubren en la Fase 2, no después.
5. **Definición de terminado**: suite verde, build, smoke. Y **rollback**: branch/tag + flag.
6. **Deuda transitoria**: qué adapter/flag queda y cuándo se elimina.

## Fase 2: caracterizar el comportamiento actual

- **Test de caracterización**: documenta lo que el código HACE hoy, no lo que debería hacer. Córrelo primero contra el código viejo: una suite que falla en el original no sirve como oráculo.
- Captura en un **límite compartido** (endpoint HTTP, CLI, mensaje, archivo, tabla) para que el mismo test corra contra viejo y nuevo.
- **Golden master**: graba inputs/outputs reales, normaliza lo volátil (timestamps, orden, ids) y guarda los datos como archivos reutilizables.
- Prioriza lo que toca dinero, permisos y clientes.
- Conserva el comportamiento raro aunque parezca un bug; decide después, a propósito, si se mantiene o se corrige.
- **Contract test** en el seam antes de rutear tráfico al código nuevo.

## Fase 3: estrategia

- **Big bang**: un solo PR con todo. Solo para proyectos pequeños, bien testeados y con rollback trivial.
- **Incremental**: archivo o módulo por archivo, viejo y nuevo coexistiendo. Default para repos grandes.
- **Strangler fig**: slice por slice (ruta, feature, job) detrás de un router/facade/flag. Ideal para arquitectura y servicios.
- **Expand-contract** (base de datos): agrega la estructura nueva → doble escritura/lectura → backfill → corta a lo nuevo → borra lo viejo.
- **Parallel run / shadow traffic** si la lógica es crítica: el mismo input a ambos, compara outputs y clasifica cada diferencia (bug nuevo, bug viejo, ruido).

Regla práctica: lo mecánico va a un codemod; lo que depende del contexto runtime lo decide un humano con tests.

## Fase 4: codemods para lo mecánico

- Herramienta por caso: `jscodeshift` (JS/TS con lógica), `ast-grep` (pattern swap multi-lenguaje), reglas UP de `ruff` (Python), `go fix` (Go), OpenRewrite (Java/Kotlin).
- **Fixtures primero**: alias de imports, spread, llamadas multilínea, un caso que no debe cambiar y uno marcado como no soportado.
- Dry-run sobre un directorio; revisa el diff antes de escribir.
- Hazlo **idempotente** y que **salte lo que no puede manejar** (log de archivo/línea) en vez de adivinar.
- Commitea el output del codemod **separado** de las ediciones manuales.
- Después: `grep` de lo viejo y una regla de lint (una regla de ast-grep sirve) para que el patrón no vuelva.

## Fase 5: ejecución incremental

Por cada slice:

1. La caracterización pasa con lo viejo.
2. Rutea el slice por el adapter/flag.
3. Migra siguiendo el guide.
4. Corre el mismo test contra lo nuevo. Si difiere: ¿comportamiento intencional? ajusta el test y documéntalo; ¿bug? arréglalo.
5. Lint, typecheck y build verdes.
6. Compara viejo vs nuevo (parallel run) si aplica.
7. Enciende el flag gradualmente (interno → beta → porcentaje → 100%) observando métricas y errores.
8. Commit atómico: `refactor(migration): migra X a Y`.
9. Al estabilizarse, borra el camino viejo **de ese slice**. No acumules flags.

## Fase 6: verificación final

- Suite completa verde, lint/typecheck, build de producción.
- `grep` sin referencias al código viejo (fuera de lo documentado como pendiente).
- Smoke manual de los flujos principales.
- Comparación de outputs sin diferencias inexplicadas.
- En Istar: los niveles V1–V6 de las reglas globales del agente (sintaxis, lint, tests, typecheck, build, smoke).

## Fase 7: rollback

- **Antes**: branch/tag `backup/pre-migration` y un flag con kill switch **probado**, no solo escrito.
- **Durante**: si el flag apaga lo nuevo, el tráfico vuelve a lo viejo en segundos. Si lo viejo ya no es la fuente de verdad, el rollback necesita reverse sync o restaurar datos.
- **Kill switch ≠ rollback de datos**. Separa: (1) frenar la exposición, (2) terminar o anular el trabajo en curso, (3) reconciliar datos y efectos externos, (4) restaurar código/config.
- Reensaya el rollback al menos una vez.

## Fase 8: limpieza

- Borra el código viejo, sus deps, flags, dashboards temporales y tests que solo servían al camino viejo.
- Actualiza README/docs/ADR en el mismo cambio: código y documentación consistentes.
- Commit final: `chore(migration): elimina X viejo`.

## Anti-patrones

- **Migrar sin tests** → si rompes algo, no te enteras hasta producción.
- **Migrar todo en un commit** → imposible de reviewar, imposible de revertir parcialmente.
- **No leer el migration guide** → los breaking changes te muerden.
- **Mantener viejo y nuevo para siempre** → deuda técnica con dos caminos que nadie entiende.
- **Sin branch de backup ni rollback** → `git reset` es tu único amigo, y pierdes trabajo.
- **Mezclar feature work** con la migración.
- **Ajustar el test para que pase** sin entender por qué fallaba.
- **Declarar hecho sin correr la verificación.**

## Ejemplos

### JS → TS

1. `typescript` + `tsconfig.json` con `allowJs: true` y `checkJs` si hace falta.
2. Renombra `.js` → `.ts` uno por uno.
3. Tipa exports, luego params, luego internals. `unknown` + type guard, no `any`.
4. `allowJs: false` al final.

### React class → hooks

1. Componente por componente.
2. `componentDidMount` → `useEffect([], ...)`, `componentDidUpdate` → `useEffect([deps], ...)`.
3. `this.state` → `useState`, `this.props` → props.
4. Testea cada componente después de migrar.

### Express → Fastify

1. Plugin por plugin.
2. `app.get` → `fastify.get`, middleware → hooks, `req.body` → `request.body`.
3. Error handlers primero.
4. Test de contrato por ruta.

## Output esperado

- Inventario de archivos afectados.
- Estrategia elegida (big bang / incremental / strangler).
- Lista de commits atómicos.
- Tests de caracterización creados.
- Rollback documentado y probado.
- Verificación final verde y limpieza ejecutada.
