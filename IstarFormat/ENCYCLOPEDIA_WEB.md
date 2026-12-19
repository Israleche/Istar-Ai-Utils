---
title: ENCYCLOPEDIA_WEB — Pick the Right Stack, Ship Beautiful UX
description: Web stack selection, application architecture, frontend/backend technologies, security, testing, deployment, and local resource routing. Read by section (§1-§17), never whole.
version: 2.3.0
load-when: any web task (landing, docs, dashboard, SaaS, API, e-commerce); for 30-second setup use Stack-Web.md
---

# ENCYCLOPEDIA_WEB — Pick the Right Stack, Ship Beautiful UX

> **Version 2.3 — 2026-12-18** · Companion of `Stack-IstarClaw.md` (verified local stack snapshot), `DESIGN_STACKS.md` (local design skills + searchable data), and `Web/` (curated local sources).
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
| Static vs SSR vs SPA; select a frontend framework and toolchain | §1 and §5 |
| One motion engine, no jank | §6 Motion & animation |
| Forms users complete | §7 Forms |
| WCAG 2.2 AA compliance | §8 Accessibility |
| LCP ≤ 2.5s, INP ≤ 200ms, CLS ≤ 0.1 | §9 Performance |
| Backend framework and API contracts | §10 Backend |
| Relational, document, cache, queue, file, and vector storage | §11 Data |
| Sessions, OAuth, authorization, and security controls | §12 Auth & trust |
| Hosting runtimes, CI/CD, Docker, operations | §13 Deploy & infra |
| Test layers, quality gates, and pre-ship list | §14 Quality |
| What NOT to do | §15 Anti-patterns |
| Sources for every claim | §16 References |
| Local design assets, examples, and host tools | §17 Local resources |

---

## 1 — Decision trees (30 seconds)

### 1.1 The mother question: content or application?

```
Is the site THE content (read) or DOES things (interact)?
├── IS content (blog, docs, landing, marketing, portfolio)
│   └── → Static HTML or Astro (§5). Ship JS only for required interactions.
│       Exception: a React team or server-rendered requirement may favor a React framework.
└── DOES things (dashboard, SaaS, auth, realtime, heavy client state)
    └── → Use the team's full-stack framework, with SSR/hybrid where needed (§5).
        Exception: small internal client-only tool → Vite SPA if it simplifies delivery.
```

Then choose rendering per route (§1.4), runtime/data boundary (§5.7–§5.9), and
deployment target (§13). Treat framework and provider versions as volatile.

### 1.2 Backend matrix (2026 consensus: no winner, only fit)

Team skills + workload beat synthetic benchmarks. A shipped Django beats an unfinished Go every time.

| If your case is... | Pick | Why | Alternative |
|---|---|---|---|
| AI/ML API, agents, LLM streaming | **FastAPI** | Async ASGI + Python ecosystem (Torch/HF) + auto OpenAPI | Flask for a micro-prototype |
| Relational CRUD + backoffice + admin | **Django + DRF** | Admin/auth/ORM/migrations in the box; hardened security defaults | NestJS if the team is TS |
| TS end-to-end team, microservices | **NestJS** | DI + modules + structure that scales with headcount | Fastify for less ceremony |
| p99 latency / cost-per-instance rules | **Go (Gin/Fiber/Chi)** | Concurrency and deploy model can fit; profile the workload | Rust Axum if the team owns it |
| Existing Java / JVM organization | **Spring Boot** | Team libraries, JVM operations, and existing Spring integration | Do not add a JVM only for a simple page |
| Existing .NET / C# organization | **ASP.NET Core** | Mature web/API options with .NET tooling and deployment | Keep one runtime unless a service boundary earns another |
| Product CRUD with PHP or Ruby expertise | **Laravel or Rails** | Integrated web, DB, job, and convention-driven workflows | Select the ecosystem your team can maintain |
| Fast JS prototype, 2 endpoints | Express | Minimal and flexible | Migrate to NestJS past ~10 routes |
| Startup MVP, 1–3 devs | Whatever the team knows | Speed > theoretical throughput | Rails/Laravel if already there |

### 1.3 Data + deploy defaults

| Decision | Sensible default | Switch when |
|---|---|---|
| Relational DB | **Postgres** (Supabase for BaaS when its managed services fit) | SQLite for embedded and suitable single-node workloads |
| TS ORM | Drizzle (explicit) or Prisma (DX) — one per project | — |
| Python ORM | SQLModel / SQLAlchemy + Alembic | Django ORM inside Django |
| Cache / rate-limit | Redis or managed cache | Durable queue only when delivery semantics are sufficient |
| AI vectors | **pgvector in the same Postgres** | Dedicated vector service at scale |
| Content hosting | Cloudflare Workers static assets (Pages is legacy) / object CDN | Vercel if already on Next |
| App hosting | A managed runtime or container supported by the chosen framework | Pick edge/serverless only when runtime limits and APIs fit |

### 1.4 Choose the rendering and application model

| Requirement | Start with | Cost / constraint |
|---|---|---|
| One informational page, no data/build pipeline | Semantic HTML + CSS; add JS only for interaction | You own asset optimization and any build/test tooling you add |
| Public content, SEO, mostly stable pages | Static generation (Astro or a framework's static mode) | Build-time data; dynamic personalization belongs at an API/client boundary |
| Fresh per-request or user-specific HTML | Server rendering in a framework/runtime that supports it | Needs server capacity, caching rules, secrets management, and a compatible adapter |
| Authenticated, highly interactive app with low public SEO needs | SPA when client-side routing/state materially helps; otherwise use framework defaults | Client owns loading/error states, route access UX, data caching, and API coordination |
| Mixed public and private routes | Hybrid rendering, chosen per route where supported | More cache and invalidation states to test |
| Installability, offline use, background sync, or push is a requirement | Add a manifest for installability; add a service worker only for features that need it | Offline caching and update lifecycle create security, freshness, and testing obligations |

Do not equate "React" with "SPA" or "SSR": React is a UI library; its router/framework
and deploy adapter decide the application model. React's current docs recommend
starting with a framework for most production apps; use a build tool directly
when its constraints fit and the team accepts responsibility for routing, data,
rendering, and deployment choices. Select SSR/edge only after checking the
target runtime's supported APIs, request limits, regions, and data policies.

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
- No auto-playing sound; motion honors `prefers-reduced-motion` (§6.2, §8).

### 3.6 Modern CSS baseline (2026)

Native CSS now covers most layout/state work that older guides solved with JavaScript. Reach for these before adding a library:

| Feature | Use for | Support note |
|---|---|---|
| Container queries (`@container`) | Components adapt to their container, not the viewport | Baseline; set `container-type` on the wrapper |
| `:has()` | Parent/sibling styling from descendant state (`form:has(:invalid)`) | Baseline; the "parent selector" |
| Nesting | Component-scoped CSS without Sass | Baseline; keep nesting shallow |
| `oklch()` / `color-mix()` / `light-dark()` | Perceptual palettes, tints, theme-aware colors | `oklch`/`color-mix` baseline; `light-dark()` needs `color-scheme` |
| Scroll-driven animations (`animation-timeline`, `scroll()`/`view()`) | Progress bars, reveal-on-scroll without JS | Baseline newly available Oct 2026 (Firefox 159); still honor reduced motion |
| View Transitions (`view-transition-name`, `@view-transition`) | Route and element transitions | Same-document broadly supported; cross-document needs Chrome/Edge 126+, Safari 18.2+ (no Firefox) |
| `@starting-style` | Enter transitions for dialogs/popovers | Widely supported; pair with `transition-behavior: allow-discrete` |
| `text-wrap: balance` / `pretty` | Headline and paragraph wrapping | Progressive enhancement |
| `:user-valid` / `:user-invalid` | Validate after user interaction, not on load | Better than `:invalid` for forms (§7.3) |

---

## 4 — Design tokens & theming (Tailwind v4 era)

### 4.1 Three layers (../Archive/IstarFormat-Skills-frozen-2026/design-system)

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
/* v4: CSS-first theme via @theme */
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

Tailwind v4 does not automatically detect JavaScript config files. For legacy
compatibility, explicitly load one with `@config "../tailwind.config.js"` (path
relative to the stylesheet); `corePlugins`, `safelist`, and `separator` are not
supported. Prefer CSS-first configuration for new themes. v4 detects template
sources automatically; use `@source "../path"` for files it misses. Check the
[upgrade guide](https://tailwindcss.com/docs/upgrade-guide#using-a-javascript-config-file).

### 4.3 shadcn/ui the right way

```bash
npx shadcn@latest init   # TypeScript, Tailwind v4, @/* alias
npx shadcn@latest add button card dialog form  # only what you use
```

Components should consume semantic tokens (for example, `bg-surface text-primary`)
only after those tokens are defined in the theme. Map light/dark values centrally
so component styles do not need per-component color edits.

### 4.4 Agent workflow (local-first)

```
1. DESIGN_STACKS.md → identify skill + stack
2. ../Archive/IstarFormat-Skills-frozen-2026/README.md → confirm 1 skill (choice criteria)
3. ../Archive/IstarFormat-Skills-frozen-2026/<skill>/SKILL.md → that skill's workflow (that file only)
4. data/*.csv single lookup → concrete value (never whole data/ in context)
```

Local data before the web: `../Archive/IstarFormat-Skills-frozen-2026/ui-ux-pro-max/data/` (79 styles, 192 palettes, 74 font pairings, 119 UX guidelines, 105+ icons, 17 motion presets, 25 chart types) + `../Archive/IstarFormat-Skills-frozen-2026/design/references/design-routing.md`. External catalogs (21st.dev, KokonutUI, Skiper) only after local data fails.

---

## 5 — Frontend frameworks

### 5.1 Framework comparison by architecture

| Stack | Strong fit | Check before choosing |
|---|---|---|
| **Astro** | Content-led websites; static output with opt-in interactive islands | SSR needs a compatible adapter; keep islands limited to real interactions |
| **Next.js** | React full-stack apps using its routing, server/client boundaries, and server features | Know the deployed runtime and caching model; avoid client components when server rendering suffices |
| **React Router framework mode** | React apps wanting routing and server rendering without adopting Next-specific conventions | Verify adapter/platform support and its current framework-mode APIs |
| **SvelteKit** | Full-stack Svelte with SSR/prerendering and adapters | Choose the adapter for the target; account for runtime-specific APIs |
| **Nuxt** | Vue full-stack apps with hybrid rendering and Nitro deployment targets | Set per-route rendering deliberately; `ssr: false` gives up prerendered HTML benefits |
| **Vite + UI library** | Client-heavy internal tools, prototypes, or a deliberate SPA | You choose routing, data synchronization, SSR/SEO, and deployment; do not treat the bundler as a full-stack framework |
| **Native HTML/CSS/JS** | Small static pages, embedded pages, and strict no-build environments | Add a framework only when its routing, component, data, or build features pay for their runtime/tooling |

Framework capability is not a benchmark ranking. Check the team's existing skill,
hosting adapter, data model, SEO needs, migration cost, and maintenance horizon.

### 5.2 Astro — content-first

**Use for:** blog, docs, landing, marketing, portfolio. **Not for:** complex-auth dashboards.

```bash
npm create astro@latest my-site -- --template minimal --typescript strict
cd my-site
npx astro add react  # only if using the React island below
npm run dev   # http://localhost:4321
```

```astro
---
// src/pages/index.astro — HTML-first, JS only in islands
import Counter from "../components/Counter.jsx"; // React island
---
<h1>Istar</h1>
<Counter client:visible />
```

Create `src/components/Counter.jsx` as a default-exported React component before
using this island; omit the integration and island if React is not needed.

Typed content collections:

```ts
// src/content.config.ts
import { defineCollection } from "astro:content";
import { glob } from "astro/loaders";
import { z } from "astro/zod";
export const collections = {
  docs: defineCollection({
    loader: glob({ base: "./src/content/docs", pattern: "**/*.md" }),
    schema: z.object({ title: z.string(), date: z.string() }),
  }),
};
```

Place Markdown files with matching frontmatter in `src/content/docs/`. See
[content collections](https://docs.astro.build/en/guides/content-collections/)
and the [React integration](https://docs.astro.build/en/guides/integrations-guide/react/).

Ship `output: "static"` to any CDN. SSR only via adapter (`@astrojs/node|cloudflare|vercel`). Add Pagefind-style search for docs.

Current Astro (2026, v6+): Node 22.12+ (Node 18/20 dropped), Vite 7, Zod 4, `<ViewTransitions />` removed in favor of `<ClientRouter />`, and Content Layer collections (`content.config.ts` + loaders) are the standard API. `src/content.config.ts` and the `astro/zod` import shown above are already the current shape.

### 5.3 Next.js — app-first (App Router)

**Use for:** SaaS, dashboards, auth portals, Server Actions, realtime. **Not for:** a static blog (paying runtime for nothing).

```bash
npx create-next-app@latest app --typescript --tailwind --eslint --app --src-dir
cd app
npm run dev   # http://localhost:3000
```

```tsx
// src/app/dashboard/page.tsx — Server Component by default (no "use client")
export default async function Page() {
  const data = await fetch("https://api…", { next: { revalidate: 60 } }).then(r => r.json()); // fetch is uncached by default; opt in explicitly
  return <Table rows={data} />;
}
```

```tsx
// Only the interactive island is a Client Component
"use client";
export function Counter() { /* useState lives here */ }
```

```ts
// src/app/api/health/route.ts — Route Handler = your small API (outgrow it → §10 service)
export async function GET() { return Response.json({ ok: true }); }
```

```ts
// Server Action — mutation without hand-rolled API
"use server";
export async function createTask(form: FormData) { /* write DB, revalidatePath("/") */ }
```

Next.js 16 essentials (2026): Turbopack is the default bundler; `params`, `searchParams`, `cookies()`, and `headers()` are async only; `middleware.ts` was renamed `proxy.ts` (Node runtime); `next lint` was removed (run ESLint or Biome directly); caching is explicit (`cacheComponents` + `"use cache"`, `cacheLife`/`cacheTag`, `revalidateTag(tag, profile)`/`updateTag`); React Compiler 1.0 is opt-in via `reactCompiler: true`.
Learn once: async request APIs, cache profiles, `revalidatePath/Tag`, streaming + `loading.tsx`/`error.tsx` per segment.

### 5.4 React + Vite — SPA island / prototype

**Use for:** internal SPA, React prototype without SSR, an island later embedded via Astro `client:visible`. **Not the public SEO default.**

```bash
npm create vite@latest spa -- --template react-ts
```

### 5.5 Native HTML/CSS/JS — IstarClaw portal pattern

**Use for:** build-less multi-file landing and full control. The IstarClaw portal is a separate, historical example; verify its current checkout before reuse. **Not for:** stateful apps with auth/routing where a framework earns its complexity.

Historical IstarClaw portal pattern: health `fetch` → status visuals → command palette → theme transition; select motion libraries only when the target experience needs them.
For browser health checks, use a same-origin endpoint/proxy or a cross-origin
endpoint with appropriate CORS, then check the readable HTTP status and expected
health response. A cross-origin `no-cors` response is opaque (status `0`, no
readable body) and cannot prove health; see
[MDN Response.type](https://developer.mozilla.org/en-US/docs/Web/API/Response/type).

### 5.6 SvelteKit / Nuxt — routing note

If the team already uses Svelte or Vue, SvelteKit or Nuxt may reduce training and migration cost. Astro and Next are common local examples, not mandatory standards; Astro also supports framework islands where incremental integration is useful. SvelteKit pairs with Svelte 5 runes and Nuxt 4 uses an `app/` directory; follow current docs over older tutorials.

### 5.7 JavaScript, TypeScript, runtime, and package manager

| Decision | Rule |
|---|---|
| JavaScript vs TypeScript | Keep JS for a tiny script; prefer TypeScript when routes, data contracts, or multiple contributors make types useful. Types disappear at runtime: validate network, form, storage, and environment input. |
| Node.js vs Bun | Follow the runtime already declared by the repo and required by its framework/dependencies. Bun combines runtime/tooling/package management, but compatibility is project-specific; do not migrate only for install-speed claims. |
| npm / pnpm / Yarn / Bun | Preserve the existing package manager, `packageManager` field, and single lockfile. Do not mix lockfiles or install with a different manager in CI. |
| Workspaces / monorepo | Use package workspaces when the site shares versioned packages or build steps with other apps. A single page does not need Nx/Turborepo or a monorepo. |

CI should install from the committed lockfile in frozen/CI mode, then run the
same scripts developers use. Check the framework's current supported runtime
before creating or upgrading a project; do not copy a version number from this
guide.

### 5.8 Frontend architecture beyond the framework

| Layer | Start simply | Add a library when |
|---|---|---|
| Routing | Framework's router; no router for one page | Multiple route states, nested layouts, loaders, or navigation history need shared conventions |
| Server data | Framework loader/server fetch or native `fetch` | Client-side cache, invalidation, retries, optimistic updates, and synchronization become cross-screen concerns (e.g. TanStack Query) |
| Client state | Component state for local UI; URL for shareable filters/search | Shared state spans distant components; choose a small store and avoid duplicating server data into it |
| Forms | Native form + server validation | Complex client workflows need schema-based validation or controlled field orchestration |
| Styling | Native CSS/CSS Modules or the existing project convention | A utility/framework system solves a demonstrated consistency or scale problem; choose one approach, not competing global systems |
| Components | Native elements; existing design system | Need accessible, composed patterns. Distinguish copied source (shadcn-style) from installed/headless libraries and audit each package's license/API. |

Do not add a client data cache, global store, router, or component kit by default.
Each extra layer creates a second source of truth and an upgrade surface. TypeScript
interfaces do not validate JSON at runtime; use a schema validator at trust
boundaries and keep server authorization authoritative.

### 5.9 CMS, search, and third-party content

| Need | Choose | Guardrail |
|---|---|---|
| Editorial updates by non-developers | Git-backed content or a headless CMS | Compare draft/review workflow, preview, localization, export, and vendor exit path |
| Search over a small static corpus | Build-time index (e.g. Pagefind) | Avoid a hosted search service until freshness or scale requires it |
| Media uploads | Object storage + CDN, optionally signed upload URLs | Enforce type/size limits, malware/content checks where appropriate, and private/public access rules |
| External API data | Server-side proxy/BFF when credentials or policy require it | Never ship private API keys to browser bundles; handle quotas, timeouts, and data attribution |

Treat CMS and vendor choice as a data-portability decision: define export format,
backup cadence, rate limits, pricing trigger, and a fallback before production.

### 5.10 SEO, localization, and PWA capability

| Requirement | Technology work | Avoid |
|---|---|---|
| Search-engine discovery | Server/static HTML, per-route title/description/canonical metadata, sitemap/robots policy, correct status codes, structured data only when accurate | Client-only blank shell for public content; duplicated or fake structured data |
| Multiple locales | Locale-aware routes, translated metadata/content, language alternates, Unicode-safe search, `Intl` APIs for dates/numbers/currency | Translating only the visible strings or hard-coding date/currency formats |
| Install/offline/background/push | Manifest for installability; service worker for offline/background features; explicit cache/update strategy and platform checks | Adding a service worker to a marketing page without requirements, or assuming installability implies reliable offline support |

These are product and distribution requirements, not visual styling decisions.
Test crawled HTML, localized URLs and fallbacks, stale-cache recovery, and update
behavior where they apply.

---

## 6 — Motion & animation

| Library | Use for | Consider |
|---|---|---|
| **Lenis** | Optional smooth scroll, anchors, scroll synchronization | Native scroll is the default when it meets the experience |
| **GSAP** | Scroll storytelling, pinning, SplitText, Flip, scrub | CSS or Motion may suffice for small interactions |
| **Rive** | Stateful interactive animations (.riv) | A static illustration may not need a runtime |
| **Motion** | React layout, presence, springs and gestures; vanilla JavaScript animation and scroll | Choose the React or JavaScript API for the target stack |
| **Anime.js** | Micro-interactions, timelines, SVG animation | Avoid competing animation controllers on the same properties |

Check the target project's dependencies and current official docs before selecting
versions. IstarClaw demo paths refer to a separate project, not vendored demos in
this repository. See [Lenis](https://github.com/darkroomengineering/lenis) and
[Motion](https://motion.dev/docs) for current APIs.

### 6.1 Motion rules (UX-critical)

- **Expressive motion by default:** use purposeful transitions, gestures, and storytelling suited to the experience; honor individual reduced-motion preferences.
- Choose a primary engine where useful and avoid multiple controllers fighting over the same property. Lenis is optional, not a prerequisite for animation.
- Prefer CSS scroll-driven animations (`animation-timeline: scroll()`/`view()`) for simple scroll progress and reveals: they can run off the main thread. Add GSAP/Lenis only for pinning, scrubbing timelines, or smooth scroll.
- Duration/easing tokens (`--motion-fast: 120ms`, `--ease-out`), never magic numbers per component.
- Keep routine feedback responsive; expressive sequences and scroll storytelling can run longer when appropriate and should be skippable.
- Skeletons over spinners for content areas (layout-matched); spinners only for buttons/compact slots.

### 6.2 Reduced motion (non-negotiable)

Respect `prefers-reduced-motion: reduce`: replace large spatial movement and
parallax with restrained alternatives such as opacity, or disable them. Apply
the preference to CSS and JavaScript animations, including scroll smoothing;
respond to preference changes and preserve the final content and interaction
state. Test both modes. For Motion React, see
[accessibility](https://motion.dev/docs/react-accessibility).

Provide pause/stop controls where applicable for carousels, sliders and background
video; never convey essential content by motion alone (WCAG Pause/Stop/Hide,
Animation from Interactions).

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
| Operable | Users can operate & navigate | Full keyboard flow, visible focus never obscured, logical order, targets ≥ 24×24 px (AA 2.5.8; 44×44 on touch), no precise-pointer-only gestures, pause/stop auto-content |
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
| CLS (stability) | ≤ 0.1 | 0.1–0.25 | > 0.25 | Explicit dimensions on **all** media/ads/iframes; reserve dynamic slots; `font-display: swap` + metric-matched fallback |

Passing all three correlates with ~24% lower bounce + organic gains. INP is the most-failed metric (~43% of origins) — it demands architecture, not tweaks. INP replaced FID (retired 2024); report INP, not FID.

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
- **Navigation/lists:** Speculation Rules for prefetch/prerender where supported; `content-visibility: auto` for long below-fold sections.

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
pip install fastapi uvicorn pydantic httpx tenacity
```

Resolve compatible versions for the selected runtime, then record them in the
project's lockfile rather than treating this guide as a version source.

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

**Use when:** gateways, telemetry ingestion, or p99-driven paths where profiling shows Go's concurrency and deployment model fit. **Not for:** MVPs without Go experience (hiring + explicitness can outweigh benefits).

```go
r := gin.Default()
r.GET("/health", func(c *gin.Context) { c.JSON(200, gin.H{"ok": true}) })
```

`net/http` + Chi is production-grade; Gin/Fiber are thin layers. Type-safe SQL via `sqlc` (generates Go from your SQL) over magic ORMs.

### 10.6 API shape and contract

| Interface | Use when | Contract / operational requirement |
|---|---|---|
| REST + OpenAPI | Resource-oriented HTTP, public integrations, or separate frontend/backend teams | Describe request/response/error schemas; generate or validate clients where useful; define pagination, idempotency, and compatibility rules |
| GraphQL | Multiple clients need different projections from a connected domain graph | Schema governance, authorization at resolvers/data access, depth/cost limits, and query observability |
| Typed RPC (e.g. tRPC) | Frontend and server are intentionally one TypeScript system | Accept the language/runtime coupling; it is not a public cross-language API contract |
| SSE | Server-to-client events or token/status streaming | Reconnect behavior, event IDs, timeouts, and proxy buffering |
| WebSocket | Ongoing two-way low-latency messages | Authentication, origin checks, heartbeat, backpressure, reconnect, and message limits |

Use REST/OpenAPI as the interoperable default when the API must outlive or be
consumed independently from one frontend. Version behavior, not merely URLs:
keep stable error envelopes, additive changes where possible, and contract tests
for the generated and handwritten boundaries. CORS is a browser policy, not
authentication or server-side authorization.

---

## 11 — Data

| Layer | Sensible pick | Notes |
|---|---|---|
| Relational | **Postgres** (Supabase when its managed bundle is useful) | SQLite for local/embedded and suitable single-node workloads; not automatically "local only" |
| Document / key-value | Start with relational JSON/constraints or a key-value store only for access patterns that need it | Choose document DBs for schema/query/workload fit, not because the data is JSON |
| TS ORM | Drizzle (SQL-first) or Prisma (DX + migrations) — one per project | — |
| Python ORM | SQLModel / SQLAlchemy + Alembic | Django ORM inside Django |
| Cache / ephemeral coordination | Redis or a managed cache | Set TTLs, memory limits, eviction, and failure behavior; do not silently make a cache the source of truth |
| Queue / background work | A durable queue + worker appropriate to delivery guarantees | Idempotent jobs, bounded retries/backoff, poison-message handling, visibility, and monitoring; a cache is not automatically a durable queue |
| Files / uploads | Object storage + CDN | Database stores metadata and authorization; storage policy controls public/private access, size, and retention |
| AI vectors | **pgvector in the same Postgres** | Separate vector service only at scale |
| Migrations / recovery | Alembic / Prisma Migrate / golang-migrate / Atlas + tested backups | Version migrations, back up before risky changes, and rehearse restore/retention—not only backup creation |

The N+1 rule: the framework is rarely your bottleneck — your queries are. Profile before rewriting (an unprofiled Django→FastAPI rewrite costs quarters and reintroduces fixed bugs).

---

## 12 — Auth & trust

| Need | Sensible pick | Trap |
|---|---|---|
| Browser login | Maintained framework-compatible auth library or identity provider; secure `HttpOnly`, `Secure`, `SameSite` cookies for sessions | Hand-rolled password/session storage or bearer tokens in `localStorage` |
| API auth | Server sessions for first-party web apps; OAuth 2.0/OIDC access tokens for delegated/service APIs when warranted | Treating JWT as a default, unrevocable session, or authorization decision |
| Payments | Stripe (Paddle for merchant-of-record) | Touching card data yourself |
| TS validation | Zod/Valibot at the boundary (API bodies + forms) | `req.body as X` without a validator |
| React forms | React Hook Form + Zod resolver | Per-field manual state |
| HTML sanitizing (chat/markdown) | Render Markdown and apply any HTML-producing transforms, then sanitize with DOMPurify immediately before HTML insertion | Raw `innerHTML` or changing sanitized markup afterward |
| Login UX | OTP + passkeys, autofill, friendly bot defense | Aggressive CAPTCHA walls |

Authorization is checked on the server for every resource/action; hiding a UI
control is not access control. For cookie-authenticated mutations, apply the
framework's CSRF protection and verify origin policy. For bearer tokens, follow
the current OAuth security guidance, keep access tokens short-lived, and plan
refresh rotation/revocation and secure storage. Add CSP, input/output limits,
rate limits, SSRF defenses for server-side URL fetches, and dependency/secret
scanning according to the threat model. CORS restricts browser reads; it does
not protect an endpoint from direct HTTP clients.

Marked does not sanitize its output. Run syntax highlighting or other HTML
transformations before the final sanitization; modifying sanitized markup or
passing it to a mutating library can undo the protection. Use a maintained
sanitizer configured for the actual HTML sink. See
[Marked](https://marked.js.org/) and [DOMPurify](https://github.com/cure53/DOMPurify#is-there-any-foot-gun-potential).

Minimum production headers (adapt to the app; CSP is the one that needs real work):

```http
Content-Security-Policy: default-src 'self'; script-src 'self' 'nonce-<per-response>'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'
Strict-Transport-Security: max-age=63072000; includeSubDomains
X-Content-Type-Options: nosniff
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: camera=(), microphone=(), geolocation=()
```

Serve CSP with per-response nonces or hashes instead of `unsafe-inline`; add `Cross-Origin-Opener-Policy`/`Cross-Origin-Resource-Policy` when the threat model needs isolation.

---

## 13 — Deploy & infra

### 13.1 Per-type decisions

| Workload | Deployment shape | Verify before committing |
|---|---|---|
| Static output | CDN/static hosting | Redirects, headers, cache invalidation, preview builds, and form/API requirements |
| SSR/full-stack app | Framework-supported managed runtime or container | Node vs edge API compatibility, request duration/body limits, memory, regions, streaming, and cache behavior |
| API / worker / scheduler | Container, managed app runtime, or serverless functions | Long-running work belongs in a worker/queue; measure cold starts and concurrency limits |
| Existing private service | Use its approved network boundary; zero-trust tunnel may fit IstarClaw's deployment model (§13.4) | This is a product-specific pattern, not a universal hosting recommendation |

Avoid choosing a platform from its framework badge alone. Test the actual
adapter/build output; record data region, portability, logs, quotas, cost trigger,
backup/export, and rollback path.

### 13.2 Docker (generic Python API example)

```dockerfile
FROM python:3.14-slim AS build
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.14-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY --from=build /install /usr/local
RUN useradd --create-home --uid 10001 app
COPY --chown=app:app src/ ./
USER app
EXPOSE 6767
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "6767"]
```

Use a maintained base image compatible with the project, pin it according to
the organization's image-update policy, and scan the resulting image. Add a
container healthcheck only when its probe is implemented and meaningful.

### 13.3 Secrets & config

Keep local secrets out of version control; commit only a redacted `.env.example`.
In production, use the hosting platform's secret store or an approved secret
manager, grant least privilege, rotate credentials, and validate required config
at startup. Never expose private values through client-visible environment
prefixes or build-time public bundles. Bind and expose services according to the
approved network architecture; do not assume loopback or a tunnel is the
universal deployment model.

### 13.4 Private-service tunnel pattern

An outbound zero-trust tunnel can expose a private service without opening an
inbound port when the product's threat model and provider fit it. It still needs
identity/access policy, origin protection, audit logs, secret handling, health
monitoring, and a tested recovery path. For IstarClaw-specific architecture,
read `Stack-IstarClaw.md` and the current target checkout; this is not a generic
deployment recipe.

### 13.5 CI/CD, release, and observability

1. Pin the runtime/package manager and install from the committed lockfile in CI.
2. Run lint, typecheck, unit/integration/contract tests, and production build.
3. Create an isolated preview; smoke critical routes and authorization boundaries.
4. Apply backward-compatible DB migrations with a rollback/forward-fix plan; deploy the app and verify health before shifting traffic.
5. Keep a known-good artifact and a tested rollback path. Never make deployment depend on an unreviewed local build.

Production operations need structured logs without secrets, request/error metrics,
traces where service boundaries justify them, health/readiness checks, alert
ownership, and a user-visible failure strategy. Add privacy-respecting RUM only
when it answers a defined question; measure Core Web Vitals from field data (§9).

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
| Security | OWASP guidance, no repo secrets, server authorization, CSP/CSRF/rate limits, safe HTML | Pre-launch always |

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

- [ ] Type detected (§1) + fitting stack chosen; §15 anti-patterns reviewed
- [ ] Frontend: rendering model and framework fit the project and team — §§1, 5
- [ ] UX: 4 states designed (§2.2), nav oriented (§2.3), copy plain (§2.4)
- [ ] Visual: hierarchy → type → OKLCH color → responsive → dark mode — §3
- [ ] Tokens: define the needed semantic values in the project's styling system; use Tailwind or shadcn only if selected — §4
- [ ] Motion: expressive where appropriate, no competing controllers, optional Lenis, reduced-motion supported — §6
- [ ] Forms: labels, timing, errors, mobile, preserved input — §7
- [ ] A11y AA pass (§8.1) · Perf budgets green + RUM (§9) · Backend validated at boundary (§10)
- [ ] Data migrated (§11) · Auth/payments un-hand-rolled (§12) · Deploy secret-free (§13)

### 14.3 Test layers and what each proves

| Layer | Test | Example tools | Proves / does not prove |
|---|---|---|---|
| Unit | Pure functions, schema rules, reducers, utilities | Vitest / pytest | Fast local logic; not integration with a real browser or DB |
| Component | Rendered interaction, accessible names, validation, focus | Testing Library + DOM environment | Component behavior; not layout fidelity across actual browsers |
| Integration / contract | API, DB repositories, queues, generated clients, auth policies | Framework test client, isolated DB, OpenAPI validation | Boundaries cooperate; not production scale |
| End-to-end | Critical user flows against a running build | Playwright across Chromium/Firefox/WebKit as needed | User-visible paths; avoid brittle implementation selectors |
| Accessibility | Automated rules plus keyboard, zoom, and assistive-technology checks | axe-core / Lighthouse + manual review | Finds classes of issues; no scanner certifies WCAG conformance |
| Performance | Production build budgets and field metrics | Lighthouse / Web Vitals RUM | Lab regressions plus real user experience; do not confuse one score with full quality |

Mock external services at unit level; keep a smaller integration/contract suite
against realistic schemas and an isolated database. E2E should cover the few
flows that would block the user or revenue. Test failure, retry, permissions,
empty states, migration compatibility, and browser console/network errors—not
only the happy path.

---

## 15 — Anti-patterns (random stacking — DO NOT)

| # | Random | Fitting |
|---|---|---|
| 1 | Next.js for a static blog | Astro (near-zero JS, far cheaper hosting) |
| 2 | Astro for auth-heavy realtime SaaS | Next (RSC/Actions/middleware) |
| 3 | Unprofiled Django→FastAPI "performance" rewrite | Profile N+1 first; framework is rarely the bottleneck |
| 4 | Giant structureless Express | NestJS past ~2 devs / ~10 routes |
| 5 | Go MVP without Go experience | Team's language; Go at scale |
| 6 | Assuming Tailwind v4 auto-detects a legacy JS config | CSS-first `@theme` or explicit `@config` with compatibility limits (§4.2) |
| 7 | Animation controllers fighting over the same properties or scroll | Coordinate one primary engine; use Lenis only when needed (§6) |
| 8 | `req.body as X` / unvalidated JSON | Zod / Pydantic at the boundary |
| 9 | Injecting unsanitized user Markdown or mutating sanitized HTML | Render and transform, then sanitize for the HTML sink (§12) |
| 10 | Treating CORS as authentication / wildcard credentialed access / unbounded public endpoint | Enforce server authz; configure browser origins narrowly; add limits and the correct network boundary |
| 11 | DB without versioned migrations | Alembic/Prisma/Migrate from day one |
| 12 | Decorating before hierarchy/states/a11y exist | §2→§8 before polish — polish lands harder on working flows |
| 13 | Placeholders as labels / mid-keystroke validation | Persistent labels + blur validation (§7) |
| 14 | Picking by synthetic benchmarks | Team + workload + hiring pool (§1) |

---

## 16 — References (recheck volatile details)

| # | Claim | Source | Date |
|---|---|---|---|
| 1 | React production apps: use a framework for integrated routing/data/rendering, or a build tool when you intentionally compose those layers; Create React App is deprecated for new apps | [React: Creating a React App](https://react.dev/learn/creating-a-react-app) | checked 2026-11-26 |
| 2 | Static/prerendered, server-rendered, and hybrid rendering are framework/runtime choices; adapters and target compatibility matter | [Astro](https://docs.astro.build/en/guides/on-demand-rendering/), [Next.js](https://nextjs.org/docs/app), [SvelteKit adapters](https://svelte.dev/docs/kit/adapters), [Nuxt rendering](https://nuxt.com/docs/4.x/guide/concepts/rendering) | checked 2026-11-26 |
| 3 | Vite is a build tool; SvelteKit/Nuxt are frameworks; check the current runtime requirement before creating a project | [Vite](https://vite.dev/guide/), [SvelteKit](https://svelte.dev/docs/kit), [Nuxt](https://nuxt.com/docs) | checked 2026-11-26 |
| 4 | Use a machine-readable API contract for documentation, validation, generated clients, and mocks; select GraphQL or typed RPC only for their specific coupling/query needs | [OpenAPI learning](https://learn.openapis.org/), [GraphQL](https://graphql.org/learn/) | checked 2026-11-26 |
| 5 | Use test layers intentionally; Playwright supports isolated cross-browser projects and Vitest integrates with Vite | [Playwright](https://playwright.dev/docs/best-practices), [Vitest](https://vitest.dev/guide/) | checked 2026-11-26 |
| 6 | Preserve one package manager/lockfile and use frozen CI installs for reproducible dependency resolution | [pnpm](https://pnpm.io/cli/install), [Bun](https://bun.sh/docs/pm/lockfile) | checked 2026-11-26 |
| 7 | Apply current web application security controls; CORS does not replace authorization and token guidance must fit the client type | [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/), [OAuth 2.0 Security BCP](https://www.rfc-editor.org/rfc/rfc9700.html) | checked 2026-11-26 |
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
| 20 | Next.js 16: Turbopack default, async request APIs, `proxy.ts` replaces `middleware.ts`, explicit caching (`cacheComponents`/`use cache`), React Compiler opt-in, `next lint` removed | [Next.js 16 upgrade guide](https://nextjs.org/docs/app/guides/upgrading/version-16) | checked 2026-12-18 |
| 21 | Astro v6 dropped Node 18/20 (Node 22.12+), upgraded to Vite 7 and Zod 4, removed `<ViewTransitions />` | [Astro: Upgrade to v6](https://docs.astro.build/en/guides/upgrade-to/v6/) | checked 2026-12-18 |
| 22 | React Compiler 1.0 stable: automatic memoization at build time | [React Compiler v1.0](https://react.dev/blog/2025/10/07/react-compiler-1) | checked 2026-12-18 |
| 23 | Scroll-driven animations are Baseline newly available since Firefox 159 (Oct 2026); container queries, `:has()` and nesting are already widely supported | [web.dev: New to the web platform in October](https://web.dev/blog/web-platform-10-2026), [Can I use](https://caniuse.com/wf-scroll-driven-animations) | checked 2026-12-18 |
| 24 | WCAG 2.2 AA target size is 24×24 CSS px (2.5.8, spacing exceptions); 44×44 is Enhanced (2.5.5, AAA) and mobile best practice | [W3C: Understanding 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html) | checked 2026-12-18 |
| 25 | Cloudflare recommends Workers static assets for new static sites; Pages is legacy | [Cloudflare Workers static assets](https://developers.cloudflare.com/workers/static-assets/) | checked 2026-12-18 |

> Offline → mark `⚠️ unverified (offline)`; never invent versions.

## 17 — Local resources (Istar Format)

Istar Format includes a curated local web library. Use it as a starting point,
not as an authority that overrides the target project's implementation:

| Need | Local source |
|---|---|
| Select a design or implementation skill | `../Archive/IstarFormat-Skills-frozen-2026/README.md` |
| Search local styles, palettes, UX guidance, icons, and stack rules | `../Archive/IstarFormat-Skills-frozen-2026/ui-ux-pro-max/data/` |
| Review motion/component integration workflows | `../Archive/IstarFormat-Skills-frozen-2026/` skills for GSAP, Lenis, Motion, Anime.js, Rive, Spline, and component sources |
| Run a local static example | `Proyectos-Web-de-Ejemplo/README.md` |
| Review local source projects, provenance, and reuse boundaries | `Web/LOCAL-RESOURCES.md` |
| Use host-provided docs/search/browser tools | `Web/MCP-TOOLS.md` |

Runnable upstream snapshots now include a Vite + TypeScript baseline, the
official Astro blog example, and an agent-oriented static blog generator. Read
each project's `ISTAR-README.md` for its pinned commit, license, runtime, and
asset/network caveats. These are reference snapshots, not audited production
dependencies. `Web/LOCAL-RESOURCES.md` also links current official standards,
learning material, tools, and providers; check project-specific terms and
asset licenses before use.

The imported skill files are snapshots and do not auto-update. Library APIs,
versions, component availability, and MCP access change: check current
upstream documentation before implementation. Component-source skills explain
discovery/copy-in workflows; they do not bundle those third-party libraries.

IstarCloud has multiple web surfaces (static portal, API-served panel/setup,
Tauri React renderer, and separate Player). Confirm which surface is being
changed before applying a framework or design-system recipe.
IstarClaw-specific snippets and paths in §§3–13 are historical examples, not
current architecture or operational instructions. Verify them against
`Stack-IstarClaw.md` and the target checkout before reuse.

---

*Web-first research began 2026-10-05; local resources added 2026-11-25; architecture and technology coverage expanded 2026-11-26; modern web stack refreshed 2026-12-18. Consult the verified local stack snapshot (`Stack-IstarClaw.md`) and local visual data (`DESIGN_STACKS.md`). Code format: `Code Format Standards.md`. TUI: `ENCYCLOPEDIA_TUI.md`.*
