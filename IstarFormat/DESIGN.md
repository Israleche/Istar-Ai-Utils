---
version: alpha
name: IstarCloud
description: Design system for Istar's own web surfaces (portal, panel, Player, dashboards). Vendored historical reference at IstarFormat/Frontend/docs/WEB-DESIGN-SYSTEM.md (v2.1 lavender palette: superseded); executable tokens in Frontend/web/shared/tokens.css.
colors:
  bg: "#171821"
  bg-soft: "#1c1d27"
  surface-1: "#20212c"
  surface-2: "#262735"
  surface-3: "#2e2f3d"
  text: "#f0eff5"
  text-2: "#b4b4c3"
  text-3: "#a3a4b7"
  accent: "#bdcea4"
  on-accent: "#1b1a24"
  primary: "#bdcea4"
  primary-fg: "#20291d"
  primary-hover: "#d1dfbd"
  success: "#9acb8f"
  warn: "#efd98a"
  danger: "#e9a0b0"
  info: "#a9b6df"
  success-ink: "#3e6a45"
  warn-ink: "#775a12"
  danger-ink: "#96364a"
  lavender: "#dcd7ea"
  sage: "#d8e4d0"
  butter: "#f5ebaf"
  rose: "#ead8df"
  line: "rgba(255,255,255,0.10)"
  line-strong: "rgba(255,255,255,0.18)"
  glass: "rgba(32,33,44,0.78)"
  glass-strong: "rgba(32,33,44,0.92)"
  light:
    bg: "#f2f0f5"
    bg-soft: "#eae7f1"
    surface-1: "#faf9fc"
    surface-2: "#ffffff"
    surface-3: "#f4f2f8"
    text: "#262735"
    text-2: "#656879"
    text-3: "#666879"
    accent: "#486443"
    on-accent: "#faf9fc"
    primary: "#455c3b"
    primary-fg: "#faf9fc"
typography:
  ui:
    fontFamily: Manrope
    fontSize: 14px
    lineHeight: 1.6
  display:
    fontFamily: Manrope
    fontSize: 34px
    fontWeight: 600
    letterSpacing: -0.02em
    lineHeight: 1.03
  mono:
    fontFamily: IBM Plex Mono
    fontSize: 11.5px
  micro:
    fontFamily: IBM Plex Mono
    fontSize: 10.5px
    letterSpacing: 0.12em
rounded:
  xs: 6px
  sm: 10px
  md: 14px
  lg: 20px
  xl: 28px
  full: 999px
spacing:
  1: 4px
  2: 8px
  3: 12px
  4: 16px
  5: 20px
  6: 24px
  7: 32px
  8: 40px
  9: 56px
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.primary-fg}"
    rounded: "{rounded.sm}"
    height: 44px
  button-primary-hover:
    backgroundColor: "{colors.primary-hover}"
    textColor: "{colors.primary-fg}"
    rounded: "{rounded.sm}"
  button-ghost:
    backgroundColor: "{colors.surface-1}"
    textColor: "{colors.text}"
    rounded: "{rounded.sm}"
    height: 44px
  card:
    backgroundColor: "{colors.surface-1}"
    textColor: "{colors.text}"
    rounded: "{rounded.lg}"
    padding: 20px
  input:
    backgroundColor: "{colors.bg-soft}"
    textColor: "{colors.text}"
    rounded: "{rounded.sm}"
    height: 44px
  glass:
    backgroundColor: "{colors.glass}"
    textColor: "{colors.text}"
    rounded: "{rounded.xl}"
  badge-success:
    backgroundColor: "{colors.sage}"
    textColor: "{colors.success-ink}"
    rounded: "{rounded.full}"
  badge-warning:
    backgroundColor: "{colors.butter}"
    textColor: "{colors.warn-ink}"
    rounded: "{rounded.full}"
  badge-danger:
    backgroundColor: "{colors.rose}"
    textColor: "{colors.danger-ink}"
    rounded: "{rounded.full}"
  tab-active:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.on-accent}"
    rounded: "{rounded.sm}"
---

## Overview

IstarCloud's design language is a calm, pastel control center: flat surfaces, generous radii, soft diffused shadows, and one interactive accent. The dark theme is the base; the light theme is a designed counterpart, not an inversion. The system is documented for people in `WEB-DESIGN-SYSTEM.md` and executed in `tokens.css`; this file is the agent-readable contract between them. Scope: this contract is IstarCloud only; the Design Lab tokens live in their own [`tokens.css`](Proyectos-Web-de-Ejemplo/Istar-Design-Lab/tokens.css) and are not synchronized from here.

Anti-slop filter: this system gives direction; the anti-slop principles in
[AGENTS.md](AGENTS.md) (§3, "Anti-slop principles") filter it. Every visual or
copy technique needs a one-line purpose; no AI-default clusters, no fabricated
content; liveliness (dials, focal point, identity motif) is required, not
assumed. Canonical skill: `../Skills/antislop/SKILL.md` (hub root), including
its PASS/FAIL Delivery Gate with concrete evidence. Apply to any IstarCloud
surface generated or reviewed from this contract, unless the task explicitly
instructs otherwise.

## Colors

- `accent` is the single interactive accent. On the light theme it is `light.accent`. Semantic colors (`success`, `warn`, `danger`, `info`) carry meaning and are always paired with text or an icon: color is never the only signal.
- Body text uses `text`; secondary uses `text-2`; tertiary metadata uses `text-3`.
- Documented contrast pairs (WCAG 2.2 AA): text on bg 13.03 light / 15.45 dark; text-2 on bg 4.87 light; accent on bg 5.84 light (green tokens) and 10.54 dark; success-ink on sage 4.75; warn-ink on butter 5.34; danger-ink on rose 5.26.
- Never use a raw hex in surface CSS: consume a token.
- v2.1 lavender palette: superseded (historical) — the live palette is the token set above (green). The vendored v2.1 document is a historical record only; do not copy its accent values.

## Typography

Two families only: Manrope for UI and display, IBM Plex Mono for micro-labels and code. Display sizes use `clamp()` in CSS: `clamp(34px, 5.6vw, 60px)` at weight 600-700 with -0.02em tracking. Micro-labels are uppercase mono at 10.5-11px with 0.12em tracking.

## Layout

- Content width: `--content-w` 1240px; panel content up to 1520px.
- Responsive targets: 360-389 small phone (one column, display >= 32px), 390-767 phone, 768-1023 tablet (2-column grids, drawer sidebar), 1024-1439 desktop, 1440-1920 wide desktop.
- Spacing scale 4/8/12/16/20/24/32/40/56. No arbitrary spacing in components.

## Elevation & Depth

Three surface levels only, never more than three visible at once:

1. Canvas (`bg`) with a very diluted pastel aurora (radial gradients only, no blur filter).
2. Surface (`surface-1` + 1px `line` + `shadow-2`) for cards, tables, lists.
3. Floating (`surface-2` or `glass` + backdrop blur `--blur-glass` (16px) saturate 1.2 + `shadow-3`) for modals, command palette, sidebar, topbar.

Glass is only for floating layers; never on dense lists or repeated cards (backdrop-filter per frame is expensive). Long internally scrolling content never sits inside glass.

## Shapes

Generous radii: 6 chips, 10 inputs/buttons, 14 small cards, 20 cards, 28 modals/large containers, 999 pills. Shadows are wide and diffuse, never hard.

## Motion & Micro-interactions

- Hover/press 120-180ms; view/toast/modal entrance 260-360ms; emphasis (theme switch, confirmation) 360-450ms with the spring curve.
- Entrances animate only `transform` and `opacity`, once per element (IntersectionObserver). Everything honors `prefers-reduced-motion: reduce` (duration .01ms, `scroll-behavior: auto`).
- Native scroll by default; no Lenis/GSAP in the product surfaces. No decorative loops; only loading indicators while work is pending.

## Voice & Content Strategy

Plain, specific, quiet. Buttons name the action ("Save invoice"), errors name the fix, empty states offer a next step. Spanish UI copy in Istar products; English for distributed technical surfaces. No filler, no exclamation marks, no generic "Something went wrong".

## Components

- Buttons: `.btn`, `.btn.primary`, `.btn.ghost`, `.btn.danger`, `.btn.sm`; minimum 44px (36px small); one primary action per view.
- Cards: `.card` on `surface-1` with hover `translateY(-2px)` and `line-strong` border.
- Inputs: 44px, persistent top labels, focus ring `0 0 0 3px accent-soft` plus accent border.
- Tables: mono 10px uppercase headers in `text-3`, rows separated by `line`, hover `surface-3`.
- Modals: `glass-strong` + blur, radius xl, Escape closes, focus trapped and returned.
- Status: `.status`/`.dot` with text always; an opaque response means unverified, never "healthy".
- Empty, loading, error and degraded states exist before a view is considered done.

## Raw-hex exceptions

Decided 2026-12-08. The only raw hex allowed outside `Frontend/web/shared/tokens.css` are the following inherited portal usages in `Frontend/portal/ds.css`; do not copy them into new surface CSS:

- `:225-226` — mask gradient `#000` (scrim/mask gradient inherited from the portal).
- `:645-646` — `prefers-contrast: more` line overrides (white / text ink; both values also exist in `tokens.css`).
- `:652` — `@media print` body background `#fff` and color `#000` (print rule inherited from the portal).

## Do's and Don'ts

- Do consume tokens; don't hardcode colors, spacing or radii.
- Do keep one accent and pastel semantics; don't add a second interactive color.
- Do put glass on floating layers only; don't put it on dense lists.
- Do propagate a token change to every generated copy in the same session. From the `IstarFormat/` root, run `cd Frontend && node scripts/sync-web-assets.mjs --check` (this enters `Frontend/`, as in `Frontend/README.md`).
- Do respect reduced motion and reduced transparency with real alternatives.
- Don't add a new component without its states and accessible name.
- Don't claim a contrast or accessibility pass without the measured test.
