---
title: Istar Format — Index
description: Istar's house format. Human entry point; AI agents must start at AGENTS.md.
version: 4.12.0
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
| `ENCYCLOPEDIA_STACK.md` | **Full IstarClaw stack** — server (FastAPI), portal (GSAP/Lenis/Rive), manager (PySide6), multi-provider LLM, Docker, packaging | Replicating any IstarClaw stack layer |
| `Stack-IstarClaw.md` | Stack quick reference (30 s, copy/paste deps) | Fast setup without the encyclopedia |
| `ENCYCLOPEDIA_WEB.md` | **Web encyclopedia** — decision trees, UX, visual craft, tokens, frontend, motion, forms, WCAG 2.2 AA, Core Web Vitals, backend/data/deploy (§1–§16) | Any web task |
| `Stack-Web.md` | Web quick reference (30 s, copy/paste recipes) | Fast web setup without the encyclopedia |
| `DESIGN_STACKS.md` | Design skills index + 22 UI stacks + web routing | Any design/UI/web task |
| `TUI_SURVEY.md` | Professional TUI map + portable top-10 | Choosing a new pattern |
| `Skills/README.md` | Index of the 8 local skills (design, UI/UX, brand, slides, banners + `tui-testing`) | Choosing a skill |
| `Proyectos-PS1-de-Ejemplo/README.md` | PowerShell examples index (`Istar-Pack.ps1`, `Spicetify_Manager.ps1`) | As a template for new scripts |
| `llms.txt` | Machine-readable repo index | Crawlers without AGENTS.md |
| `.kilorules` | Kilo Code legacy shim (delegates to `AGENTS.md`) | — |

## Recommended flow

```
1. Read AGENTS.md                 → what to load for your task (minimal load)
2. Read Code Format Standards.md  → understand what rules
3. Per task:
   - New .ps1      → Proyectos-PS1-de-Ejemplo/ (Istar-Pack.ps1 as template)
   - TUI/banner    → ENCYCLOPEDIA_TUI.md + ABECEDARIO_ASCII.txt
   - Design/UI     → DESIGN_STACKS.md → Skills/<skill>/SKILL.md
   - Web app/site  → ENCYCLOPEDIA_WEB.md § matching type → Stack-Web.md
   - Stack         → Stack-IstarClaw.md → ENCYCLOPEDIA_STACK.md single §
4. Write your code                → following exactly the above
```

## IstarClaw stack (1-line summary)

See `Stack-IstarClaw.md` — 6 layers: `src/` (FastAPI:6767) + `manager/` (PySide6:8900) + `manager/agent/` (82 tools, 9 domains) + `portal/` (GSAP/Lenis/Rive) + `registry/` (Ajv) + `omniroute/` (291 providers). Full detail in `ENCYCLOPEDIA_STACK.md` §1.

## Web (1-line summary)

See `Stack-Web.md` — content → Astro 7 · app → Next.js 16 · AI API → FastAPI · CRUD+admin → Django · p99 → Go · TS team → NestJS. UX first: hierarchy → states → AA → budgets → polish. Full detail in `ENCYCLOPEDIA_WEB.md` (§1–§16, web-verified 2026).
