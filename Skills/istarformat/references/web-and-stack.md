# Web and stack — choosing under IstarFormat

Distillate only. Canonical sources (repo-relative to hub root), verified to
exist at `IstarFormat/` root:

- `IstarFormat/ENCYCLOPEDIA_WEB.md` — full web architecture/stack selection
  (§1–§17). Read only the matching section.
- `IstarFormat/Stack-Web.md` — 30-second quick reference + copy/paste recipes.
- `IstarFormat/DESIGN_STACKS.md` — design-skill index, 22 UI stacks, web
  routing, local datasets.
- `IstarFormat/Stack-IstarClaw.md` — local IstarClaw architecture snapshot
  (verify against the target checkout before operating or copying recipes).
- `IstarFormat/ENCYCLOPEDIA_STACK.md` — older broad stack reference;
  historical context only, verify every claim against current sources.
- `IstarFormat/Web/README.md` — front door: local references, examples,
  provenance, host-provided MCP/browser tools.
- `IstarFormat/Web/LOCAL-RESOURCES.md`, `IstarFormat/Web/MCP-TOOLS.md` —
  source inventory/copy boundaries; current docs/search/browser workflow.

## First rule: the owning repo decides

1. Read the **target repo's** `AGENTS.md`/`README.md` first (hub root
   `AGENTS.md` § "Before changing anything"). Its manifests, lockfile,
   runtime, and deploy target beat every snapshot in this hub.
2. Then route: `IstarFormat/Web/README.md` → target product design system / Lab examples
   → `ENCYCLOPEDIA_WEB.md` matching `§` → `Stack-Web.md` recipes.
3. Mother rule (`Stack-Web.md`): **fit the rendering model and team first;
   add tools only to solve a real requirement.** Beauty rule: hierarchy →
   states → a11y → performance → polish. Polish on broken flows is
   polishing confusion.
4. Sibling product convention: write `<IstarClaw repo>` or the conceptual
   relative path `../IstarClaw`; never a machine-absolute path. Do not infer
   versions or commands from snapshots: inspect the checkout's manifests.

## 30-second stack decision (distilled from `Stack-Web.md`)

| Project shape | Default stack |
|---|---|
| One static page, no build needs | Semantic HTML + CSS + small progressive JS |
| Content / docs / blog | Astro (static-capable framework) |
| React full-stack app | Next.js or React Router framework mode |
| Vue / Svelte full-stack app | Nuxt / SvelteKit |
| Dashboard / SaaS | Existing full-stack framework; SSR/hybrid where it fits, SPA only when client routing materially helps |
| Client-only React/Vue/Svelte app | Vite + selected UI library; team owns router, data cache, SEO, deploy |
| AI API / LLM streaming | FastAPI + Pydantic + pgvector |
| CRUD + backoffice | Django + DRF (free admin) |
| p99 microservice | Go (Gin/Fiber) |
| 100% TS team | NestJS (tiny app: Next Route Handlers) |
| Build-less portal | Native HTML + browser APIs |

Invariants: static generation for mostly public content, SSR for per-request
data, hybrid per-route when both are needed. One package manager + one
lockfile, frozen install in CI. TypeScript for client code; validate
external JSON at runtime (schema at boundaries). No global store/router/
query cache until the app needs one. Motion: **1 engine** (+ Lenis only if
smooth scrolling is genuinely needed); content → native CSS or one engine.

API shape: REST + OpenAPI default when frontend/backend are independently
consumed; GraphQL only for graph-shaped multi-projection domains; typed RPC
only when client/server intentionally share one TS boundary. SSE for
server→client events, WebSockets for two-way live comms, both with limits,
reconnect, and auth rules.

## UX / quality non-negotiables (from `Stack-Web.md` + encyclopedia)

- **4 states everywhere:** empty (value + CTA) · loading (skeleton) · error
  (fix + preserved input) · success (next step).
- **Forms:** persistent top labels, blur validation, specific errors, 44px
  targets, `autocomplete`, native form + server validation.
- **Type/color:** ≤2 families, fluid scale, 45–75ch measure; OKLCH scales
  with semantic tokens; test **both** light and dark modes; never
  color-alone (≥4.5:1 body, ≥3:1 UI/large text).
- **Buttons:** action-named ("Save invoice"), one primary per view, visible
  focus, full keyboard operation.
- **Data/auth/deploy defaults:** Postgres (SQLite embedded/single-node);
  migrations + tested backups; object storage/CDN; Redis with TTL/limits;
  durable queue + idempotent workers; maintained auth library/provider,
  secure-cookie browser sessions, server checks every resource (CORS is not
  auth; CSRF for cookie mutations, CSP, rate/size limits, SSRF controls).
- **Budgets:** JS <300KB · CSS <80KB · hero <200KB · page <1.5MB ·
  LCP <2s, INP <150ms, CLS <0.05. Measure on target hardware before
  promoting a pattern.
- **Release gates:** unit → component → integration/contract → E2E;
  CI installs from lockfile, lint/typecheck/tests/build, isolated preview,
  smoke, deploy/health, rollback-ready.

## `ENCYCLOPEDIA_WEB.md` section map (read one §, never the whole file)

§1 decision trees/rendering · §2 UX foundations · §3 visual craft ·
§4 design tokens & theming · §5 frontend frameworks/toolchain ·
§6 motion & animation · §7 forms · §8 accessibility (WCAG 2.2 AA) ·
§9 performance · §10 backend/API contracts · §11 data · §12 auth & trust ·
§13 deploy & infra · §14 quality gates · §15 anti-patterns ·
§16 references (recheck volatile facts upstream) · §17 local resources.

Anti-pattern core (§15): random stacking — do not add a library because a
local skill mentions it; choose from the actual project's manifests
(`IstarFormat/Web/README.md` routing step 2). Local datasets to search *before* designing
from scratch: `DESIGN_STACKS.md` §3
(`Archive/IstarFormat-Skills-frozen-2026/ui-ux-pro-max/data/*.csv`: styles,
palettes, typography, UX guidelines, icons, motion presets, chart types,
per-stack CSVs) — search a single value, never load the dataset.

## IstarClaw layers (snapshot — verify in the target checkout)

Distilled from `IstarFormat/Stack-IstarClaw.md` (snapshot re-checked
2026-12-06; exact ranges live in the target manifests):

| Layer | Implementation | Source of truth in target |
|---|---|---|
| Cloud API | Python 3.12 + FastAPI + SQLite, `src/` (local/Docker port in snapshot) | its `AGENTS.md`, `requirements.txt`, `run.py` |
| Desktop app | Tauri 2 + Rust + React 18 + React Router + Vite 5; Tailwind 3.4; `app-desktop/` | `app-desktop/package.json`, Vite renderer config |
| Manager runtime | Python + FastAPI/Typer/Rich, headless local service manager | `manager/`, its `AGENTS.md` |
| Local AI agent | Python CLI/API mounted under manager (tools, planner, memory, skills) | `manager/agent/` |
| Web portal | Static HTML/CSS/JS under `portal/` — **not** a React app | `portal/index.html`, `styles.css`, `app.js` |
| API-served web | Static panel/setup/device pages under `src/web/`, `src/panel/` | `src/main.py`, `src/web/`, `src/panel/` |
| Registry | Node.js + Ajv | `registry/package.json` |
| Player | Separate web product, own Worker + static UI | `player/`, `player/worker/` |

Paths in the last column are relative to the `<IstarClaw repo>` checkout
(`../IstarClaw` here), not the hub; re-run `Test-Path` in that checkout
before relying on one, since the snapshot can lag the live repo.

Do not conflate the web surfaces: private `portal/` ≠ FastAPI-served
`src/web`+`src/panel` ≠ Tauri renderer (`app-desktop/src/renderer/`) ≠
optional Python/Jinja agent dashboard (`manager/agent/web/`) ≠ independent
Player UI. `OmniRoute/` is a separate gitignored service checkout, not an
app layer and not co-deployed; old Electron/PySide descriptions are retired
(desktop UI is Tauri). Safe local checks only, with deps already installed:
`pytest`, `npm --prefix registry run validate`,
`npm --prefix app-desktop run typecheck`, `npm --prefix app-desktop test`.
Those prove local state, never a cloud deployment; never copy env/credential
files, production hostnames, or deploy scripts into examples.

## Security note (IstarClaw VPS — no operational detail)

Hub root `AGENTS.md` ("Related repositories") and
`IstarFormat/Stack-IstarClaw.md` agree: the IstarClaw repo's own `AGENTS.md`
documents a security incident on its VPS, and the standing rule is **not to
reconnect to that VPS or reuse its credentials**. Read that notice in the
target repo before any operational work. This reference deliberately carries
no hosts, ports as targets, credentials, or runbook steps: the snapshot is a
local architecture reference, not deployment authorization.
