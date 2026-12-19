# AGENTS.md — Reading contract for AI agents

> **Repo:** Istar Format — Istar's house format (code, TUI, stack, web).
> Everything an agent needs to write code that looks written by Istar.
> This file is the canonical entry point. `.kilorules` is a legacy shim that delegates here.

## 0. Priority rule (always wins)

1. **Example files in this repo** (`Proyectos-PS1-de-Ejemplo/`, `ABECEDARIO_ASCII.txt`)
2. This `AGENTS.md` + `Code Format Standards.md`
3. Language/framework conventions
4. Generic best practices

When a generic best practice contradicts an example in this repo, **the example wins**.
Design Lab examples (`Proyectos-Web-de-Ejemplo/Istar-Design-Lab/`) win for **experimental patterns only**; they never override the destination product's live design system (for an IstarCloud surface, `DESIGN.md` and the vendored Cloud tokens win).
When the web contradicts your memory on versions or APIs, **the web wins** (see `ENCYCLOPEDIA_WEB.md` §16 for web sources).

## 1. Repo map (load only what you need)

| Path | What it is | Approx size | When to load it |
|------|------------|-------------|-----------------|
| `AGENTS.md` | This contract (routing + rules) | ~6 KB | **Always first** |
| `README.md` | Human index + recommended flow | ~4 KB | Quick orientation |
| `Code Format Standards.md` | Mandatory format rules (naming, headers, error handling) | ~6 KB | **Before writing ANY code** |
| `ENCYCLOPEDIA_TUI.md` | TUI visual vocabulary: glyphs L1-L4, panels, progress, palettes + helpers bootstrap and contract (§12–§13) + themes (§14) + troubleshooting (§15) + web techniques (§16) + opencode/Claude patterns (§17) + Agent-Tui Elm map (§18) + fullscreen engine (§19) | ~47 KB | Building/modifying a PowerShell TUI or banner |
| `ABECEDARIO_ASCII.txt` | 6-line ANSI Shadow ASCII alphabet for banners | ~8 KB | Only when drawing a banner |
| `ENCYCLOPEDIA_STACK.md` | Historical IstarClaw stack reference; verify against current target sources | ~32 KB | Historical context only |
| `Stack-IstarClaw.md` | Local IstarClaw architecture snapshot; verify before operating or copying recipes | ~4 KB | Mapping stack layers |
| `ENCYCLOPEDIA_WEB.md` | Web architecture and stack selection, frontend/backend technologies, security, tests, deploy/operations, UX and local assets (§1-§17) | ~63 KB | **Any web task** |
| `Stack-Web.md` | Web stack quick reference (30 s, rendering, toolchain, APIs, tests, deploy) | ~8 KB | Fast web setup without the encyclopedia |
| `DESIGN_STACKS.md` | Design skills index + 22 UI stacks + web routing | ~6 KB | Any design/UI/web task |
| `DESIGN.md` | Agent-readable design system: tokens + rationale for IstarCloud surfaces | ~13 KB | Designing or reviewing any Istar frontend |
| `AUDITORIA-2026-12-03.md` | Audit 2026-12-03: findings and corrections record | — | Checking audit findings / correction status |
| `Web/AUDITORIA-SITIOS-2026-12-03.md` | Web sites audit 2026-12-03 | — | Web-audit context only |
| `TUI_SURVEY.md` | Professional TUI map (lazygit, btop, Charm, Spectre, Rich, PS-native, finders) + portable top-10 | ~8 KB | Choosing a new pattern outside the encyclopedia |
| `../Archive/IstarFormat-Skills-frozen-2026/` | 20 frozen local skills (archived snapshot, Option A 2026-12-09): design, UI/UX, brand, slides, TUI tests, component sources, motion integrations, React performance | large | Only the skill your task touches |
| `../Archive/IstarFormat-Skills-frozen-2026/README.md` | Frozen skills index (what each covers) | ~2 KB | Choosing a skill |
| `Web/README.md` | Front door for local web references, examples, provenance, and host-provided MCP/browser tools | — | Any web/design task |
| `Proyectos-Web-de-Ejemplo/` | Static HTML examples plus licensed Vite, Astro, and agent-oriented blog project snapshots | small–medium | Runnable references; see per-project runtime and asset notes |
| `Proyectos-Web-de-Ejemplo/Istar-Design-Lab/` | Runnable provisional identity lab: seven hash-routed surfaces (presentation, Claw, Cloud, components, motion, materials, creative) with a local whitelist server | medium | Copying/adapting an experimental pattern: read first the "Mapa para agentes" in its `README.md`, then one surface card — do not read the whole lab |
| `Frontend/README.md` | Vendored Cloud design-system snapshot, executable tokens, components, a11y and routes | ~2 KB | Cloud-related work; verify against the target product |
| `Proyectos-PS1-de-Ejemplo/` | `Mini-Tui-Starter.ps1` (~770-line skeleton) + `Agent-Tui.ps1` (fullscreen opencode clone ~1300) + `Istar-Pack.ps1` (full reference) + `Spicetify_Manager.ps1` + `Istar-Ecosystem.ps1` (shared theme contract) | large | As a base for new `.ps1` files |
| `llms.txt` | Machine-readable repo index | ~5 KB | Fallback for crawlers without AGENTS.md |
| `CHANGELOG.md` | Repo history | ~19 KB | Seeing what changed between versions |
| `Test-RepoDocs.ps1` | Self-check: frontmatter, legacy refs, PS1 parse, abecedario anchors, TUI sections, web docs | ~13 KB | After editing docs/examples (exit 0/1) |

## 2. Task routing (minimal load)

| Task | Load (in order) | Skip |
|------|-----------------|------|
| New `.ps1` file | **Template decision (canonical; other docs point here):** `Mini-Tui-Starter.ps1` is the starting skeleton (copy it whole); `Istar-Pack.ps1` is the full style reference, load it only for advanced patterns (dual-mode menu, spinners, themes). Then `Code Format Standards.md`. | Full encyclopedias |
| TUI / panel / progress bar | `ENCYCLOPEDIA_TUI.md` matching § + `ABECEDARIO_ASCII.txt` for banners | `ENCYCLOPEDIA_STACK.md` |
| ASCII banner | `ABECEDARIO_ASCII.txt` (first 25 lines explain usage) | Everything else |
| Design / UI / landing / dashboard | `Web/README.md` → `DESIGN_STACKS.md` → local data (snapshot): `../Archive/IstarFormat-Skills-frozen-2026/README.md`; live runtime skills (curated): `../Skills/` → 1 relevant skill | TUI, stack |
| Web app / site / API (any web build) | `Web/README.md` → target product design system and relevant Design Lab examples → `ENCYCLOPEDIA_WEB.md` § matching type → `Stack-Web.md`; consult `Frontend/docs/WEB-DESIGN-SYSTEM.md` for its Cloud-specific contract | TUI docs first |
| Copy/adapt a Design Lab pattern | Design Lab `README.md` "Mapa para agentes" → one surface card → the cited source file/function | `DESIGN.md`, unless the destination is IstarCloud |
| Replicate backend/portal/infra | `Stack-IstarClaw.md` quick reference; verify against target repo's current `AGENTS.md` and code before copying | TUI, skills |
| Format question | `Code Format Standards.md` § "Quality Checklist" | Nothing else |

Context strategy: **names → grep → sections → full file**.
Encyclopedias have per-section indexes (`§1`, `§2`…); read the matching section, never the whole file.

## 3. Non-negotiable conventions

- **PowerShell:** `[CmdletBinding()]`, `$ErrorActionPreference = 'Stop'`, explicit `try/catch` (never a silent `catch {}`; the only exception is a documented console-capability probe such as cursor, RawUI or `chcp`, where the catch carries a comment), `Verb-Noun` PascalCase functions, 4-space indent.
- **Encoding:** `.ps1` always **UTF-8 with BOM** (PS 5.1 corrupts box-drawing without BOM). `.md`/`.txt`/`.csv` UTF-8 without BOM. See `.editorconfig` and `.gitattributes`.
- **Comments:** same language and format as the reference file you imitate. Never mix styles.
- **Docs:** tables over prose, diffs over full files. No emojis in code unless the TUI requires them (L3 level).
- **Dependencies:** never add one without verifying it exists in the target project.
- **Secrets:** never commit keys, tokens, or `.env`.

### Anti-slop principles

Apply these whenever generating, editing, or reviewing any UI, page, deck, or user-facing copy inside IstarFormat, unless the task explicitly instructs otherwise; do not apply them to backend, data, infrastructure, or test-only work (code-comment cleanup excepted). Canonical skill: `../Skills/antislop/SKILL.md` (hub). Mode: resolve `during` (apply while generating) vs `after` (numbered audit, fix only approved items) by explicit session choice, else saved global preference, else ask.
- **Meta-skill router:** `/istarformat` (`../Skills/istarformat/SKILL.md`) loads this whole framework (web, design, agents, checker) as a distilled router; this file remains the canonical source and wins on any conflict.

- **Filter, not style guide:** `DESIGN.md`/brand direction gives identity; anti-slop rejects generic AI patterns and requires liveliness without inventing direction (sterility is also a failure).
- **Purpose test:** every technique (gradient, glass, glow, shadow, radius, icon, typeface, background pattern, badge, arrow, animation, card layout) needs a one-line written reason naming a hierarchy, identity, or readability goal; "looks AI" or "looks safe" means remove or rework it.
- **No AI-default clusters:** blue-purple gradients, glass/glow/shadow everywhere, pill-shaped everything, identical feature cards, bento/fake-terminal/"How It Works in 3 steps"/"Trusted By" templates, uniform section rhythm, generic icons or typefaces chosen by default.
- **Specific copy:** name the real action and benefit; no generic CTAs ("Get Started", "Learn More"), no marketing buzzwords ("AI Powered", "Revolutionary", "Seamless"), no em dashes in agent-written copy (use commas, periods, colons, parentheses).
- **Real content only:** no fabricated statistics, testimonials, trust/compliance claims, logos, avatars, features, or nav destinations; use honest labeled placeholders (`[REAL DATA]`, "Coming soon") or omit the section.
- **Works, accessible, complete:** every interactive element has real behavior or is removed; empty/loading/error states exist; WCAG AA contrast, keyboard operation with visible focus, 44px targets, no mobile overflow, all shipped themes work.
- **Liveliness with intent:** declare a Design Read and ENERGY/RHYTHM/MOTION dials from the design direction before generating; one focal point per screen, structural whitespace, one deliberate accent, one identity motif; typography and layout chosen for brand character, sections driven by actual content.
- **Swap test and gate:** if swapping logo and product name leaves the design feeling the same, it is too generic: start over. Before delivering, run the Delivery Gate and report PASS/FAIL per applicable rule with concrete evidence (full report for a new page/screen, scoped report for a bounded edit); fix any FAIL and re-run, never ship a FAIL.

## 4. Minimum verification before saying "done"

- V1 syntax: `.ps1` must parse (`Parser.ParseFile` with zero errors), `.md` with valid frontmatter.
- V3 tests: touching `../Archive/IstarFormat-Skills-frozen-2026/*/scripts/` → run its matching `pytest`.
- Logic change without tests → real smoke test or say so explicitly.
- Web/Lab: touching Design Lab examples → `npm run check` in `Proyectos-Web-de-Ejemplo/Istar-Design-Lab/` plus a smoke pass on the affected route; docs-only changes → `Test-RepoDocs.ps1`.

## 5. Legacy paths (never use in new code)

Old documents reference `<projects dir>/Istar's Format Example` (apostrophe name, no longer exists), `Proyectos de Ejemplo/` and `Proyectos PS1 de Ejemplo/` (spaced variant; both renamed to `Proyectos-PS1-de-Ejemplo/`).
The current canonical root is the folder containing this file. Use **relative paths**; absolute `<drive>:\…` paths are local history only.
`Test-RepoDocs.ps1` §9 fails on any of these strings inside `.py`/`.ps1`/`.cjs`/`.js` — it is the check that keeps test suites pointing at the real folder.
`Format Example.ps1` has been missing since the v2.0.0 cleanup; the current template decision lives in §2.

## 6. Official remote installers exception

Remote-code execution (`irm`/`iex`) and self-update are forbidden in new code, with one narrow exception: the only allowed uses are the official installers already present in the PS1 examples in this repo (no new URLs). Every allowed execution must carry, no more than 4 lines before it, the exact marker comment:

`Official-installer exception (see IstarFormat/AGENTS.md):`

Before invoking it, show the user a visible warning that remote code is about to run. A self-update must validate that the downloaded temp file is non-empty and starts with `#Requires` before replacing anything. `Test-RepoDocs.ps1` §16 fails any `Invoke-Expression`/`iex`/`[scriptblock]::Create(...)` use lacking a marker of its category in the permitted file; it does not check downloads (`Invoke-WebRequest`/`Invoke-RestMethod`/`irm`) or self-update logic — the examples' self-update and remote installers carry the marker and follow the validation convention documented here.

Two local (non-remote) categories are also allowed, each with its exact marker no more than 4 lines before the execution: `Local-init exception (see IstarFormat/AGENTS.md):` in `Istar-Pack.ps1` profile templates only (oh-my-posh/zoxide init text emitted into the generated profile, not executed by the script), and `Local-command-runner exception (see IstarFormat/AGENTS.md):` in `Agent-Tui.ps1` only (runs the local command the user typed and confirmed via `Request-Permission`; never downloads remote code).
