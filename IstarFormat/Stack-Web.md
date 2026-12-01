---
title: Stack Web — Quick Reference
description: 30-second web decision + copy-paste recipes (frontend, UX, backend, data, deploy). Full detail in ENCYCLOPEDIA_WEB.md.
version: 2.0.0
load-when: fast web setup without reading the full encyclopedia
---

# Stack Web — Quick Reference

> **Summarized companion of `ENCYCLOPEDIA_WEB.md`** — copy/paste ready.
> Mother rule: **content → Astro · app → Next · AI API → FastAPI · CRUD+admin → Django · throughput → Go · TS team → NestJS.**
> Beauty rule: **hierarchy → states → a11y → performance → polish.** Polish on broken flows is polishing confusion.

---

## Decide in 30 seconds

| Project | Stack |
|---|---|
| Landing / marketing / portfolio | Astro 7 + Tailwind v4 + Cloudflare Pages |
| Docs / massive blog | Astro 7 (Sätteri) + Content Collections + Pagefind |
| Dashboard / SaaS + auth | Next.js 16 + Auth.js + Supabase + Vercel |
| AI API / LLM streaming | FastAPI + Pydantic + pgvector |
| CRUD + backoffice | Django + DRF (free admin) |
| p99 microservice | Go (Gin/Fiber) |
| 100% TS team | NestJS (tiny app: Next Route Handlers) |
| Build-less portal (IstarClaw) | Native HTML + Lenis/GSAP + nginx + Tunnel |

---

## Frontend — copy/paste

```bash
# Content
npm create astro@latest -- --template minimal --typescript strict
# App
npx create-next-app@latest app --typescript --tailwind --eslint --app --src-dir
# SPA / prototype
npm create vite@latest spa -- --template react-ts
```

```css
/* Tailwind v4: CSS-first (NO tailwind.config.js) */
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

Motion: **1 engine + Lenis**. Content → Lenis + GSAP (scroll) / Anime (micro). React → Motion (springs). Stateful .riv → Rive. Always `prefers-reduced-motion` + pause controls.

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
pip install "fastapi>=0.115" "uvicorn>=0.32" "pydantic>=2.10"  # Python API
```

```
PROVIDER_FALLBACK_ORDER=openrouter,groq,cerebras,gemini,nvidia
MODEL_CHAT=nvidia/nemotron-3-ultra-550b-a55b:free
MODEL_CODE=poolside/laguna-xs-2.1:free
```

Traps: `async def` + blocking lib = dead loop · `req.body as X` without Zod = bug · unprofiled rewrite for "performance" = lost quarters.

---

## Data / Auth / Deploy

```
DB:      Postgres (Supabase for BaaS) · Drizzle/Prisma (TS) or SQLModel+Alembic (py)
Cache:   Redis · Vectors: pgvector in the same Postgres · Migrations from day one
Auth:    Auth.js · Payments: Stripe · Forms: RHF+Zod · HTML: DOMPurify+marked
Budgets: JS<300KB · CSS<80KB · hero<200KB · page<1.5MB · LCP<2s INP<150ms CLS<0.05
Deploy:  Content→Pages · Next→Vercel · API→slim Docker + zero-port Tunnel
```

```dockerfile
FROM python:3.12-slim AS build
COPY requirements.txt . & RUN pip install --prefix=/install -r requirements.txt
FROM python:3.12-slim
COPY --from=build /install /usr/local
COPY src/*.py ./
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/app
EXPOSE 6767
CMD ["sh", "-c", "python -m uvicorn main:app --host 0.0.0.0 --port 6767"]
```

---

## Full docs

→ `ENCYCLOPEDIA_WEB.md` (16 sections: decisions §1, UX §2, visual §3, tokens §4, frontend §5, motion §6, forms §7, a11y §8, perf §9, backend §10, data §11, auth §12, deploy §13, quality §14, anti-patterns §15, sources §16)
→ `ENCYCLOPEDIA_STACK.md` (real IstarClaw stack) → `DESIGN_STACKS.md` (skills + local visual data)
