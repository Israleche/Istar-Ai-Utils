---
title: Skills — Index
description: Index of the 20 local skills with choice criteria. Read to pick a skill before opening its SKILL.md.
---

# Skills — Index

> **Frozen distribution (snapshot; does not auto-update).** The canonical runtime skills for this hub are in [`../../Skills/`](../../Skills/). This copy is kept as the standalone IstarFormat distribution and as fixtures for its tests (`*/scripts/tests/`); do not edit it as the source of truth for the hub runtime.

> **Relocation note (2026-12-09, Option A):** this snapshot was archived from `IstarFormat/Skills/` to `Archive/IstarFormat-Skills-frozen-2026/` in the hub. The only edits to the snapshot are this note and the `REPO` root-derivation arithmetic in the 5 `tui-testing/tests/test_*.py` files, adjusted so the tests still locate `IstarFormat/Proyectos-PS1-de-Ejemplo/` from the new location; no skill content, assertions, or test logic changed. Sibling references below (`../ENCYCLOPEDIA_WEB.md`, `../Web/...`) refer to the former `IstarFormat/` home, now at `../../IstarFormat/` from here.

> 20 skills. **Read only the one your task touches** (see criteria). Web stack/UX decisions live in `../ENCYCLOPEDIA_WEB.md`; local web assets and MCP routing live in `../Web/README.md`.

| Skill | Use it when… | Not for… |
|-------|--------------|----------|
| `ui-ux-pro-max/` | Designing, building, reviewing, or fixing interfaces (web/mobile/desktop); picking style, palette, fonts; stack-specific UI | Backend, business logic |
| `design/` | Brand identity, logo, corporate CIP, icons, social photos, AI banners | App UI with an already-defined design |
| `design-system/` | Tokens (primitive→semantic→component), component specs, Chart.js slides | A one-off banner |
| `ui-styling/` | Implementing UI with shadcn/ui + Tailwind (components, theming, responsive, dark mode) | Design from scratch without a stack |
| `brand/` | Brand voice, visual identity, logo usage, typography, palette, consistency checklists | Code |
| `banner-design/` | Social/ads/web-hero/print banner with per-platform sizes | App UI, slides |
| `slides/` | Strategic HTML presentation (copywriting, layout, Chart.js) | A logo, a banner |
| `tui-testing/` | Headless testing of interactive TUIs (arrow menus, prompts, progress) with ConPTY + pyte + pytest (Windows) | Design, backend |
| `21st-ui/` | Find/install React and shadcn components from 21st.dev | Local component source code |
| `apple-design/` | Gesture-driven web UI, interruptible motion, spatial consistency, and fluid interaction | Generic brand styling |
| `animation-vocabulary/` | Name and specify a described motion effect | Implementing a library integration |
| `animejs-integration/` | Anime.js integration patterns for Istar web projects | Stack-neutral motion decisions |
| `gsap-integration/` | GSAP timelines, plugins, scroll and Lenis integration | Small transitions that need no timeline |
| `kokonutui-components/` | KokonutUI component discovery and copy-in workflow | A local installed component package |
| `lenis-smooth-scroll/` | Lenis smooth-scroll patterns and constraints | Native scroll or reduced-motion behavior |
| `motion-react-animations/` | Motion patterns for React and vanilla JS | Non-React animation library selection |
| `rive-integration/` | Rive stateful interactive animation integration | Simple CSS-only decoration |
| `skiper-ui/` | Skiper UI component discovery and copy-in workflow | A local installed component package |
| `spline-integration/` | Spline 3D embed/runtime choices and performance constraints | Ordinary 2D interface motion |
| `vercel-react-best-practices/` | React/Next performance rules by priority | Non-React stacks |

## Load rule (context saving)

```
1. This README → pick 1 skill (table above)
2. Skills/<skill>/SKILL.md → workflow (that file is self-contained)
3. data/*.csv single value → only the datum the SKILL.md asks for
```

Never load 2 skills at once unless the task mixes domains (e.g. brand + slides).
Scripts under `*/scripts/` use Python stdlib only, no network (see each `SKILL.md`).
The 12 web skills above are snapshots from the machine's global OpenCode config.
They do not auto-update; verify current library APIs upstream. See
`../Web/LOCAL-RESOURCES.md` for provenance and distribution cautions.
