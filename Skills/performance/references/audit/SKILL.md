---
name: performance-audit
description: 'Audit code and system performance: baseline, profile, optimize one variable, re-measure and guard regressions across frontend Core Web Vitals, backend, queries and bundle size.'
license: MIT
---

# Performance Audit Workflow

Skill para auditar y optimizar performance. Regla base: no se optimiza lo que no se mide, y no se declara mejora sin re-medir con el mismo metodo.

## Cuando usar

- App lenta (frontend o backend)
- Core Web Vitals fuera de umbral: LCP, INP o CLS
- Queries de DB lentas
- Bundle size grande en frontend
- Tiempos de respuesta altos en API
- Alto uso de CPU/memoria
- Build times largos
- Startup time lento

## Fuera de alcance

- Bug de correctitud, aunque sea lento: `debug-loop`
- Schema, indices a nivel de modelo o migraciones: `database`
- Revision de seguridad o pentest del mismo codigo: `security`

## Workflow

### 1. Medir antes de optimizar (baseline)

NUNCA optimices sin medir primero. "Premature optimization is the root of all evil."

Registra el baseline completo: comando, maquina, dataset, numero de corridas y mediana. Sin eso, el "antes/despues" no es comparable.

```powershell
# PowerShell - medir tiempo de ejecucion (repetir 3-5 veces)
Measure-Command { .\script.ps1 }

# Node.js - profiling
node --cpu-prof script.js
node --inspect-brk script.js  # con Chrome DevTools

# SQL - plan real con tiempos y buffers
EXPLAIN (ANALYZE, BUFFERS) SELECT ...;
```

### 2. Identificar el bottleneck

Regla 80/20: el 80% del tiempo esta en el 20% del codigo. Encuentra ese 20%.

| Capa | Herramienta | Que buscar |
|------|-------------|-----------|
| Frontend | Chrome DevTools Performance (tracks Web Vitals / Interactions) | Long tasks (>50 ms), input delay vs processing vs presentation, layout thrashing |
| Frontend | Lighthouse 12+/PageSpeed Insights | LCP, CLS, TBT (proxy lab de INP), peso de recursos |
| Frontend | web-vitals (attribution build) | INP/LCP de campo: interactionTarget y fases |
| Frontend | `npx next analyze` (Turbopack) | Modulos grandes, duplicados, cadena de imports |
| Backend | APM (Datadog, NewRelic) | Endpoints lentos, queries lentas |
| Backend | pprof (Go), py-spy (Python) | CPU profiling, memory profiling |
| DB | EXPLAIN (ANALYZE, BUFFERS) | Seq scans, indices faltantes, N+1, estimado vs real |
| DB | slow query log | Queries >100 ms |
| OS | Task Manager / htop | CPU, memory, disk I/O por proceso |

Nota: Lighthouse es dato de laboratorio. El dato de campo (CrUX, web-vitals) es el que decide si se "aprueba"; el lab sirve para diagnosticar.

### 3. Optimizar el bottleneck

Un cambio a la vez. Medir despues de cada cambio. Si no mejoro, revertir.

### 4. Verificar la mejora

Mismo metodo, mediana de 3-5 corridas, numeros antes/despues. "Deberia ser mas rapido" no es evidencia.

## Presupuesto (budget)

Define el limite por superficie antes de optimizar y hazlo fallar en CI:

| Superficie | Presupuesto ejemplo | Enforcement |
|---|---|---|
| Web campo (p75) | LCP <= 2.5 s, INP <= 200 ms, CLS <= 0.1 | Lighthouse CI, CrUX, RUM |
| Web lab | TBT <= 200 ms, JS inicial <= X KB gzip | Lighthouse CI, size-limit |
| Bundle | Limite por ruta y vendor | size-limit, analyzer |
| API | p95 por endpoint, error rate | k6 thresholds, APM |
| DB | p95 por query, cero N+1 en endpoints calientes | slow log, test de conteo de queries |

Empieza holgado y aprieta a medida que optimizas. Aserta sobre la mediana, no sobre la peor corrida.

## Guard de regresion

- **Lighthouse CI** para metricas de browser (`numberOfRuns: 3` o 5, `aggregationMethod: median`).
- **size-limit** para bytes: deterministico, casi sin falsos positivos; atrapa bundle bloat.
- **k6 / benchmark** para API y DB con thresholds.
- **Test de conteo de queries** que falle si un endpoint hace mas queries que antes (N+1).
- **Snapshot del plan EXPLAIN** de queries criticas para detectar un seq scan nuevo.

## Patrones de optimizacion por dominio

### Frontend

- **LCP:** el elemento LCP nunca con `loading="lazy"`; `fetchpriority="high"` y preload si se descubre tarde. Descompone en TTFB, load delay, load time y render delay y ataca la fase mayor.
- **Critical CSS:** inline del above-the-fold, el resto diferido. **Fonts:** `font-display: swap`, preload de la fuente critica, subset, self-host.
- **INP:** descompone cada interaccion en input delay, processing y presentation. Rompe long tasks con `scheduler.yield()`, saca trabajo no visual a `requestIdleCallback` o Web Worker, usa `startTransition` para updates no urgentes.
- **Imagenes:** AVIF/WebP, `width`/`height`, `srcset`, lazy solo bajo el fold.
- **Hidratacion:** menos JS de cliente, islas/Server Components, `next/dynamic` para widgets pesados, terceros despues de la hidratacion.
- **Bundle:** code splitting, tree shaking, dynamic imports, import directo (sin barrels).
- **CSS:** purge unused, CSS containment, `content-visibility`.
- **Red:** HTTP/2-3, CDN, compresion, prefetch/preload.

### Backend

- **Queries:** indices, N+1 -> JOIN/eager loading, SELECT especifico, paginacion cursor-based.
- **Leer un plan (EXPLAIN):** se lee de abajo hacia arriba. Seq Scan en tabla grande con filtro selectivo = falta indice. Compara `rows` estimado vs real: un gap grande = estadisticas viejas (`ANALYZE`). Nested Loop con outer grande = revisar el indice del inner. Mira `Buffers` para distinguir cache hits de I/O.
- **Caching:** clave bien disenada, TTL, invalidacion explicita (write-through o por evento), proteccion contra stampede. Nunca cachear sin plan de invalidacion.
- **Async:** colas para trabajo pesado, streaming responses.
- **Connection pooling:** tamano de pool, keep-alive.

### DB

- El diagnostico runtime (plan, slow log, indices faltantes en una query) vive aqui.
- Schema, indices a nivel de modelo, migraciones y RLS: skill `database`.

### OS/Procesos

- **CPU:** paralelismo, worker threads, child processes.
- **Memory:** streams en vez de buffers, lazy loading.
- **Disk:** SSD, async I/O, buffering.

## Anti-patrones

- NO optimices sin metrica: primero instrumenta.
- NO optimices sin baseline medido.
- NO declares mejora sin re-medir con el mismo metodo.
- NO confundas lab (Lighthouse) con campo (CrUX).
- NO memoices todo por reflejo: con React Compiler, `useMemo`/`useCallback` solo por evidencia o identidad de referencia.
- NO caches sin invalidacion planificada.
- NO hagas micro-optimizaciones (<5% mejora) antes de matar el costo dominante.
- NO sacrifiques correctitud o accesibilidad por un benchmark.
- NO optimices codigo que no es el bottleneck.
