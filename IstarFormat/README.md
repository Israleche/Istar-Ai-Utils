---
title: Istar Format — Index
description: Istar's house format. Human entry point; AI agents must start at AGENTS.md.
version: 4.14.0
---

# Istar Format — Index

> **Istar's house format** — code standards, TUI, tech stack, and web reference. Everything an agent (human or AI) needs to write code that looks written by Istar.
>
> 🤖 **If you are an AI agent: read `AGENTS.md` first** (task routing + rules). This README is the human index.

## Documents

| File | What it is | When to read it |
|------|------------|-----------------|
| `AGENTS.md` | Agent reading contract (map + routing + rules) | **Always first (agents)** |
| `CHANGELOG.md` | Repo change history | Seeing what changed between versions |
| `Test-RepoDocs.ps1` | Repo self-check (exit 0/1) | After editing docs or examples |
| `Code Format Standards.md` | Format rules (indent, naming, headers, error handling). **Always wins** over generic best practices | Before writing ANY code |
| `ENCYCLOPEDIA_TUI.md` | TUI visual vocabulary — glyphs L1-L4, box-drawing, progress bars, spinners, palettes | Building/modifying a PowerShell TUI |
| `ABECEDARIO_ASCII.txt` | 6-line ANSI Shadow ASCII alphabet — banners | Drawing a banner |
| `ENCYCLOPEDIA_STACK.md` | Historical IstarClaw stack reference; contains retired architecture and must be verified before reuse | Historical context only |
| `Stack-IstarClaw.md` | Verified local architecture snapshot; operational work still requires the target repo's current contract | Mapping local stack layers |
| `ENCYCLOPEDIA_WEB.md` | **Web technology guide** — rendering, stacks, frontend/backend, data, security, testing, deployment/operations, UX (§1–§17) | Any web task |
| `Stack-Web.md` | Web quick reference (rendering, runtime, APIs, tests, deploy) | Fast web setup without the encyclopedia |
| `DESIGN_STACKS.md` | Design skills index + 22 UI stacks + web routing | Any design/UI/web task |
| `DESIGN.md` | Agent-readable design system (tokens + rationale) for IstarCloud web surfaces; lint with `npx @google/design.md` | Designing or reviewing a frontend |
| `AUDITORIA-2026-12-03.md` | Audit 2026-12-03: findings and corrections record | Checking audit findings / correction status |
| `Web/README.md` | Local web resource hub: docs, examples, MCP/browser workflow, provenance | Any web task |
| `Proyectos-Web-de-Ejemplo/README.md` | Static HTML examples and licensed upstream Vite/Astro/blog-generator snapshots | A runnable starting point; follow each project's runtime and license notes |
| `Frontend/README.md` | Vendored IstarClaw design system and frontend references (tokens, components, a11y, routes) | Building any Istar frontend |
| `TUI_SURVEY.md` | Professional TUI map + portable top-10 | Choosing a new pattern |
| `../Archive/IstarFormat-Skills-frozen-2026/README.md` | Index of the 20 frozen local skills (design, UI, components, motion, React, TUI testing); live hub skills: `../Skills/README.md` | Choosing a skill |
| `Proyectos-PS1-de-Ejemplo/README.md` | PowerShell examples index (`Mini-Tui-Starter.ps1`, `Agent-Tui.ps1`, `Istar-Pack.ps1`, `Spicetify_Manager.ps1`, `Istar-Ecosystem.ps1`) | As a template for new scripts |
| `llms.txt` | Machine-readable repo index | Crawlers without AGENTS.md |
| `.kilorules` | Kilo Code legacy shim (delegates to `AGENTS.md`) | — |

## Recommended flow

```
1. Read AGENTS.md                 → what to load for your task (minimal load)
2. Read Code Format Standards.md  → understand what rules
3. Per task:
   - New .ps1      → Proyectos-PS1-de-Ejemplo/ (template routing: AGENTS.md §2)
   - TUI/banner    → ENCYCLOPEDIA_TUI.md + ABECEDARIO_ASCII.txt
   - Design/UI     → Web/README.md → DESIGN_STACKS.md → ../Archive/IstarFormat-Skills-frozen-2026/README.md (frozen index) → ../Skills/<skill>/SKILL.md (live)
   - Web app/site  → Web/README.md → DESIGN.md (normative) → ENCYCLOPEDIA_WEB.md § → Stack-Web.md
   - Stack         → Stack-IstarClaw.md → target repo's current AGENTS.md/manifests; encyclopedias are historical
4. Write your code                → following exactly the above
```

## IstarClaw stack (1-line summary)

See `Stack-IstarClaw.md` for a dated quick reference. Current local IstarClaw uses `src/` (FastAPI/SQLite), a Tauri + React desktop client (`app-desktop/`), Python manager/agent runtime, static web surfaces (`portal/`, `src/web/`), and a Node/Ajv registry. Verify the target checkout's `AGENTS.md` and manifests before reuse.

## Web (1-line summary)

See `Stack-Web.md` — content → Astro · app → Next.js · AI API → FastAPI · CRUD+admin → Django · p99 → Go · TS team → NestJS. UX first: hierarchy → states → AA → budgets → polish. Full detail in `ENCYCLOPEDIA_WEB.md` (§1–§17; verify volatile versions upstream).

Local web references, examples, and host-provided MCP/browser workflows are indexed in `Web/README.md`.
