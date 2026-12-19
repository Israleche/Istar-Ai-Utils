---
name: performance
description: "Audits and improves performance across frontend Core Web Vitals (LCP, INP, CLS), bundles, API response times and database queries: measures a baseline, profiles the bottleneck, changes one variable, re-measures and adds a regression guard. Use when something is slow, a performance budget is missed, INP/LCP/CLS is poor, or a bundle, query or endpoint needs profiling. Not for correctness bugs that happen to be slow (debug-loop), schema or data-model design (database), or security reviews of the same code (security)."
---

# Performance

Measure first, optimize the measured bottleneck, then prove the improvement with the same method. Never optimize from intuition.

## Route by target

| Target | Read |
|---|---|
| General audit: profiling, queries, bundle, response time | `references/audit/SKILL.md` |
| React/Next rendering, data fetching, bundle, Core Web Vitals | `references/react/SKILL.md` |

Sibling skills: schema, indexes and data model → `database`; a reproducible correctness bug → `debug-loop`; a security review of the same code → `security`.

## Measure-first protocol

1. Define the metric and the budget: latency (p50/p95/p99), throughput, bundle KB, LCP/INP/CLS, memory, query time.
2. Capture a baseline with a repeatable command or profile; record machine, dataset and run count.
3. Profile to find the dominant cost; ignore micro-optimizations until it is gone.
4. Change one variable at a time.
5. Re-measure with the same method and report before/after numbers (median of 3–5 runs).
6. Add a guard when the regression is likely to return.

## Budgets

Set a budget per surface before optimizing, and fail CI when it is crossed:

| Surface | Example budget | Enforce with |
|---|---|---|
| Web (field, p75) | LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1 | Lighthouse CI, CrUX, web-vitals RUM |
| Web (lab) | TBT ≤ 200 ms, initial JS in KB gzip | Lighthouse CI, size-limit |
| Bundle | per-route and vendor size limits | size-limit, `next analyze` |
| API | p95 latency per endpoint, error rate | k6 thresholds, APM |
| DB | p95 query time, zero N+1 on hot endpoints | slow query log, query-count tests |

Start loose, tighten as you optimize, and assert on the median so runner noise does not cry wolf.

## Rules

- No claim of improvement without a measurement.
- Do not optimize what has no metric: add instrumentation first.
- Prefer algorithmic and data-fetching fixes over code-level tricks.
- For React, fix waterfalls and over-rendering before memoizing everything; with React Compiler, add `useMemo`/`useCallback` only where profiling or reference identity demands it.
- Cache only with a planned invalidation strategy.
- Do not trade correctness or accessibility for a benchmark.
