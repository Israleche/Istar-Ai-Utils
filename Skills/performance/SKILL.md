---
name: performance
description: "Audit and improve performance: measure, profile, optimize, and verify across queries, bundles, response times, and React/Next rendering. Use when something is slow, a performance budget is missed, or a frontend needs Core Web Vitals work."
---

# Performance

Measure first, optimize the measured bottleneck, then prove the improvement. Never optimize from intuition.

## Route by target

| Target | Read |
|---|---|
| General audit: profiling, queries, bundle, response time | `references/audit/SKILL.md` |
| React/Next rendering, data fetching, bundle, Core Web Vitals | `references/react/SKILL.md` |

## Workflow

1. Define the metric and the budget: latency, throughput, bundle KB, LCP/INP/CLS, memory.
2. Capture a baseline with a repeatable command or profile.
3. Find the dominant cost; ignore micro-optimizations until the dominant cost is gone.
4. Change one variable at a time.
5. Re-measure with the same method and report before/after numbers.
6. Add a guard when the regression is likely to return.

## Rules

- No claim of improvement without a measurement.
- Prefer algorithmic and data-fetching fixes over code-level tricks.
- For React, fix waterfalls and over-rendering before memoizing everything.
- Do not trade correctness or accessibility for a benchmark.

