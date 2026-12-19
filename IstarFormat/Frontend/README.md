---
title: Istar Format — Frontend references
description: Historical IstarCloud frontend design references vendored from IstarClaw.
version: 1.0.0
---

# Frontend references

This directory contains a vendored **IstarCloud-specific snapshot**, not a
universal contract for every Istar frontend. Its documented rules and token
copies describe the historical Cloud design; inspect the target product's
current instructions and code before applying them. For shared Istar direction
and the provisional interactive examples, start at [`../Web/README.md`](../Web/README.md).
The files under `web/`, `portal/`, `src/` and `player/` are executable references,
not application code to copy wholesale.

| File | Role |
|---|---|
| `docs/WEB-DESIGN-SYSTEM.md` | Historical Cloud v2.1 guidance: palette, contrast, typography, components, motion, accessibility and responsive rules |
| `docs/UI_UX_ARCHITECTURE.md` | Product-structure decisions: one nav item = one user concept, no fake interfaces |
| `docs/UI_ROUTES.md` | Historical portal/panel route inventory dated 2026-09-10; verify against IstarClaw before use |
| `docs/anti-vibecode-design.md` | Anti-convergence rules: six constraints and review workflow |
| `docs/kokonutui.md`, `docs/gui-agents-2026.md` | Component and tooling references |
| `web/shared/tokens.css` | Token source: palette, type scale, spacing, radii, motion and layout |
| `web/shared/theme.js` | Shared theme runtime: persisted preference, view-transition toggle, `theme-color` meta |
| `portal/ds.css`, `src/web/ds.css`, `player/public/theme.css` | Generated surfaces consuming the tokens |
| `portal/theme.js`, `src/web/theme.js`, `player/public/theme.js` | Generated copies of the theme runtime |
| `portal/assets/logo.svg` | Logo source; copied to `src/web/logo.svg`, `player/public/logo.svg` and `player/public/favicon.svg` |
| `scripts/sync-web-assets.mjs` | Synchronization check (`--check`) for every generated copy above |
| `IMPORT.md` | Provenance: origin, anchor fingerprint and refresh procedure |

## Modern token practice (2026)

How this snapshot maps to current CSS token practice (researched 2026-12-18).
These are consumption notes: `web/shared/tokens.css` is unchanged, because
the palette is normative elsewhere (see below).

| Practice | Status in this snapshot |
|---|---|
| Layered tokens (primitive → semantic → component) | One semantic tier plus alias variables. When extending, add primitives above the semantic names instead of more raw hex |
| `color-mix()` for tints, alpha and state colors | Already used for glass, lines, soft semantics and the ring; `in oklch` gives cleaner mixes once the palette moves to oklch |
| `light-dark()` (Baseline widely available since 2026-11) | `color-scheme` is already declared per theme, but values live in a `:root` / `html.light` override pair. Converting is a product-side refactor: it rewrites the shared token file, every generated copy and the anchor fingerprint, so it is not applied to this vendored snapshot |
| `oklch()` for perceptual palettes | Not applied: `DESIGN.md` is normative in hex and `Test-RepoDocs.ps1` §17 requires every `DESIGN.md` hex to appear in `tokens.css`; the measured contrast table also uses these hex values. Convert only together with the source product, then re-run the contrast checks |
| Tailwind v4 `@theme` | Map, do not move: `@theme inline { --color-bg: var(--bg); }` in a Tailwind project, keeping `tokens.css` as the source. `@theme` must stay top-level and `inline` is required when values reference other variables |
| `@property` typed custom properties | Optional in consuming projects when a color must animate; not needed by this static snapshot |
| View transitions | Already used by `theme.js`, with a reduced-motion fallback |

## Historical Cloud guidance and limits

- Flat UI with selective soft glass only in floating layers; never on dense lists.
- One interactive accent plus pastel semantics; color is never the only signal.
- No standalone hex values in surface CSS: consume tokens.
- Focus visible with `outline-offset: 2px`; the historical document reports contrast checks for specific token pairs, not all surfaces or current products.
- Motion animates only `transform` and `opacity`, once, and respects reduced motion.
- Empty, loading, error and degraded states exist before a view is "done".
- A token change propagates to every generated copy in the same session.

Source: `docs/WEB-DESIGN-SYSTEM.md` in the sibling IstarClaw repository (conceptual
relative path `../IstarClaw`) and related files, vendored 2026-11-20. IstarClaw
remains the product where the system is applied; this copy is a product-specific
reference, not a default for unrelated projects.

**HISTÓRICO — Resolved 2026-12-08:** the v2.1 document lists a lavender
accent (`#B7ACDF` dark, `#5F5887` light); that lavender palette is the
historical v2.1 record and is superseded. Inside its §2.2, the stale rows are
exactly `--accent`, `--primary-bg` and dark `--primary-fg` (`#1B1A24`); every
other row matches `web/shared/tokens.css` (case-insensitive, with glass and
line as the `rgba()` equivalents of the `color-mix()` values). The live
palette is the green vendored tokens (`#bdcea4` dark, `#486443` light) in
`web/shared/tokens.css`, normative via `DESIGN.md` at the `IstarFormat/` root.
Do not reintroduce the lavender accent; check the actual target product before
applying this snapshot.
Cloud's conservative motion and glass rules above do not prohibit expressive
SVG or GSAP narratives in other projects when appropriate and accessible.

The design system document also refers to product layouts, the legacy sync
script and the Player worker build. Those files are not included in this
reference subset: run product-specific commands in the IstarClaw repository,
not here. Product routes and implementation status are dated snapshots, not a
guarantee of current behavior.

From the `Frontend/` directory, run `node scripts/sync-web-assets.mjs --check`
to check synchronization **within this copy**. This does not compare it with
IstarClaw: the Player CSS and logo assets differ from the current product files.
