---
title: Stack Web — Quick Reference
description: 30-second web decision + copy-paste recipes (frontend, UX, backend, data, deploy). Full detail in ENCYCLOPEDIA_WEB.md.
version: 2.1.0
load-when: fast web setup without reading the full encyclopedia
---

# Stack Web — Quick Reference

> **Summarized companion of `ENCYCLOPEDIA_WEB.md`** — quick decisions, not frozen versions.
> Mother rule: **fit the rendering model and team first; add tools only to solve a real requirement.**
> Beauty rule: **hierarchy → states → a11y → performance → polish.** Polish on broken flows is polishing confusion.

---

## Decide in 30 seconds

| Project | Stack |
|---|---|
| One static page, no build needs | Semantic HTML + CSS + small progressive JS |
| Content / docs / blog | Astro or another static-capable framework |
| React full-stack app | Next.js or React Router framework mode |
| Vue / Svelte full-stack app | Nuxt / SvelteKit |
| Dashboard / SaaS | Existing full-stack framework; SSR/hybrid where it fits, SPA only when client routing materially helps |
| React/Vue/Svelte client-only app | Vite + selected UI library; team owns router, data cache, SEO, and deployment decisions |
| AI API / LLM streaming | FastAPI + Pydantic + pgvector |
| CRUD + backoffice | Django + DRF (free admin) |
| p99 microservice | Go (Gin/Fiber) |
| 100% TS team | NestJS (tiny app: Next Route Handlers) |
| Build-less portal | Native HTML + browser APIs |

---

## Frontend — copy/paste

```bash
# Content
npm create astro@latest
# React full-stack app: follow current framework setup
npx create-next-app@latest
# SPA / prototype (React)
npm create vite@latest spa -- --template react-ts
```

Choose static generation for mostly public content, SSR for per-request data,
and hybrid per-route when the product needs both. Before scaffolding, inspect the
project's `package.json`, lockfile, runtime, and deploy target; use the package
manager already selected and confirm current framework requirements.

```text
One package manager + one lockfile · frozen install in CI
TypeScript catches static mistakes; validate external JSON at runtime
No global store/router/query cache until the app needs one
```

```css
/* Tailwind v4: CSS-first; legacy JS config requires explicit @config */
@import "tailwindcss";
@theme { --color-accent: oklch(0.76 0.1 175); --radius-card: 12px; }
```

```bash
npx shadcn@latest init && npx shadcn@latest add button card dialog form
```

```tsx
// Next.js: Server Component by default; only the island gets "use client"
"use client"; // ← interactive component only
```

Motion: **1 engine + Lenis only if smooth scrolling is needed**. Content → native CSS or one animation engine. React → Motion or existing stack. Stateful `.riv` → Rive. Always `prefers-reduced-motion` + pause controls.

---

## UX non-negotiables (the premium look lives here)

```
4 states:  empty (value + CTA) · loading (skeleton) · error (fix + preserved input) · success (next step)
Forms:     top persistent labels · blur validation · specific errors · 44px targets · autocomplete
Type:      2 families max · fluid scale · 45–75ch · 4.5:1 body / 3:1 UI
Color:     OKLCH scales · semantic tokens · test BOTH modes · never color-alone
Buttons:   action-named ("Save invoice") · one primary per view · visible focus
```

---

## Backend — copy/paste

API default when frontend and backend are independently consumed: REST described
with OpenAPI. Use GraphQL for a graph-shaped domain with multiple projection
needs; typed RPC when client and server intentionally share one TypeScript
boundary. Use SSE for server-to-client events and WebSockets for two-way live
communication; both need limits, reconnect, and auth rules.

```python
# FastAPI (default Python API)
from fastapi import FastAPI
from pydantic import BaseModel
app = FastAPI()
class Item(BaseModel): name: str; price: float
@app.post("/items", response_model=Item, status_code=201)
async def create(item: Item): return item  # docs at /docs
```

```bash
nest new api && cd api && npm run start:dev   # structured TS backend
pip install fastapi uvicorn pydantic  # resolve compatibility and lock versions per project
```

Traps: `async def` + blocking lib = dead loop · `req.body as X` without Zod = bug · unprofiled rewrite for "performance" = lost quarters.

---

## Data / Auth / Deploy

```
DB:      Postgres default · SQLite for embedded/single-node · migrations + tested backups
Files:   Object storage/CDN · Cache: Redis with TTL/limits · Queue: durable broker + idempotent workers
Auth:    maintained auth library/provider · browser sessions via secure cookies · server checks every resource
API:     REST/OpenAPI default · GraphQL or typed RPC only when justified
Forms:   native form + server validation · schema validation at boundaries
Budgets: JS<300KB · CSS<80KB · hero<200KB · page<1.5MB · LCP<2s INP<150ms CLS<0.05
Deploy:  static→CDN · SSR/API→supported managed runtime or container · match adapter to runtime
```

```dockerfile
FROM python:3.12-slim AS build
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY --from=build /install /usr/local
RUN useradd --create-home --uid 10001 app
COPY --chown=app:app src/ ./
USER app
EXPOSE 6767
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "6767"]
```

## Test & release gates

```text
Unit (Vitest/pytest) → component (Testing Library) → integration/contract → E2E (Playwright)
CI: install from lockfile → lint/typecheck/tests/build → isolated preview → smoke → deploy/health → rollback-ready
```

Use manual keyboard/assistive-tech checks with automated a11y tests. CORS is not
auth; use server-side resource authorization, CSRF protection for cookie
mutations, CSP, rate/size limits, and SSRF controls where applicable.

---

## Full docs

→ `ENCYCLOPEDIA_WEB.md` (17 sections: stack decisions/rendering §1, UX §2, visual §3, tokens §4, frontend/toolchain §5, motion §6, forms §7, a11y §8, perf §9, backend/API contracts §10, data §11, auth/security §12, deploy/operations §13, tests/quality §14, anti-patterns §15, references §16, local resources §17)
→ `Stack-IstarClaw.md` (local architecture snapshot; verify target sources) → `DESIGN_STACKS.md` (skills + local visual data)

## Local Istar web resources

- Start with `Web/README.md` for local design references, examples, provenance,
  and host-provided MCP/browser tools.
- Runnable offline examples: `Proyectos-Web-de-Ejemplo/`.
- The global-skill snapshots under `Skills/` are static; verify current library
  APIs upstream. Component-source skills do not include those component packages.
- For IstarClaw, use the target checkout's `AGENTS.md` and manifests. The
  static portal, API panel, Tauri React renderer, and Player are separate
  surfaces with different stacks.
