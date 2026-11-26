---
title: ENCYCLOPEDIA_WEB — Pick the Right Stack, Ship Beautiful UX
description: Decision trees + frontend craft + UX + a11y + performance + backend/data/deploy best practices (verified 2026) with copy-paste recipes per project type. Read by section (§1-§16), never whole.
version: 2.0.0
load-when: any web task (landing, docs, dashboard, SaaS, API, e-commerce); for 30-second setup use Stack-Web.md
---

# ENCYCLOPEDIA_WEB — Pick the Right Stack, Ship Beautiful UX

> **Version 2.0 — 2026-10-05** · Companion of `ENCYCLOPEDIA_STACK.md` (the real IstarClaw stack) and `DESIGN_STACKS.md` (local design skills + searchable data).
> Goal: an AI handed this repo **picks what fits the project instead of stacking libraries at random** — every section states *when / when NOT / minimal recipe / typical trap*.
> Guiding rule: **beautiful is usable, operable, fast, and accessible — or it is not beautiful.** A stunning button with an unclear label is failed UX wearing makeup.
> Web evidence in §16. When the web contradicts memory, the web wins.

---

## Table of contents

| Want... | Go to... |
|---|---|
| Decide the stack in 30 seconds | §1 Decision trees |
| UX that retains (heuristics, states, flows) | §2 UX foundations |
| Frontend that looks premium (hierarchy, type, color) | §3 Visual craft |
| Tokens + Tailwind v4 + shadcn without chaos | §4 Design tokens & theming |
| Astro vs Next vs Vite vs native HTML | §5 Frontend frameworks |
| One motion engine, no jank | §6 Motion & animation |
| Forms users complete | §7 Forms |
| WCAG 2.2 AA compliance | §8 Accessibility |
| LCP ≤ 2.5s, INP ≤ 200ms, CLS ≤ 0.1 | §9 Performance |
| FastAPI / NestJS / Django / Go recipes | §10 Backend |
| Postgres, ORMs, Redis, pgvector | §11 Data |
| Auth, payments, sanitization | §12 Auth & trust |
| Pages / Vercel / Docker / Tunnel | §13 Deploy & infra |
| Gates + 5-pass UX audit + pre-ship list | §14 Quality |
| What NOT to do | §15 Anti-patterns |
| Sources for every claim | §16 References |

---

## 1 — Decision trees (30 seconds)

### 1.1 The mother question: content or application?

```
Is the site THE content (read) or DOES things (interact)?
├── IS content (blog, docs, landing, marketing, portfolio)
│   └── → Astro 7 (§5.2). Zero JS by default, opt-in islands.
│       Exception: 100% React team needing Server Actions → Next.js.
└── DOES things (dashboard, SaaS, auth, realtime, heavy client state)
    └── → Next.js 16 App Router (§5.3). SSR-first, RSC, Server Actions.
        Exception: build-less static site (IstarClaw portal style) → §5.5.
```

### 1.2 Backend matrix (2026 consensus: no winner, only fit)

Team skills + workload beat synthetic benchmarks. A shipped Django beats an unfinished Go every time.

| If your case is... | Pick | Why | Alternative |
|---|---|---|---|
| AI/ML API, agents, LLM streaming | **FastAPI** | Async ASGI + Python ecosystem (Torch/HF) + auto OpenAPI | Flask for a micro-prototype |
| Relational CRUD + backoffice + admin | **Django + DRF** | Admin/auth/ORM/migrations in the box; hardened security defaults | NestJS if the team is TS |
| TS end-to-end team, microservices | **NestJS** | DI + modules + structure that scales with headcount | Fastify for less ceremony |
| p99 latency / cost-per-instance rules | **Go (Gin/Fiber/Chi)** | Goroutines + single binary + 20–120 MB RAM | Rust Axum if the team owns it |
| Fast JS prototype, 2 endpoints | Express | Minimal and flexible | Migrate to NestJS past ~10 routes |
| Startup MVP, 1–3 devs | Whatever the team knows | Speed > theoretical throughput | Rails/Laravel if already there |

### 1.3 Data + deploy defaults

| Decision | Sensible default | Switch when |
|---|---|---|
| Relational DB | **Postgres** (Supabase for BaaS) | SQLite for local/embedded only |
| TS ORM | Drizzle (explicit) or Prisma (DX) — one per project | — |
| Python ORM | SQLModel / SQLAlchemy + Alembic | Django ORM inside Django |
| Cache / rate-limit / queues | Redis | — |
| AI vectors | **pgvector in the same Postgres** | Dedicated vector service at scale |
| Content hosting | Cloudflare Pages / object CDN | Vercel if already on Next |
| App hosting | Vercel (Next) or Docker + Tunnel (IstarClaw pattern §13.4) | Raw VPS only with zero public ports |

---

## 2 — UX foundations (why products retain)

### 2.1 Nielsen's 10, SaaS-translated (non-negotiable baseline)

Heuristics map to human cognition (feedback, memory limits, control, errors). In complex products they matter *more*, not less.

| # | Heuristic | SaaS translation | Fails when |
|---|---|---|---|
| 1 | Visibility of system status | Every action answers *what happened*: loading, syncing, queued, success, error | Background jobs with no feedback → rage clicks, duplicate submits |
| 2 | Match the real world | User vocabulary, not DB jargon | Labels only engineers understand |
| 3 | User control & freedom | Undo, cancel, safe exits, reversible flows | Destructive action with no guardrail, wizard with no back |
| 4 | Consistency & standards | Same words/patterns = same behavior everywhere | Same term meaning different things per screen |
| 5 | Error prevention | Guardrails, smart defaults, confirmations that matter | Apologizing after instead of preventing before |
| 6 | Recognition over recall | Show options; never force memory of IDs, settings, hidden logic | **#1 SaaS killer.** Users backtrack, fail tasks, churn |
| 7 | Flexibility & efficiency | Shortcuts, bulk actions, saved views for power users | Expert workflow at novice speed |
| 8 | Aesthetic & minimalist | Every extra element competes with relevant ones | Dashboard of vanity metrics answering nothing |
| 9 | Error recovery | Plain-language message + exact fix + preserved input | "Something went wrong" (see §7) |
| 10 | Help & documentation | Contextual help at the confusion point | Dead help-center link |

Three SaaS add-ons:

- **Time-to-value is a UX requirement.** Define one activation moment, delete every step not serving it, guide contextually. Slow/unclear value kills adoption before polish matters.
- **Every screen answers "So what? Now what?"** Translate metrics into decisions (healthy vs at-risk) with the next action inline, not hidden in another module.
- **Permission clarity is usability.** Read-only states say *why* + *next step* (request access, upgrade, contact admin). Never a dead disabled button.

### 2.2 The four states every component needs

Design the *empty, loading, error, and success* states — not just the happy path with data. Most shipped confusion lives here.

| State | Must answer | Pattern |
|---|---|---|
| Empty (first use) | What goes here + why + first action | Illustration + 1-sentence value + primary CTA (never bare "No data") |
| Empty (no results) | Broken or just filtered? | State what was searched + clear-filters action |
| Loading | Did the system receive my action? | Layout-matched skeleton (not spinner-only), button spinner + disabled, progress for >5s ops |
| Error | What failed + how to fix + what survived | Field-level message at the field, preserved input, retry action |
| Success | Done + what changed + next step | Confirmation + receipt / undo window |
| Permission-denied | Why locked + how to unlock | Reason + request-access/upgrade path |

Rules: state changes visible, reversible where appropriate, keyboard- and screen-reader-usable (§8). Auto-playing motion always ships pause/stop controls.

### 2.3 Navigation & information architecture

- Consistent naming, styling, positioning across pages; more than one way to navigate (nav + search + sitemap/breadcrumbs).
- Orientation cues: unique specific page titles + H1s readable out of context, breadcrumbs at depth ≥ 3.
- Buttons describe the *action* ("Save invoice"), not the mechanism ("Submit"). Links make sense read out of context (never "click here").
- Count steps intent→completion, then argue for deleting one. Count required fields, put a cost on each (§7).

### 2.4 Copy & microcopy

- Plain language, user verbs, present tense. Errors name the fix, not the failure (§7.4).
- Never ship lorem/placeholder copy to production. Never let color alone carry error/selection/status meaning (§8).

---

## 3 — Visual craft (what makes frontend look premium)

Hierarchy before decoration. A clear, predictable, responsive, readable, fast page beats a decorated one.

### 3.1 Visual hierarchy checklist

- One primary action per view; secondary actions visually quiet.
- Headings group content: semantic H1→H3 order, whitespace + proximity show relationships, generous section rhythm.
- F-pattern scanning (headings, lists, short paragraphs); key data above the fold on the target device.
- Elevation used sparingly (1–2 levels); borders vs shadows consistent via tokens (§4).

### 3.2 Typography

| Decision | Best practice |
|---|---|
| Families | 2 max (sans UI + serif/mono accent). System-stack fallback always |
| Scale | Fluid modular scale (1.125–1.25 ratio), `clamp()` for display |
| Line length | 45–75 characters body; tighter captions |
| Line height | 1.5–1.7 body, 1.1–1.25 display |
| Contrast | Body 4.5:1 min (AA), large text 3:1 min (§8) |
| Font loading | `preconnect` + `font-display: swap`, subset + preload hero faces only, system fallback to avoid CLS |

IstarClaw portal tokens (reuse as base, `ENCYCLOPEDIA_STACK.md` §4.3):

```css
:root {
  --font: "Segoe UI Variable Text", Inter, system-ui, sans-serif;
  --serif: "Fraunces", Georgia, serif;
  --mono: "IBM Plex Mono", "Cascadia Code", monospace;
  --bg: #0f0e0c; --accent: oklch(0.76 0.1 175); --r: 12px;
}
```

### 3.3 Color

- Build scales in **OKLCH** (perceptually even lightness steps), not hand-picked hexes (see §4.2).
- Semantic roles only in components (`surface`, `text-primary`, `danger`) — never raw palette names in UI code.
- Test every accent in **both** light and dark: saturated hues shift meaning across modes. Dark surfaces avoid pure `#FFF` text (use `#E0E0E0`–`#F0F0F0` to cut glare while keeping AA).
- Never color-alone for errors/selection/status: pair with icon + text + shape.

### 3.4 Layout & responsive

- Design 3 widths minimum (mobile ~360px, tablet ~768px, desktop ≥ 1280px); content reflows at 320 CSS px without 2-D scrolling (WCAG Reflow).
- Header/nav adapts (hamburger/bottom-bar), tap targets ≥ 44×44 px, no sideways scroll on mobile.
- Images: explicit `width`/`height` (CLS), `srcset`/`sizes`, modern formats (AVIF/WebP), lazy below the fold, hero preloaded (§9).
- Dark mode via token swap (`html.light` / `[data-theme]`), `color-scheme: dark light`, theme-color meta, View Transitions for the toggle where supported.

### 3.5 Iconography & media

- One icon family (e.g. Phosphor upstream, see local `icons.csv`), consistent 1.5–2px stroke, text labels for ambiguous icons.
- Decorative media gets `alt=""` / `aria-hidden`; meaningful media gets real alt text (scanners cannot judge sense — humans must).
- No auto-playing sound; motion honors `prefers-reduced-motion` (§6.3, §8).

---

## 4 — Design tokens & theming (Tailwind v4 era)

### 4.1 Three layers (Skills/design-system)

```
primitive → semantic → component
oklch(60% 0.16 250) → --color-primary-600 → --button-primary-bg
```

Name tokens identically in design specs and code (`color/primary/600` = `--color-primary-600`). Suggested files:

```
src/styles/
├── tokens/     colors.css spacing.css typography.css motion.css radius.css shadows.css
├── semantic/   colors.css spacing.css
├── components/ button.css card.css
└── app.css     (single import)
```

### 4.2 Tailwind v4 is CSS-first (the breaking change old AIs miss)

```css
/* v4: theme lives in CSS via @theme — NO tailwind.config.js */
@import "tailwindcss";
@theme {
  --font-sans: "Inter", system-ui, sans-serif;
  --color-brand-500: oklch(60% 0.16 250);  /* primary */
  --color-brand-600: oklch(50% 0.14 250);
  --radius-card: 12px;
}
```

```css
/* Even OKLCH lightness steps = consistent UI scale */
@theme {
  --color-brand-50: oklch(98% 0.01 250);
  --color-brand-300: oklch(80% 0.08 250);
  --color-brand-500: oklch(60% 0.16 250);
  --color-brand-700: oklch(40% 0.12 250);
  --color-brand-950: oklch(12% 0.06 250);
}
```

Copying v3 `tailwind.config.js` snippets into a v4 project fails silently. Check the version first.

### 4.3 shadcn/ui the right way

```bash
npx shadcn@latest init   # TypeScript, Tailwind v4, @/* alias
npx shadcn@latest add button card dialog form  # only what you use
```

Components consume semantic tokens (`bg-surface text-primary`), so dark mode = one `<html>` class toggle, zero component edits.

### 4.4 Agent workflow (local-first)

```
1. DESIGN_STACKS.md → identify skill + stack
2. Skills/README.md → confirm 1 skill (choice criteria)
3. Skills/<skill>/SKILL.md → that skill's workflow (that file only)
4. data/*.csv single lookup → concrete value (never whole data/ in context)
```

Local data before the web: `Skills/ui-ux-pro-max/data/` (79 styles, 192 palettes, 74 font pairings, 119 UX guidelines, 105+ icons, 17 motion presets, 25 chart types) + `Skills/design/references/design-routing.md`. External catalogs (21st.dev, KokonutUI, Skiper) only after local data fails.

---

## 5 — Frontend frameworks

### 5.1 Verified comparison (Aug–Sep 2026)

| | Astro 7.x | Next.js 16.x |
|---|---|---|
| Stable | 7.3.3 (Sep 2026, Vite 8) | 16.3.3 (Aug 2026, Turbopack) |
| Model | Static-first, islands opt-in (0–9 KB JS) | SSR-first, opt-in static (React runtime) |
| UI libs | React + Vue + Svelte + Solid + Lit | React only |
| Heavy Markdown | Sätteri (Rust, in core since Astro 7) | remark/MDX |
| npm/week · Stars | ~3.1 M · ~59.8 k | ~39 M · ~139.6 k |
| Wins | Content, SEO, CWV, 50–80% cheaper hosting | Dashboards, SaaS, auth, realtime, heavy state |

Hiring/ecosystem gravity favors Next; performance-per-byte favors Astro. Use each where revenue lives (content speed vs app logic).

### 5.2 Astro 7 — content-first

**Use for:** blog, docs, landing, marketing, portfolio. **Not for:** complex-auth dashboards.

```bash
npm create astro@latest -- --template minimal --typescript strict
npm run dev   # http://localhost:4321
```

```astro
---
// src/pages/index.astro — HTML-first, JS only in islands
import Hero from "../components/Hero.astro";
import Counter from "../components/Counter.jsx"; // React island
---
<Hero title="Istar" />
<Counter client:visible />
```

Typed content collections:

```ts
// src/content.config.ts
import { defineCollection, z } from "astro:content";
export const collections = {
  docs: defineCollection({ schema: z.object({ title: z.string(), date: z.string() }) }),
};
```

Ship `output: "static"` to any CDN. SSR only via adapter (`@astrojs/node|cloudflare|vercel`). Add Pagefind-style search for docs.

### 5.3 Next.js 16 — app-first (App Router rules that break old AIs)

**Use for:** SaaS, dashboards, auth portals, Server Actions, realtime. **Not for:** a static blog (paying runtime for nothing).

```bash
npx create-next-app@latest app --typescript --tailwind --eslint --app --src-dir
npm run dev   # http://localhost:3000
```

```tsx
// app/dashboard/page.tsx — Server Component by default (no "use client")
export default async function Page() {
  const data = await fetch("https://api…", { next: { revalidate: 60 } }).then(r => r.json());
  return <Table rows={data} />;
}
```

```tsx
// Only the interactive island is a Client Component
"use client";
export function Counter() { /* useState lives here */ }
```

```ts
// app/api/health/route.ts — Route Handler = your small API (outgrow it → §10 service)
export async function GET() { return Response.json({ ok: true }); }
```

```ts
// Server Action — mutation without hand-rolled API
"use server";
export async function createTask(form: FormData) { /* write DB, revalidatePath("/") */ }
```

Learn once: `fetch` cache options, route-level `revalidate`, `revalidatePath/Tag`, streaming + `loading.tsx`/`error.tsx` per segment.

### 5.4 React + Vite — SPA island / prototype

**Use for:** internal SPA, React prototype without SSR, an island later embedded via Astro `client:visible`. **Not the public SEO default.**

```bash
npm create vite@latest spa -- --template react-ts
```

### 5.5 Native HTML/CSS/JS — IstarClaw portal pattern

**Use for:** build-less multi-file landing, full control, vendored demos (see `ENCYCLOPEDIA_STACK.md` §4–§6: `portal/index.html + styles.css + app.js`, nginx :6790). **Not for:** stateful apps with auth/routing — Next/Astro earn their complexity there.

Portal runtime recipe: health `fetch` (cors/no-cors) → `localStorage HIST_KEY` → `<canvas class="spark">` + `div.uptime-bars` → `Ctrl+K` palette → View Transitions theme → Lenis + GSAP ScrollTrigger/SplitText + Rive.

### 5.6 SvelteKit / Nuxt — routing note

If the team is already Svelte/Vue, SvelteKit and Nuxt fill the same full-stack niche outside React with a lighter runtime. This repo standardizes on **Astro (content) + Next (apps) + native HTML (portal)**; Astro accepts Svelte/Vue components as islands, so migration can be incremental.

---

## 6 — Motion & animation (one engine + Lenis)

| Library | Version | Use for | NOT for | Setup |
|---|---|---|---|---|
| **Lenis** | 1.3.26 | Global smooth scroll, anchors, GSAP ScrollTrigger sync | Native scroll is enough | `new Lenis({ autoRaf: true })` |
| **GSAP** | 3.15 | Scroll storytelling, pinning, SplitText, Flip, scrub | Micro-interactions (CSS/Motion do) | `gsap.registerPlugin(ScrollTrigger, SplitText)` |
| **Rive** | @rive-app/canvas 2.41 | Stateful interactives (.riv toggles, spinners) | Static illustration | `new Rive({ src, canvas, autoplay: true })` |
| **Motion** | 13.1 | React: layout, AnimatePresence, springs/gestures | Static HTML | `<motion.div initial animate transition={{type:"spring"}} />` |
| **Anime.js** | 4.5 | Micro-interactions, timelines, scramble, SVG morph | Scroll-heavy scenes | Short timelines, never a second ScrollTrigger |

Reference demos vendored: `portal/demos/{gsap,lenis-rive,rive,motion,animejs}-demo.html` (`ENCYCLOPEDIA_STACK.md` §4.5/§6.2). Full decision table there.

### 6.1 Motion rules (UX-critical)

- **One primary engine + Lenis.** GSAP and Anime fighting over the same scroll = guaranteed jank.
- Duration/easing tokens (`--motion-fast: 120ms`, `--ease-out`), never magic numbers per component.
- UI feedback animations < 500 ms; scroll storytelling may run longer but skippable.
- Skeletons over spinners for content areas (layout-matched); spinners only for buttons/compact slots.

### 6.2 Reduced motion (non-negotiable)

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }
}
```

Plus: pause/stop controls on carousels, sliders, background video; no essential content conveyed by motion alone (WCAG Pause/Stop/Hide, Animation from Interactions).

---

## 7 — Forms (where UX is won or lost)

Prototype the *whole flow* (empty → focused → partial → invalid → submitting → success/failure), not just the empty form.

### 7.1 Layout & labels

- Single column, logical groups with section headings, whitespace doing the grouping work.
- **Persistent top-aligned labels** directly above inputs. Never placeholders-as-labels (they vanish, forcing recall; fail a11y).
- Placeholders = supplementary hints/examples only ("(XXX) XXX-XXXX"), sufficient contrast, clearly not real input.
- Request only proportionate info; easy low-friction questions first; disclose requirements (format, required) *before* submit.

### 7.2 Inputs & mobile

- Correct `type`/`inputmode`/`autocomplete` per field (`email`, `tel`, `numeric` PIN) → right keyboard + autofill + OTP auto-retrieval.
- Input masks for structured data (dates, cards, phones) prevent errors before they happen.
- 44×44 px minimum targets; sticky CTA on long mobile forms; thumb-reach placement.

### 7.3 Validation timing

- Validate **after the field loses focus** (on blur), never mid-keystroke. Clear the error instantly once fixed.
- Inline indicators at the field (red border + icon + message); positive reinforcement (green check) for met criteria.
- Preserve all valid input on failed submit. Never erase user work.

### 7.4 Error & success messages

```html
<!-- Good: specific + actionable + polite + field-associated -->
<p id="email-err" role="alert">Email needs an @ — try name@example.com.</p>
<input aria-describedby="email-err" aria-invalid="true" … />

<!-- Bad: vague, blaming, nowhere near the field -->
<p>Invalid input!!!</p>
```

- Success: prominent confirmation + next step ("Check your inbox to confirm") + receipt/undo where relevant.
- Security/privacy UX: modern bot defenses over aggressive CAPTCHA walls; OTP + passkeys for login; track drop-off analytics per field and iterate.

---

## 8 — Accessibility (WCAG 2.2 AA target)

State the target level (A/AA/AAA) — never claim "accessible" unqualified. Default target: **AA**.

| Principle | Means | Design checks |
|---|---|---|
| Perceivable | Users can perceive info & components | Text alternatives (decorative `alt=""`), 4.5:1 body / 3:1 large+UI contrast, captions where applicable, zoom + reflow survival |
| Operable | Users can operate & navigate | Full keyboard flow, visible focus never obscured, logical order, 44px targets, no precise-pointer-only gestures, pause/stop auto-content |
| Understandable | Labels, behavior, errors predictable | Meaningful labels, consistent nav, plain instructions, field-associated errors, no surprise behavior |
| Robust | Compatible with AT now & later | Semantic landmarks/headings/lists/tables, label↔control relationships, correct names/roles/values, screen-reader pass |

### 8.1 Ship checklist (manual — scanners catch ~1/3)

- [ ] Keyboard-only full flow, no mouse; no traps; visible focus on custom controls; skip links where apt.
- [ ] Contrast: 4.5:1 body, 3:1 large/UI; never color-alone for error/selection/status.
- [ ] Every input has label + instruction + associated error; `autocomplete` + programmatically determinable purpose.
- [ ] Meaningful link text out of context; logical headings/landmarks; sensible image alt.
- [ ] Reflow at 320 CSS px without 2-D scroll; 200%+ zoom usable; touch + keyboard + screen-reader pass.
- [ ] Motion honors `prefers-reduced-motion`, pause/stop provided, no vestibular triggers.
- [ ] Automated: Axe DevTools + Lighthouse + WAVE, then human keyboard + screen-reader review on the critical path.

Scale of neglect (WebAIM Million 2026): 95.9% of home pages had detectable WCAG 2 failures (avg 56.1 errors); low contrast 83.9%, missing alt 53.1%, missing labels 51% — six categories cover 96% of detections. The fixes are unglamorous and cheap.

---

## 9 — Performance (design requirement, not cleanup)

### 9.1 Thresholds (Google, 75th percentile, mobile + desktop segmented)

| Metric | Good | Needs work | Poor | Design response |
|---|---|---|---|---|
| LCP (loading) | ≤ 2.5 s | 2.5–4.0 s | > 4.0 s | Prioritize first-needed content; preload hero; inline critical CSS; kill render-blocking scripts/media |
| INP (interactivity) | ≤ 200 ms | 200–500 ms | > 500 ms | Cut main-thread JS; break long tasks; yield during interactions; shrink DOM |
| CLS (stability) | ≤ 0.1 | 0.1–0.25 | > 0.25 | Explicit dimensions on **all** media/ads/iframes; reserve dynamic slots; `font-display: swap` |

Passing all three correlates with ~24% lower bounce + organic gains. INP is the most-failed metric (~43% of origins) — it demands architecture, not tweaks.

### 9.2 Budgets (alert at 80% of Google thresholds)

| Budget | Target | Why |
|---|---|---|
| Total JS (compressed) | < 300 KB | Keeps main thread free for INP |
| Total CSS (compressed) | < 80 KB | Cuts render-blocking |
| Hero image | < 200 KB | LCP < 2.5 s |
| Total page weight | < 1.5 MB | Sub-3 s on 4G mobile |
| Internal guardrails | LCP < 2.0 s · INP < 150 ms · CLS < 0.05 | Buffer below Google lines |

Alert early: INP > 160 ms, LCP > 2.0 s, CLS > 0.08 — before the 28-day CrUX window bakes regressions into rankings.

### 9.3 Fix patterns

- **LCP:** preload LCP image (`fetchpriority="high"`), preconnect fonts/CDN, SSR the hero, defer the rest, compress (AVIF/WebP), inline critical CSS.
- **INP:** code-split + defer non-critical, `web-vitals` RUM (`onCLS/onINP/onLCP` → `sendBeacon`), break >50 ms tasks, virtualize long lists, audit third-party scripts first.
- **CLS:** dimensions everywhere, `aspect-ratio` boxes, reserved ad/embed slots, no late-injected content above the fold, swap-safe webfonts.

```js
// RUM in one snippet — measure what Google ranks
import { onCLS, onINP, onLCP } from "web-vitals";
function send(m) { (navigator.sendBeacon?.("/analytics", JSON.stringify(m))) || fetch("/analytics", { body: JSON.stringify(m), method: "POST", keepalive: true }); }
onCLS(send); onINP(send); onLCP(send);
```

Lab (Lighthouse/DevTools) for iteration, RUM (CrUX-style field data) for truth. ~1 s delay costs ~7% conversions — performance is UX with a dollar sign.

---

## 10 — Backend (minimal copy-paste recipes)

### 10.1 The transversal rule

```python
# FastAPI: async def + BLOCKING call blocks the whole event loop.
# async def → only non-blocking awaits. CPU-bound/sync → plain def (threadpool) or worker/queue.
```

Same in Node (event loop + `worker_threads`/queues for CPU work). Go has no async coloring — goroutines are real parallelism.

### 10.2 FastAPI — AI/ML & async REST default (Python)

```bash
pip install "fastapi>=0.115" "uvicorn>=0.32" "pydantic>=2.10" "httpx>=0.28" "tenacity>=8.5"
```

```python
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

class Item(BaseModel):
    name: str
    price: float

@app.get("/health")
def health(): return {"ok": True}

@app.post("/items", response_model=Item, status_code=201)
async def create(item: Item):  # one type = parse + validate + OpenAPI + 422
    return item
# Free docs: /docs (Swagger) + /redoc — always in sync (derived from code)
```

LLM streaming (SSE) + 429/503 retry via tenacity follows the `src/llm.py` + `src/openrouter.py` pattern (`ENCYCLOPEDIA_STACK.md` §2–§3). Top-level imports (`from config import …`, never `from src.config`), CORS without wildcard-with-credentials.

### 10.3 NestJS — structured TS backend

**Use when:** TS team, microservices, enterprise Node. **Not for:** a 2-endpoint prototype (Express suffices).

```bash
npm i -g @nestjs/cli && nest new api && cd api && npm run start:dev
```

```ts
// DI + modules = fast onboarding at 8+ engineers
@Controller("tasks") export class TasksController {
  constructor(private svc: TasksService) {}
  @Post() create(@Body() dto: CreateTaskDto) { return this.svc.create(dto); }
}
```

Runtime validation mandatory (TS types evaporate at runtime): `class-validator` + `ValidationPipe`, or Zod. Express 5 forwards async rejections to the error handler.

### 10.4 Django + DRF — dense CRUD with free admin

**Use when:** content/workflow-heavy, backoffice, day-one auth/admin/migrations. **Not for:** thin high-throughput microservice meshes.

The admin (define models → permissioned CRUD for free) is the most underrated backend feature — teams burn weeks rebuilding worse versions in React. Hardened defaults (parameterized ORM, autoescaped templates, CSRF, clickjacking) with a mature disclosure process.

### 10.5 Go (Gin/Fiber/Chi) — throughput & cost

**Use when:** gateways, telemetry ingestion, p99-driven paths, fleets where 20–120 MB RAM + single binary compound. **Not for:** MVPs without Go experience (hiring + explicitness kill speed).

```go
r := gin.Default()
r.GET("/health", func(c *gin.Context) { c.JSON(200, gin.H{"ok": true}) })
```

`net/http` + Chi is production-grade; Gin/Fiber are thin layers. Type-safe SQL via `sqlc` (generates Go from your SQL) over magic ORMs.

---

## 11 — Data

| Layer | Sensible pick | Notes |
|---|---|---|
| Relational | **Postgres** (Supabase for auth/storage/realtime in-box) | SQLite local/embedded only (`src/db.py` pattern) |
| TS ORM | Drizzle (SQL-first) or Prisma (DX + migrations) — one per project | — |
| Python ORM | SQLModel / SQLAlchemy + Alembic | Django ORM inside Django |
| Cache / rate-limit / sessions / queues | Redis | Size pools to your DB; Redis without limits is a pager |
| AI vectors | **pgvector in the same Postgres** | Separate vector service only at scale |
| Migrations | Alembic / Prisma Migrate / golang-migrate / Atlas | Never hand-SQL without versioning |

The N+1 rule: the framework is rarely your bottleneck — your queries are. Profile before rewriting (an unprofiled Django→FastAPI rewrite costs quarters and reintroduces fixed bugs).

---

## 12 — Auth & trust

| Need | Sensible pick | Trap |
|---|---|---|
| Next app auth | Auth.js (NextAuth) + OAuth + passkey/WebAuthn where apt | Hand-rolled localStorage sessions |
| API auth | Short-lived JWT + refresh + middleware RBAC | Eternal tokens, no rotation |
| Payments | Stripe (Paddle for merchant-of-record) | Touching card data yourself |
| TS validation | Zod/Valibot at the boundary (API bodies + forms) | `req.body as X` without a validator |
| React forms | React Hook Form + Zod resolver | Per-field manual state |
| HTML sanitizing (chat/markdown) | DOMPurify + marked + highlight.js (vendored in manager/web) | Raw `innerHTML` |
| Login UX | OTP + passkeys, autofill, friendly bot defense | Aggressive CAPTCHA walls |

---

## 13 — Deploy & infra

### 13.1 Per-type decisions

| Type | Sensible deploy | Alternative |
|---|---|---|
| Static content (Astro) | Cloudflare Pages / object CDN | Vercel if already there |
| Next SSR app | Vercel (edge, image opt, analytics) | Own Docker when control matters |
| Python/Node/Go API | Slim multi-stage Docker + compose (`app/worker/scheduler`, bridge net, `restart: unless-stopped`) | Serverless only if cold starts allow (Python 200–700 ms; full Nest DI >1.2 s → provisioned concurrency) |
| IstarClaw-style everything | **Cloudflare Tunnel + zero public ports** (§13.4) | Expose ports only with direct-TCP justification |

### 13.2 Docker (server) — verified IstarClaw pattern

```dockerfile
FROM python:3.12-slim AS build
COPY requirements.txt .
RUN pip install --prefix=/install -r requirements.txt
FROM python:3.12-slim
COPY --from=build /install /usr/local
COPY src/*.py ./
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/app
EXPOSE 6767
CMD ["sh", "-c", "python -m uvicorn main:app --host 0.0.0.0 --port 6767"]
```

### 13.3 Secrets & config

Single `.env` in `.gitignore`; load order `/opt/agent/.env → ./.env → <repo>/.env` (`src/config.py`). No `PANEL_TOKEN` → dev mode only. API binds `127.0.0.1` — never public directly.

### 13.4 Zero-port tunnel (live IstarClaw)

`istarclaw-vps` (remotely-managed): `istarcloud.uk→:6790, api→:6767, omni→:20128, sync→:8384, pterodactyl→:80`. Portal: `scp portal/* → /tmp → sudo mv /var/www/portal/ + nginx reload`. VPS gotchas: UniFi SSH may need VPN; post-build OOM → `docker builder prune -af`.

---

## 14 — Quality (gates before "done")

| Gate | Tooling | Bar |
|---|---|---|
| Lint/format | ruff + mypy (py, line-length 120), eslint + prettier (ts), PSScriptAnalyzer (ps1) | Changes > 20 lines |
| Tests | pytest / vitest + Playwright | Whenever they exist; else add one covering the change |
| Types | `mypy src manager` / `tsc --noEmit` | Typed TS/Python |
| UX audit (§14.1) | 5 passes, severity × effort ranked | Every user-facing change |
| A11y | Axe + Lighthouse + keyboard + screen reader (§8.1) | Every UI |
| Perf | Lighthouse ≥ 90, budgets §9.2, RUM wired | Content + app launches |
| Security | OWASP Top 10, no repo secrets, strict CORS, DOMPurify HTML | Pre-launch always |

### 14.1 Five-pass UX audit (per flow)

| Pass | Question | Time | Tools |
|---|---|---|---|
| 1. Scope | Which flow + which number moves | 2 h | Analytics, screen recording |
| 2. Heuristics | Nielsen's 10, screen by screen (§2.1) | 4 h | Own recording, notes |
| 3. Accessibility | Auto scan → keyboard → screen reader (§8.1) | 4 h | Axe, Lighthouse, WAVE |
| 4. IA & copy | Labels a stranger guesses? errors naming fixes? empty states working? buttons action-named? | 3 h | Browser, read-aloud pass |
| 5. Conversion | Step/field counts, rage/dead clicks, CWV, trust at decision point | 4 h | Clarity, Lighthouse, funnel data |

Rank every finding severity × effort; cheapest fixes ship first; taste debates stay out.

### 14.2 Pre-ship checklist

- [ ] Type detected (§1) + fitting stack chosen (§15 clean)
- [ ] Frontend: Astro (content) / Next (app) / Native (portal) — §5
- [ ] UX: 4 states designed (§2.2), nav oriented (§2.3), copy plain (§2.4)
- [ ] Visual: hierarchy → type → OKLCH color → responsive → dark mode — §3
- [ ] Tokens: 3 layers → Tailwind v4 `@theme` → used-only shadcn → local CSVs consulted — §4
- [ ] Motion: 1 engine + Lenis + reduced-motion — §6
- [ ] Forms: labels, timing, errors, mobile, preserved input — §7
- [ ] A11y AA pass (§8.1) · Perf budgets green + RUM (§9) · Backend validated at boundary (§10)
- [ ] Data migrated (§11) · Auth/payments un-hand-rolled (§12) · Deploy secret-free (§13)

---

## 15 — Anti-patterns (random stacking — DO NOT)

| # | Random | Fitting |
|---|---|---|
| 1 | Next.js for a static blog | Astro (near-zero JS, far cheaper hosting) |
| 2 | Astro for auth-heavy realtime SaaS | Next (RSC/Actions/middleware) |
| 3 | Unprofiled Django→FastAPI "performance" rewrite | Profile N+1 first; framework is rarely the bottleneck |
| 4 | Giant structureless Express | NestJS past ~2 devs / ~10 routes |
| 5 | Go MVP without Go experience | Team's language; Go at scale |
| 6 | `tailwind.config.js` in a v4 project | `@theme` in CSS (§4.2) |
| 7 | GSAP + Anime + Lenis fighting over one scroll | 1 engine + Lenis (§6) |
| 8 | `req.body as X` / unvalidated JSON | Zod / Pydantic at the boundary |
| 9 | `innerHTML` with user markdown | DOMPurify + marked |
| 10 | CORS `*` + credentials / public API port | Explicit origins + `127.0.0.1` + Tunnel |
| 11 | DB without versioned migrations | Alembic/Prisma/Migrate from day one |
| 12 | Decorating before hierarchy/states/a11y exist | §2→§8 before polish — polish lands harder on working flows |
| 13 | Placeholders as labels / mid-keystroke validation | Persistent labels + blur validation (§7) |
| 14 | Picking by synthetic benchmarks | Team + workload + hiring pool (§1) |

---

## 16 — Verified references (2026)

| # | Claim | Source | Date |
|---|---|---|---|
| 1 | No single winner; fit by language/team/workload; FastAPI 9.9%→14.8% biggest gainer; job-match matrix | resourcifi.com — backend frameworks compared | 2026-06-28 |
| 2 | FastAPI async Starlette+Pydantic + auto OpenAPI; `async def` + blocking lib trap; Express loop + workers; Go real parallelism; Django admin underrated + secure defaults | devpages.io — FastAPI vs Express vs Django vs Go | 2026-01-14 |
| 3 | Node ~49% usage; FastAPI ~15% fastest-growing (SO 2025); Spring regulated; DRF dense CRUD; Go latency-critical | appsentinels.ai — API frameworks 2026 | 2026-08-05 |
| 4 | Go/Rust infra, FastAPI ML-serving default, Spring Boot 3 enterprise, NestJS TS standardization; hiring + concurrency underweighted | techbriefed.com — backend frameworks 2026 | 2026-07-03 |
| 5 | Language first, framework second; 7-framework matrix with traps | byteledger.vizleo.com — backend frameworks 2026 | 2026-07-30 |
| 6 | Astro content-first zero-JS + Sätteri in core (Astro 7) vs Next app-first SSR/RSC/Actions; build data; when-each | cosmicjs.com — Astro vs Next.js | verified 2026-08-14 |
| 7 | Astro 7.3.3 + Next 16.3.3; 0–9 KB vs hundreds KB; 2–3× loads, 50–80% hosting; 39.1M vs 3.1M weekly downloads | tech-insider.org — Astro vs Next.js 2026 | 2026-06-04 |
| 8 | CWV thresholds: LCP ≤ 2.5 s, INP ≤ 200 ms, CLS ≤ 0.1, 75th percentile | Google Search docs + web.dev/vitals | current |
| 9 | INP most-failed (~43%); budgets JS<300KB CSS<80KB hero<200KB page<1.5MB; alert at 80%; +24% bounce when green | digitalapplied.com — CWV 2026 | 2026 |
| 10 | WCAG 2.2: 4 principles, 13 guidelines, A/AA/AAA; new criteria (focus obscured, target size, redundant entry, auth) | W3C TR/WCAG22 | 2024-12-12 |
| 11 | Designer starters: color-never-alone, link states, consistent nav, labeled fields, visible feedback, grouping, viewports, auto-content controls | W3C WAI — designing tips | current |
| 12 | Nielsen's 10 SaaS-translated + time-to-value + "so what/now what" + permission clarity; recognition-over-recall kills SaaS | dardesign.io — SaaS UX heuristics 2026 | 2026 |
| 13 | Nielsen ↔ WCAG 2.2 mapping per heuristic | rightbadcode.com — heuristics × WCAG 2.2 | 2026-02-13 |
| 14 | Hierarchy-before-decoration system: goals → hierarchy → prototype → real-user + AT testing → measure; full form-flow + 4-principle checks | umatechnology.org — web design practices 2026 | 2026-08-14 |
| 15 | 5-pass audit (scope→heuristics→a11y→IA/copy→conversion); WebAIM 2026: 95.9% pages fail, 56.1 errors avg; scanners catch ~1/3 | artofstyleframe.com — UX audit checklist | 2026-06-08 |
| 16 | Forms: semantic types, keyboard + visible focus, contrast, judicious ARIA; top labels; placeholders hint-only; blur validation; specific/actionable/polite errors; masks, defaults, autocomplete; loading/delight micro-interactions | layoutscene.com — form design 2026 | 2026-03-10 |
| 17 | Single column, persistent labels, no placeholder-labels, visible help, blur-not-premature validation, WCAG 2.2, mobile-first + autofill + sticky CTA, OTP/passkeys, anti-patterns list | designstudiouiux.com — form UX 2026 | 2026 |
| 18 | OKLCH scales in `@theme`, token file structure, identical design↔code naming, token-driven dark mode | maviklabs.com + thefrontkit.com — tokens × Tailwind v4 | 2026 |
| 19 | Semantic-only tokens scale to dark mode; off-white text range; test accents both modes; 4.5:1 AA | muz.li — dark mode design systems | 2026 |

> Offline → mark `⚠️ unverified (offline)`; never invent versions.

---

*Generated 2026-10-05 — web-first research (§16) + audited IstarClaw stack (`ENCYCLOPEDIA_STACK.md`) + local visual data (`DESIGN_STACKS.md`). Code format: `Code Format Standards.md`. TUI: `ENCYCLOPEDIA_TUI.md`.*
