---
name: istarformat
description: "Meta-skill and router for the whole IstarFormat framework (/istarformat): Istar house format for web frontend (Web/), backend/API and stack choices, motion, design tokens and the Design Lab, PowerShell TUI/banners, and the Test-RepoDocs checker. Use when the task has an explicit Istar surface: IstarFormat/ docs or examples, Frontend/ or IstarCloud tokens, a web stack decision, or a new/modified PS1/TUI in house style; it loads the canonical docs and sister skills instead of rediscovering them. Not for code-format-only or TUI-only matching →istar-code-format; not for live setup inventory, what exists on this machine, or agent/model choice →istar-ops; not for generic frontend design with no Istar surface →frontend-design."
---

# istarformat — meta-skill router for the IstarFormat framework

Invoke as `/istarformat`. This skill is a **router + operational distillate**,
not a copy of the framework documents. When this skill and a canonical
document disagree, the canonical document wins and this skill should be fixed.

- **Canonical source (always wins):** `IstarFormat/AGENTS.md` (reading
  contract, task routing, non-negotiables, anti-slop principles, verification)
  plus the documents it routes to (`IstarFormat/Code Format Standards.md`,
  `IstarFormat/ENCYCLOPEDIA_WEB.md`, `IstarFormat/ENCYCLOPEDIA_TUI.md`,
  `IstarFormat/DESIGN.md`, `IstarFormat/Stack-Web.md`,
  `IstarFormat/Stack-IstarClaw.md`, `IstarFormat/Web/README.md`,
  `IstarFormat/Frontend/README.md`). Paths are relative to the hub root
  unless a row says otherwise.
- **Disambiguation:** `istarformat` (this skill) routes the *whole* framework:
  web, design, tokens, stack, PS1/TUI examples, checker, agents. The sister
  skill `istar-code-format` covers *code format and TUI only*. If the task is
  only "match this project's code format", use `istar-code-format`; if the
  task touches web, design, tokens, agents or verification, use this skill.
  `istar-ops` owns live machine state (what agents, skills, MCP tools or
  models exist here); use it when the question is inventory, not
  web/format work.

## 1. When to invoke

Invoke `/istarformat` whenever the task touches any of:

- `IstarFormat/` docs, examples, or house conventions, in any form.
- Web design or UI work: pages, dashboards, landings, components, motion,
  states, accessibility passes, or reviews of an existing surface.
- The Design Lab (`IstarFormat/Proyectos-Web-de-Ejemplo/Istar-Design-Lab/`)
  or any pattern copied/adapted from it.
- Design tokens, theming, `IstarFormat/DESIGN.md`, or the vendored Cloud
  snapshot under `IstarFormat/Frontend/`
  (`IstarFormat/Frontend/web/shared/tokens.css`).
- Choosing or reviewing a web stack, including the IstarClaw sibling product.
- New or modified PowerShell scripts, TUIs, banners, or ASCII art in house
  style.
- Editing docs that the checker guards (`IstarFormat/Test-RepoDocs.ps1`), or
  any "is this done?" verification question inside the hub.
- Choosing an Istar agent or a curated hub skill for web/format work.

Do not invoke it for unrelated backend-only, data, or infrastructure work with
no Istar surface, unless the task explicitly asks for the framework. Even
then, prefer the owning repo's own `AGENTS.md`/`README.md` first (see §3).

## 2. Non-negotiables (distilled; canonical text wins)

1. **One canonical source per concept.** Priority order from
   `IstarFormat/AGENTS.md` §0: (1) example files in `IstarFormat/`,
   (2) that `AGENTS.md` + `Code Format Standards.md`, (3) language/framework
   conventions, (4) generic best practices. Design Lab examples win for
   *experimental patterns only*; they never override the destination
   product's live design system. When the web contradicts memory on versions
   or APIs, the web wins.
2. **Load minimally.** Context strategy: names → grep → sections → full file.
   Encyclopedias are read by matching `§`, never whole. The task-routing
   table in `IstarFormat/AGENTS.md` §2 says what to load and what to skip per
   task type; follow it before loading anything else.
3. **Live palette is green; lavender is superseded.** The current Cloud
   accent is the sage/green token set (`#bdcea4` dark, `#486443` light) in
   `IstarFormat/Frontend/web/shared/tokens.css`, normative via
   `IstarFormat/DESIGN.md`. The lavender accent in the vendored v2.1 document
   (`IstarFormat/Frontend/docs/WEB-DESIGN-SYSTEM.md`, banner: "Palette
   superseded") is historical only: do not copy its accent values. Three
   token universes stay separate: Lab tokens, Cloud vendored tokens, and the
   `DESIGN.md` agent contract (see `references/design-system.md`).
   Recheck before copying: grep `IstarFormat/AGENTS.md` and
   `IstarFormat/Frontend/web/shared/tokens.css` (normative via
   `IstarFormat/DESIGN.md`) for the canonical palette source; it wins over these pins.
4. **Anti-slop is a mandatory gate for UI work.** Canonical skill:
   `Skills/antislop/SKILL.md`; principles restated in `IstarFormat/AGENTS.md`
   §3 ("Anti-slop principles") and `IstarFormat/DESIGN.md`. Resolve its mode
   (`during` vs `after`) by explicit session choice, else saved global
   preference, else ask; do not re-ask per surface. Every visual/copy
   technique needs a one-line purpose (hierarchy, identity, or readability).
   Before delivering UI work, run the antislop **Delivery Gate** and report
   PASS/FAIL per applicable rule with concrete evidence; fix any FAIL and
   re-run, never ship a FAIL. Apply the **swap test**: if swapping logo and
   product name leaves the design feeling the same, it is too generic: start
   over. No fabricated stats, testimonials, logos, or features; no generic
   CTAs or marketing buzzwords; no em dashes in agent-written copy.
5. **Paths and secrets.** Repo-relative paths only, never machine-absolute
   ones (`IstarFormat/...`, `Skills/...`, `../IstarClaw`, or
   `<IstarClaw repo>` when the exact checkout is unknown); global scope, git
   and security rules are not restated here (user OpenCode `AGENTS.md`).
   Never commit secrets, keys, tokens, or `.env` files.
6. **PowerShell house rules.** `.ps1` is always UTF-8 **with BOM** (`.md`/
   `.txt`/`.csv` without); `[CmdletBinding()]` + `param()`;
   `$ErrorActionPreference = 'Stop'`; `Verb-Noun` PascalCase functions;
   4-space indent. Explicit `try/catch`, never a silent empty `catch {}`:
   catches carry evidence (e.g. `Write-Verbose` with the failing context);
   the only exception is a documented console-capability probe (cursor,
   RawUI, `chcp`, VT detection) where the catch carries a comment saying so.
   Remote-code execution and self-update are forbidden in new code except
   the narrow marked official-installer exception already present in the
   examples (exact marker comment ≤4 lines before execution, visible warning
   first, self-update validates the downloaded temp file before replacing).
   Full detail: `references/ps1-tui-examples.md`.
7. **Verification before "done": minimum V1+V3, checker included.**
   V1 syntax (`.ps1` must parse with zero errors; `.md` frontmatter valid),
   V3 project tests where they exist. Inside this hub, also run
   `IstarFormat/Test-RepoDocs.ps1` for docs/example changes and
   `scripts/verify.ps1` before committing (exact commands and levels in
   `references/checker-and-verify.md`). Logic changes without tests need a
   real smoke test or an explicit statement that none was run. "Should work"
   is not "works": report what was actually run, with counts.
8. **Documentation-first, consistent in the same change.** Read the owning
   repo's `AGENTS.md`/`README.md` before touching it; keep docs and code
   consistent in the same iteration; tables over prose; do not create new
   documentation files unless asked. For IstarClaw specifically, its own
   `AGENTS.md` documents a VPS security incident: **do not reconnect to that
   VPS or reuse its credentials** (hub `AGENTS.md`, "Related repositories").

## 3. Work loop

1. **Inspect the owning repo's docs first.** Hub: `AGENTS.md` (navigation),
   then the owning component's `AGENTS.md`/`README.md`. IstarFormat:
   `IstarFormat/AGENTS.md`, then only the routed section/file. Target product
   (e.g. IstarClaw): its own `AGENTS.md`, manifests, and lockfile beat any
   snapshot in this hub.
2. **Decide with the routed document, not from memory.** Stack choice from
   `IstarFormat/Stack-Web.md` / `ENCYCLOPEDIA_WEB.md` matching `§`; design
   from `IstarFormat/DESIGN.md` + `IstarFormat/Web/README.md` (+ Design Lab agent map for
   experimental patterns); PS1 from `Mini-Tui-Starter.ps1` +
   `Code Format Standards.md`. Volatile facts (library APIs, versions):
   verify against current upstream docs / the web.
3. **Implement the minimum in scope.** Copy examples whole and build on them
   (PS1 starter, Lab surface card) instead of reinventing. Consume tokens,
   never raw hex in surface CSS (one narrow inherited exception, listed in
   `references/design-system.md`). Preserve states: empty, loading, error,
   degraded exist before a view is "done".
4. **Verify with the checker, not by eye.** Run the narrowest applicable
   checks (levels and exact commands in `references/checker-and-verify.md`):
   skill validation, `Test-RepoDocs.ps1`, web-assets sync `--check`, Lab
   `npm run check`, then `scripts/verify.ps1` before committing. For UI
   work, also run the antislop Delivery Gate (§2.4) and report PASS/FAIL.
5. **Document consistently.** Update the index/contract in the same change
   (e.g. a new skill gets its one-line index row). If a canonical doc and
   this skill now disagree, the canonical doc wins: fix this skill, not the
   doc, unless the doc itself is the task.

## 4. Reference map (this skill's `references/`)

| File | Read it when |
|---|---|
| `references/design-system.md` | Any token, theming, Cloud/Lab surface, sync, state, a11y, or responsive decision. Canonical: `IstarFormat/DESIGN.md`, `IstarFormat/Frontend/docs/WEB-DESIGN-SYSTEM.md`, `IstarFormat/Frontend/README.md`, `IstarFormat/Frontend/IMPORT.md`. |
| `references/web-and-stack.md` | Choosing a web stack, rendering model, backend/data/auth/deploy shape, or anything touching IstarClaw layers. Canonical: `IstarFormat/ENCYCLOPEDIA_WEB.md`, `IstarFormat/Stack-Web.md`, `IstarFormat/Stack-IstarClaw.md`, `IstarFormat/Web/README.md`. |
| `references/ps1-tui-examples.md` | Writing or reviewing `.ps1`, TUIs, banners, installers, or self-update; choosing an example to copy. Canonical: `IstarFormat/AGENTS.md` §3/§6, `IstarFormat/Code Format Standards.md`, `IstarFormat/ENCYCLOPEDIA_TUI.md` §12–§15. |
| `references/agents-and-skills.md` | Deciding who (agent) or which skill should do web/format work, or delegating a subtask. Canonical: `Agents/agents/`, `Agents/README.md`, `Skills/README.md`. |
| `references/checker-and-verify.md` | Before saying "done", before committing, or when a check fails and you need to know what it guarantees. Canonical: `IstarFormat/Test-RepoDocs.ps1`, `scripts/verify.ps1`, `.github/workflows/ci.yml`. |

## 5. Sister skills and agents

### Sister skills (invoke the owning skill; do not duplicate it here)

| Need | Invoke | Notes |
|---|---|---|
| Code format / TUI only, match a project's format | `istar-code-format` | Distinct from this meta-skill (see disambiguation above); also holds the portable project-format mode in its `references/`. |
| Live setup inventory: what agents, skills, MCP tools or models exist here; which to use | `istar-ops` | Machine state, not web/format routing; this skill's agent pointers below cover web/format roles only. |
| Design or review a frontend interface (hierarchy, typography, UX copy, critique) | `frontend-design` | Consolidated hub skill; also the current home of the former Apple-style motion review guidance. |
| Fluid/gesture motion, springs, sheets, drag interactions | `frontend-design` (Apple motion section) | The frozen `Archive/IstarFormat-Skills-frozen-2026/apple-design/` snapshot is historical; consult it only as archived reference, not as the live skill. |
| Token architecture, brand, themes, Tailwind/shadcn styling | `design-system` | For IstarCloud surfaces, `IstarFormat/DESIGN.md` tokens still win over generic guidance. |
| Ready-made React/shadcn, 21st.dev, KokonutUI, Skiper components | `ui-components` | Component catalogs; packages themselves are not bundled, verify upstream. |
| GSAP, Motion, Anime.js, Lenis, Rive, Spline; naming an animation | `web-motion` | One motion engine per project (Stack-Web rule); reduced motion always. |
| Slow page, bundle, Core Web Vitals, React/Next rendering cost | `performance` | Budgets in `IstarFormat/Stack-Web.md` ("Data / Auth / Deploy"). |
| Headless interactive TUI tests (arrow menus, prompts, progress) | `tui-testing` | pywinpty + pyte + pytest; Windows desktop session required, otherwise explicit SKIP. |
| Generic-AI-slop filtering, Delivery Gate, swap test | `antislop` | Mandatory gate for UI/copy work (§2.4); resolve `during`/`after` mode there. |
| Accessibility companion: contrast, keyboard, focus, states | `antislop-human` | WCAG 2.2 references plus the contrast checker; load with the core `antislop`. |
| 1:1 pixel reproduction or measured `design.md` from screenshots/links/recordings | `antislop-pixel` | Python measure/freeze/gate pipeline; adapts keyframes to long scrolls. |
| Posters, generative art, banners, slides, themes, GIFs, HTML artifacts | `visual-artifacts` | Use when the deliverable is a designed visual file, not an application. |
| Playwright UI testing of a local web app | `webapp-testing` | Browser automation, screenshots, and browser logs for frontend verification. |

Frozen snapshots under `Archive/IstarFormat-Skills-frozen-2026/` (20 skills)
are an archived distribution with their own index
(`Archive/IstarFormat-Skills-frozen-2026/README.md`), routed via
`IstarFormat/DESIGN_STACKS.md`. They are not the curated hub set in
`Skills/README.md` and must not be edited to match it; load one only when the
task touches that archived workflow. Local UI/UX datasets
(styles, palettes, typography, stacks CSVs) live in
`Archive/IstarFormat-Skills-frozen-2026/ui-ux-pro-max/data/`; search a
single value, never load the whole dataset.

### Agents (pointers only; load the single agent file you invoke)

- **Web code:** `IstarWebCode` (primary autonomous web development: sites,
  web apps, web APIs) and its delegated counterpart `IstarSubWebCode`. Their
  canonical definitions live in the live agent config, **not** in
  `Agents/agents/`; in this hub they are referenced by
  `scripts/gen-claude-web-agents.js` (Claude-side generation, source bodies
  byte-identical), listed in `IstarKit/MANIFEST.json`, and described in
  `docs/opencode-setup.md` / `docs/istar-ai-ecosystem.md`. Do not copy their
  prompts into docs or skills. General delegated coding without a web focus
  is `IstarSubCode` under `IstarCode`.
- **Portable distribution:** `Agents/agents/*.md` (see `Agents/README.md`
  role tables) plus the flagship `Agents/istar-code.md`. Web/format-relevant
  roles distilled in `references/agents-and-skills.md`: browser/visual
  (`istar-auto`, `istar-vision`), docs (`doc-writer`), review (`reviewer`,
  `architect`, `debugger`, `explorer`), mechanical fixes/tests (`fixer`,
  `test-engineer`), memory (`istar-memory`), research/docs lookup
  (`istar-search`, `istar-read`, `istar-context`).
- **Delegation:** delegate only independent, large, or specialist-fit work;
  give one self-contained brief (goal, scope, constraints, owned files,
  return format, verification criterion); never two writers on one file;
  integrate and re-verify at parent level. Full rules:
  `references/agents-and-skills.md`.

## 6. Canonical entry points (quick routing)

| Surface / task | Start here (canonical, repo-relative) |
|---|---|
| Any IstarFormat work | `IstarFormat/AGENTS.md` (§1 map, §2 routing) |
| Frontend / UI / landing / dashboard / component | `IstarFormat/Web/README.md` → `IstarFormat/DESIGN_STACKS.md` → `IstarFormat/DESIGN.md`; craft via `frontend-design`, components via `ui-components` |
| Backend / API / full-stack stack choice | `IstarFormat/Stack-Web.md` (30 s) → `IstarFormat/ENCYCLOPEDIA_WEB.md` §5, §10, §12 matching `§` |
| Motion / animation (web or TUI) | `IstarFormat/ENCYCLOPEDIA_WEB.md` §6 + `IstarFormat/ENCYCLOPEDIA_TUI.md` §16; engine choice via `web-motion`; Lab motion surface `#movimiento` in `IstarFormat/Proyectos-Web-de-Ejemplo/Istar-Design-Lab/README.md` |
| Research / docs lookup / upstream sources | `IstarFormat/Web/MCP-TOOLS.md` + `IstarFormat/Web/LOCAL-RESOURCES.md`; hub docs `docs/README.md`; web sources `IstarFormat/ENCYCLOPEDIA_WEB.md` §16 |
| New `.ps1` / TUI / banner | `IstarFormat/Proyectos-PS1-de-Ejemplo/Mini-Tui-Starter.ps1` → `IstarFormat/Code Format Standards.md` → `IstarFormat/ENCYCLOPEDIA_TUI.md` matching `§` |
| Copy/adapt a Design Lab pattern | `IstarFormat/Proyectos-Web-de-Ejemplo/Istar-Design-Lab/README.md` "Mapa para agentes" → one surface card → cited source file/function |
| IstarCloud tokens / components | `IstarFormat/DESIGN.md` + `IstarFormat/Frontend/web/shared/tokens.css` (vendored v2.1 doc is historical) |
| IstarClaw backend/portal/infra | `IstarFormat/Stack-IstarClaw.md`, verified against `../IstarClaw`'s `AGENTS.md` and manifests |
| Format question | `IstarFormat/Code Format Standards.md` § "Quality Checklist" |
| Is it done? Which checks? | `references/checker-and-verify.md`, then run them |

Surface gotchas: `IstarFormat/Web/` is the local reference front door,
`IstarFormat/Frontend/` is the vendored IstarCloud snapshot, and the Design
Lab is experimental: never treat one as another or copy tokens across them.
`IstarFormat/Stack-IstarClaw.md` and `IstarFormat/ENCYCLOPEDIA_STACK.md` are
snapshots: inspect `../IstarClaw` manifests before trusting versions or
commands, and re-read `IstarFormat/AGENTS.md` §1 when a path looks renamed.
