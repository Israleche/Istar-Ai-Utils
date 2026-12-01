---
title: Istar Format — Frontend references
description: Normative web design system and UI references for Istar apps, vendored from IstarClaw.
version: 1.0.0
---

# Frontend references

This directory is the home for "how to build an Istar frontend". The normative
source is `docs/WEB-DESIGN-SYSTEM.md`; the files under `web/`, `portal/`, `src/`
and `player/` are executable token references, not application code to copy
wholesale.

| File | Role |
|---|---|
| `docs/WEB-DESIGN-SYSTEM.md` | Normative v2.1 design system: single token source, palette, contrast, typography, components, motion, a11y, responsive, golden rules |
| `docs/UI_UX_ARCHITECTURE.md` | Product-structure decisions: one nav item = one user concept, no fake interfaces |
| `docs/UI_ROUTES.md` | Historical portal/panel route inventory dated 2026-09-10; verify against IstarClaw before use |
| `docs/anti-vibecode-design.md` | Anti-convergence rules: six constraints and review workflow |
| `docs/kokonutui.md`, `docs/gui-agents-2026.md` | Component and tooling references |
| `web/shared/tokens.css`, `web/shared/theme.js` | Canonical token source and shared theme runtime |
| `portal/ds.css`, `src/web/ds.css`, `player/public/theme.css` | Generated surfaces consuming the tokens |
| `scripts/sync-web-assets.mjs` | Synchronization check (`--check`) for token copies |

## Rules inherited from the design system

- Flat UI with selective soft glass only in floating layers; never on dense lists.
- One interactive accent (lavender) plus pastel semantics; color is never the only signal.
- No standalone hex values in surface CSS: consume tokens.
- Focus visible with `outline-offset: 2px`; WCAG 2.2 AA contrast verified in the doc.
- Motion animates only `transform` and `opacity`, once, and respects reduced motion.
- Empty, loading, error and degraded states exist before a view is "done".
- A token change propagates to every generated copy in the same session.

Source: `S:\Proyectos\IstarClaw\docs\WEB-DESIGN-SYSTEM.md` and related files,
vendored 2026-11-20. IstarClaw remains the product where the system is applied;
this copy is the reference for new Istar frontends.

The design system document also refers to product layouts, the legacy sync
script and the Player worker build. Those files are not included in this
reference subset: run product-specific commands in the IstarClaw repository,
not here. Product routes and implementation status are dated snapshots, not a
guarantee of current behavior.

From the `Frontend/` directory, run `node scripts/sync-web-assets.mjs --check`
to check synchronization **within this copy**. This does not compare it with
IstarClaw: the Player CSS and logo assets differ from the current product files.
