---
name: migration
description: "Workflow para migraciones de codigo: cambio de framework, upgrade de version mayor, migracion de JS a TS, cambio de lib, refactor de arquitectura. Usar cuando el cambio afecta multiples archivos y puede romper compatibilidad. No usar para cambios aislados."
license: MIT
---

# Migration Workflow

Skill para migraciones grandes que tocan multiples archivos y pueden romper compatibilidad.

## Cuando usar

- Upgrade de version mayor de framework (React 18→19, Next 14→15, Python 3.11→3.12).
- Migracion JS→TS en un proyecto existente.
- Cambio de lib (moment→dayjs, express→fastify, axios→fetch).
- Refactor de arquitectura (monolith→modular, REST→GraphQL).
- Cambio de build tool (webpack→vite, gulp→npm scripts).

## Fases

### 1. Inventario (antes de tocar codigo)

1. **Scope**: que archivos/funciones se ven afectados. Usa `grep`/`glob` para mapear.
2. **Dependencias**: que paquetes dependen de lo que migras. `npm ls <pkg>` / `pip show <pkg>`.
3. **Breaking changes**: lee el changelog/migration guide de la nueva version. Lista cada breaking.
4. **Tests existentes**: hay tests? Cubren lo que vas a migrar? Si no, crea tests de caracterizacion ANTES de migrar (tests que documentan comportamiento actual).
5. **Plan de rollback**: como revertir si sale mal. `git branch backup/pre-migration`.

### 2. Estrategia

Elige una:

- **Big bang**: un solo commit/PR con todo. Riesgo alto, pero no hay periodo mixto. Solo para proyectos pequenos.
- **Incremental**: migras archivo por archivo, manteniendo lo viejo y lo nuevo coexistiendo. Riesgo bajo, pero mas trabajo. Recomendado para proyectos grandes.
- **Strangler fig**: nueva funcionalidad usa lo nuevo, vieja se migra gradualmente. Ideal para arquitectura.

### 3. Ejecucion (incremental)

Por cada archivo/modulo a migrar:

1. **Backup mental**: el test de caracterizacion pasa con lo viejo? Si no, arreglalo primero.
2. **Migra**: aplica el cambio. Sigue el migration guide oficial.
3. **Test**: el test de caracterizacion pasa con lo nuevo? Si no, ajusta el test (si el comportamiento cambio intencionalmente) o arregla la migracion (si es un bug).
4. **Lint/typecheck**: pasa? Si no, arregla.
5. **Commit atomico**: un commit por archivo/modulo migrado. Mensaje: `refactor(migration): migra X a Y`.
6. **Siguiente archivo**.

### 4. Verificacion final

- Todos los tests pasan.
- Lint/typecheck verde.
- No quedan referencias a lo viejo (`grep` para confirmar).
- Build de produccion funciona.
- Smoke test manual de los flujos principales.

### 5. Limpieza

- Borra codigo viejo que ya no se usa (si la migracion es incremental y lo nuevo esta estable).
- Borra deps viejas del manifest.
- Actualiza docs/README.
- Commit final: `chore(migration): limpia codigo viejo de X`.

## Anti-patrones

- **Migrar sin tests** → si rompes algo, no te enteras hasta prod.
- **Migrar todo en un commit** → imposible de reviewar, imposible de revertir parcialmente.
- **No leer el migration guide** → los breaking changes te muerden.
- **Mantener lo viejo y lo nuevo para siempre** → deuda tecnica. Planifica la limpieza.
- **No crear branch de backup** → si la migracion sale mal, `git reset` es tu unico amigo, pero pierdes trabajo.

## Ejemplos de migraciones comunes

### JS → TS
1. Anade `typescript` + `tsconfig.json`.
2. Renombra `.js` → `.ts` uno por uno.
3. Anade tipos gradualmente: empieza por exports, luego params, luego internals.
4. `allowJs: true` al inicio, `false` al final.
5. No uses `any` como escape. Usa `unknown` + type guard.

### React class → hooks
1. Componente por componente.
2. `componentDidMount` → `useEffect([], ...)`.
3. `componentDidUpdate` → `useEffect([deps], ...)`.
4. `this.state` → `useState`.
5. `this.props` → props del hook.
6. Testea cada componente despues de migrar.

### Express → Fastify
1. Plugin por plugin.
2. Cambia `app.get` → `fastify.get`.
3. Cambia middleware → hooks.
4. Cambia `req.body` → `request.body`.
5. Migracion de error handlers al inicio.

## Output esperado

- Inventario de archivos afectados.
- Estrategia elegida (big bang / incremental / strangler).
- Lista de commits atomicos.
- Tests de caracterizacion creados.
- Verificacion final verde.
- Plan de limpieza ejecutado.
