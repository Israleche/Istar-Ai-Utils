---
title: Istar Design & Stacks — Consolidated
description: Index of 20 local skills + 22 UI stacks + web encyclopedia routing. Entry point for any design/UI/web task.
version: 2.1.0
load-when: any design, UI, landing, dashboard, or web task
---

# Istar Design & Stacks — Consolidated

> Source: `../Archive/IstarFormat-Skills-frozen-2026/` (20 frozen local skills, archived 2026-12-09, including 12 web skill snapshots) + `ENCYCLOPEDIA_WEB.md` + `Web/` (local examples, provenance, MCP/browser routing).
> Updated: 2026-12-18.

## 1. Design skills (in `../Archive/IstarFormat-Skills-frozen-2026/`)

| Skill | Key content | Entry |
|-------|-------------|-------|
| `design/` | Brand identity: logos (55 styles, Gemini AI), icons (15 styles), corporate CIP (50 deliverables), design routing. Data in `data/` (CSV), guides in `references/` | `../Archive/IstarFormat-Skills-frozen-2026/design/SKILL.md` |
| `design-system/` | 3-layer tokens (primitive → semantic → component), component specs, states/variants, Tailwind integration, Chart.js slide generation (`data/slide-*.csv`, scripts `generate-tokens.cjs`, `generate-slide.py`) | `../Archive/IstarFormat-Skills-frozen-2026/design-system/SKILL.md` |
| `ui-ux-pro-max/` | UI/UX intelligence with local data: 79 styles, 192 palettes, 74 font pairings, 119 UX guidelines, 105 icons, 17 GSAP presets, 25 chart types + **22 stacks** (see §2). Search `data/*.csv` and `data/stacks/*.csv` before designing | `../Archive/IstarFormat-Skills-frozen-2026/ui-ux-pro-max/SKILL.md` |
| `ui-styling/` | shadcn/ui (components, theming, accessibility), Tailwind (customization, responsive, utilities), canvas design system, scripts `shadcn_add.py` / `tailwind_config_gen.py` | `../Archive/IstarFormat-Skills-frozen-2026/ui-styling/SKILL.md` |
| `brand/` | Voice frameworks, visual identity, logo usage, typography, palette management, consistency/approval checklists, brand-token sync scripts | `../Archive/IstarFormat-Skills-frozen-2026/brand/SKILL.md` |
| `banner-design/` | Banner sizes and styles: social, ads, web hero, print (Facebook, X, LinkedIn, YouTube, Instagram, Google Display) | `../Archive/IstarFormat-Skills-frozen-2026/banner-design/SKILL.md` |
| `slides/` | Strategic HTML presentations: copywriting formulas, layout patterns, slide strategies, HTML template | `../Archive/IstarFormat-Skills-frozen-2026/slides/SKILL.md` |
| `tui-testing/` | Headless testing of interactive TUIs with ConPTY + pyte + pytest (arrow menus, prompts, progress) | `../Archive/IstarFormat-Skills-frozen-2026/tui-testing/SKILL.md` |
| `21st-ui/` | Discover and copy React/shadcn components from 21st.dev | `../Archive/IstarFormat-Skills-frozen-2026/21st-ui/SKILL.md` |
| `apple-design/` | Gesture-driven interaction and fluid motion principles | `../Archive/IstarFormat-Skills-frozen-2026/apple-design/SKILL.md` |
| `animation-vocabulary/` | Terminology for specifying motion effects | `../Archive/IstarFormat-Skills-frozen-2026/animation-vocabulary/SKILL.md` |
| `animejs-integration/` | Anime.js integration patterns | `../Archive/IstarFormat-Skills-frozen-2026/animejs-integration/SKILL.md` |
| `gsap-integration/` | GSAP integration and scroll animation patterns | `../Archive/IstarFormat-Skills-frozen-2026/gsap-integration/SKILL.md` |
| `kokonutui-components/` | KokonutUI component discovery and copy-in | `../Archive/IstarFormat-Skills-frozen-2026/kokonutui-components/SKILL.md` |
| `lenis-smooth-scroll/` | Lenis smooth-scroll patterns | `../Archive/IstarFormat-Skills-frozen-2026/lenis-smooth-scroll/SKILL.md` |
| `motion-react-animations/` | Motion patterns for React and vanilla JS | `../Archive/IstarFormat-Skills-frozen-2026/motion-react-animations/SKILL.md` |
| `rive-integration/` | Rive interactive animation integration | `../Archive/IstarFormat-Skills-frozen-2026/rive-integration/SKILL.md` |
| `skiper-ui/` | Skiper UI component discovery and copy-in | `../Archive/IstarFormat-Skills-frozen-2026/skiper-ui/SKILL.md` |
| `spline-integration/` | Spline 3D embedding/runtime guidance | `../Archive/IstarFormat-Skills-frozen-2026/spline-integration/SKILL.md` |
| `vercel-react-best-practices/` | React/Next.js performance guidance | `../Archive/IstarFormat-Skills-frozen-2026/vercel-react-best-practices/SKILL.md` |

See also `../Archive/IstarFormat-Skills-frozen-2026/README.md` (index with choice criteria).

Live curated hub skills (runtime) are in `../Skills/`; this table indexes the frozen snapshot, so check the live set first when routing (`../Skills/README.md`).

## 2. Supported stacks in ui-ux-pro-max (`../Archive/IstarFormat-Skills-frozen-2026/ui-ux-pro-max/data/stacks/`)

22 stacks with stack-specific UI rules:

Angular · Astro · Avalonia · Flutter · HTML+Tailwind · JavaFX · Jetpack Compose · Laravel · Next.js · Nuxt UI · Nuxt.js · React Native · React · shadcn · Svelte · SwiftUI · Three.js · UnoCSS · UWP · Vue · WinUI · WPF

**Usage**: when designing UI, read the target stack CSV (`data/stacks/<stack>.csv`) + `ui-reasoning.csv` for decision profiles, and `styles.csv` / `colors.csv` / `typography.csv` for the visual layer.

## 3. Available design data (local, offline)

| File (under `../Archive/IstarFormat-Skills-frozen-2026/ui-ux-pro-max/data/`) | Content |
|---|---|
| `styles.csv` | 79 design styles (50 active) |
| `colors.csv` | 192 product palettes + reasoning profiles |
| `typography.csv` | 74 font pairings |
| `ux-guidelines.csv` | 119 UX guidelines |
| `icons.csv` + `phosphor-icons-upstream.json` | 105+ icons, Phosphor upstream |
| `motion.csv` | 17 GSAP presets |
| `charts.csv` | 25 chart types |
| `landing.csv` / `app-interface.csv` / `products.csv` | Compositions by page/product type |
| `react-performance.csv` | React performance patterns |
| `google-fonts.csv` + `google-font-licenses.json` | Google Fonts catalog with licenses |

## 4. Web decisions (new — stop stacking at random)

| Need | Read | Picks |
|---|---|---|
| Any web task (stack choice, UX, a11y, perf, backend) | `ENCYCLOPEDIA_WEB.md` § matching your project | Content → Astro · App → Next · AI API → FastAPI · CRUD+admin → Django · p99 → Go · TS team → NestJS |
| 30-second setup | `Stack-Web.md` | Copy/paste recipes |
| Local IstarClaw stack layers | `Stack-IstarClaw.md`; verify target `AGENTS.md` and manifests | server / portal / desktop / manager / web surfaces |
| Premium look + UX rules | `ENCYCLOPEDIA_WEB.md` §2–§4, §6–§9 | Hierarchy → states → tokens → motion → forms → AA → budgets |

**Istar rule**: for any design/UI task, search this local data (`../Archive/IstarFormat-Skills-frozen-2026/ui-ux-pro-max/data/`) and `../Archive/IstarFormat-Skills-frozen-2026/design/references/design-routing.md` BEFORE designing from scratch or hitting the web. For stack/UX/a11y/perf decisions, read `ENCYCLOPEDIA_WEB.md` BEFORE choosing libraries.

The 12 added web skills are snapshots from the global OpenCode configuration.
They provide workflows, not bundled component packages or automatically
updated API references. See `Web/LOCAL-RESOURCES.md` and `Web/MCP-TOOLS.md`.

## 5. How an agent uses it (minimal load)

```
1. This file → identify skill + stack (+ web doc when it is a web task)
2. ../Archive/IstarFormat-Skills-frozen-2026/README.md → confirm the skill (choice criteria)
3. ../Archive/IstarFormat-Skills-frozen-2026/<skill>/SKILL.md → that skill's workflow (that file only)
4. data/*.csv single value → concrete datum (never whole data/ in context)
5. Web task? → Web/README.md → ENCYCLOPEDIA_WEB.md single section → Stack-Web.md for recipes
6. Local resources / runnable examples / MCP routing? → Web/README.md
```
