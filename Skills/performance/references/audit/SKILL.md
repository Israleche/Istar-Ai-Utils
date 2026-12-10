---
name: performance-audit
description: 'Audit code and system performance. Use to find bottlenecks, optimize queries, reduce bundle size or improve response times. Defines a profiling and optimization workflow.'
license: MIT
---

# Performance Audit Workflow

Skill para auditar y optimizar performance.

## Cuando usar

- App lenta (frontend o backend)
- Queries de DB lentas
- Bundle size grande en frontend
- Tiempos de respuesta altos en API
- Alto uso de CPU/memoria
- Build times largos
- Startup time lento

## Workflow

### 1. Medir antes de optimizar
NUNCA optimices sin medir primero. "Premature optimization is the root of all evil."

```powershell
# PowerShell — medir tiempo de ejecucion
Measure-Command { .\script.ps1 }

# Node.js — profiling
node --prof script.js
node --inspect-brk script.js  # con Chrome DevTools

# SQL — EXPLAIN
EXPLAIN ANALYZE SELECT ...;
```

### 2. Identificar el bottleneck
Regla 80/20: el 80% del tiempo esta en el 20% del codigo. Encuentra ese 20%.

| Capa | Herramienta | Que buscar |
|------|-------------|-----------|
| Frontend | Chrome DevTools Performance tab | Long tasks, layout thrashing, paint storms |
| Frontend | Lighthouse | LCP, FID, CLS, bundle size |
| Frontend | webpack-bundle-analyzer | Modulos grandes, duplicados |
| Backend | APM (Datadog, NewRelic) | Endpoints lentos, queries lentas |
| Backend | pprof (Go), py-spy (Python) | CPU profiling, memory profiling |
| DB | EXPLAIN ANALYZE | Seq scans, missing indexes, N+1 |
| DB | slow query log | Queries >100ms |
| OS | Task Manager / htop | CPU, memory, disk I/O por proceso |

### 3. Optimizar el bottleneck
Un cambio a la vez. Medir despues de cada cambio.

### 4. Verificar la mejora
Comparar metricas antes/despues. Si no mejoro, revertir.

## Patrones de optimizacion por dominio

### Frontend
- **Bundle:** Code splitting, tree shaking, dynamic imports
- **Images:** WebP/AVIF, lazy loading, responsive srcset
- **JS:** Debounce/throttle, useMemo/useCallback, virtualization
- **CSS:** Critical CSS inline, purge unused, CSS containment
- **Network:** HTTP/2, prefetch/preload, CDN, compression

### Backend
- **Queries:** Indexes, N+1 → JOIN/eager loading, SELECT especifico
- **Caching:** Redis, in-memory, HTTP cache headers
- **Async:** Colas para trabajo pesado, streaming responses
- **Connection pooling:** DB pool size, keep-alive

### DB
- **Indexes:** Crear en columnas de WHERE/JOIN/ORDER BY
- **N+1:** Usar JOIN o eager loading (Prisma include)
- **Pagination:** LIMIT/OFFSET o cursor-based
- **Denormalization:** Solo si las queries son inmanejablemente lentas

### OS/Procesos
- **CPU:** Paralelismo, worker threads, child processes
- **Memory:** Streams en vez de buffers, lazy loading
- **Disk:** SSD, async I/O, buffering

## Anti-patrones

- NO optimices sin medir primero
- NO haces micro-optimizaciones (<5% mejora)
- NO sacrifiques legibilidad por velocidad sin justificacion
- NO optimices codigo que no es el bottleneck
- NO caches sin invalidacion planificada
