---
title: Skills — Index
description: Index of the 8 local skills with choice criteria. Read to pick a skill before opening its SKILL.md.
---

# Skills — Index

> 8 skills. **Read only the one your task touches** (see criteria). Web stack/UX decisions live in `../ENCYCLOPEDIA_WEB.md`; visual design data in `../DESIGN_STACKS.md`.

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

## Load rule (context saving)

```
1. This README → pick 1 skill (table above)
2. Skills/<skill>/SKILL.md → workflow (that file is self-contained)
3. data/*.csv single value → only the datum the SKILL.md asks for
```

Never load 2 skills at once unless the task mixes domains (e.g. brand + slides).
Scripts under `*/scripts/` use Python stdlib only, no network (see each `SKILL.md`).
