# Design system — tokens, sync, Lab↔Cloud mapping

Distillate only. Canonical sources (repo-relative to hub root):

- `IstarFormat/DESIGN.md` — agent-readable contract (frontmatter tokens +
  rationale). Normative for IstarCloud surfaces.
- `IstarFormat/Frontend/web/shared/tokens.css` — executable token source of
  the vendored Cloud snapshot. If prose and this file disagree, this file
  plus `DESIGN.md` win.
- `IstarFormat/Frontend/docs/WEB-DESIGN-SYSTEM.md` — vendored v2.1 document.
  **Its banner declares the lavender palette superseded (2026-12-08); treat
  the document as historical record.** Its structural rules (3 surface
  levels, states, motion discipline, responsive bands) still hold where
  `DESIGN.md` does not override them.
- `IstarFormat/Frontend/README.md` — snapshot scope and limits.
- `IstarFormat/Frontend/IMPORT.md` — provenance, dated snapshot, sync scope.

`Lab tokens.css ≠ Frontend/web/shared/tokens.css ≠ DESIGN.md Cloud`
(`IstarFormat/Web/README.md`). Never sync one universe from another; when
porting a pattern, map *semantics* and restyle with the destination tokens.

## Canonical tokens (Cloud vendored set)

Source of truth for values: `IstarFormat/Frontend/web/shared/tokens.css`,
mirrored in `IstarFormat/DESIGN.md` frontmatter (checker §17 requires every
`DESIGN.md` hex to exist in `tokens.css`). Dark is the base theme; light is
a designed counterpart, not an inversion.

| Role | Dark (`:root`) | Light (`html.light`) |
|---|---|---|
| `--bg` | `#171821` | `#f2f0f5` |
| `--bg-soft` | `#1c1d27` | `#eae7f1` |
| `--surface-1` | `#20212c` | `#faf9fc` |
| `--surface-2` | `#262735` | `#ffffff` |
| `--surface-3` | `#2e2f3d` | `#f4f2f8` |
| `--glass` / `--glass-strong` | `#20212c` mixes at 78% / 92% | `#faf9fc` mixes at 72% / 90% |
| `--line` / `--line-strong` | white 10% / 18% | ink 10% / 18% |
| `--text` / `--text-2` / `--text-3` | `#f0eff5` / `#b4b4c3` / `#a3a4b7` | `#262735` / `#656879` / `#666879` |
| `--accent` (single interactive accent) | `#bdcea4` | `#486443` |
| `--on-accent` | `#1b1a24` | `#faf9fc` |
| `--primary-bg` / `--primary-fg` / hover | `#bdcea4` / `#20291d` / `#d1dfbd` | `#455c3b` / `#faf9fc` / `#354c2e` |
| `--success` | `#9acb8f` | `#3e6a45` |
| `--warn` | `#efd98a` | `#775a12` |
| `--danger` | `#e9a0b0` | `#96364a` |
| `--info` | `#a9b6df` | `#4e5480` |
| Pastel identity tokens | `--sage #d8e4d0`, `--butter #f5ebaf`, `--rose #ead8df`, `--lavender #dcd7ea` | same pastels; semantic `-soft` surfaces derive from them |

Rules carried by these values:

- One interactive accent only. Semantic colors always pair with text or an
  icon; color is never the only signal.
- `lavender` remains a *pastel token*; it is no longer the accent. Do not
  reintroduce the v2.1 lavender accent (`#B7ACDF` dark / `#5F5887` light).
- Documented AA pairs (`DESIGN.md`): text on bg 13.03 light / 15.45 dark;
  text-2 on bg 4.87 light; accent on bg 5.84 light / 10.54 dark;
  success-ink on sage 4.75; warn-ink on butter 5.34; danger-ink on rose
  5.26. Do not claim a contrast pass without the measured test.

## Typography, spacing, shape

- Two families only: **Manrope** (UI + display; fallbacks Segoe UI Variable,
  system-ui) and **IBM Plex Mono** (micro-labels + code). Legacy aliases
  `--font`/`--sans`/`--serif`/`--mono` map onto these; `--serif` is an alias
  of display, titles do not use a serif in Cloud surfaces.
- Scale: `--fs-xs 11.5` · `--fs-sm 12.5` · `--fs-base 14` · `--fs-md 15` ·
  `--fs-lg 17` · `--fs-xl 20` · `--fs-2xl 26`. Body 14px/1.6. Display:
  `clamp(34px, 5.6vw, 60px)`, weight 600–700, tracking −0.02em, line-height
  1.03. Micro-labels: mono 10.5–11px uppercase, 0.12em tracking.
- Spacing scale only: 4 / 8 / 12 / 16 / 20 / 24 / 32 / 40 / 56
  (`--sp-1`…`--sp-9`). No arbitrary spacing in components.
- Radii: 6 chips · 10 inputs/buttons · 14 small cards · 20 cards · 28
  modals/large containers · 999 pills. Shadows wide and diffuse
  (`--shadow-1/2/3`), never hard.
- Layout: `--content-w 1240px`; panel content up to 1520px. Bands:
  360–389 small phone (one column, display ≥32px) · 390–767 phone ·
  768–1023 tablet (2-col grids, drawer sidebar) · 1024–1439 desktop ·
  1440–1920 wide.

## Surfaces, states, motion, a11y

- **Three levels, never more visible at once:** (1) canvas `--bg` + very
  diluted pastel aurora (radial gradients only, no blur filter);
  (2) surface `--surface-1` + 1px `--line` + `--shadow-2` (cards, tables,
  lists); (3) floating `--surface-2`/`--glass` + backdrop blur + `--shadow-3`
  (modals, command palette, sidebar, topbar). Glass only on floating layers:
  never on dense lists, repeated cards, or long internally scrolling content
  (`backdrop-filter` per frame is expensive). Prose contract: blur 14px
  saturate 1.2; the executable token is `--blur-glass: 16px` in
  `tokens.css` — consume the token, do not hardcode either number.
- **States are part of the component:** empty, loading, error, and degraded
  states exist before a view is done. Status (`.status`/`.dot`) always
  carries text; an opaque response means *unverified*, never "healthy".
  One primary action per view; buttons name the action ("Save invoice");
  errors name the fix; empty states offer a next step.
- **Targets & focus:** controls ≥44px (36px small); `:focus-visible` always
  visible (`outline: 2px solid var(--accent)`, `outline-offset: 2px`;
  inputs add `0 0 0 3px var(--accent-soft)` + accent border). Full keyboard
  operation: Escape closes modals/sidebar, focus trapped in modal and
  returned to the trigger, arrow navigation in the palette, skip-link to
  main, heading hierarchy without jumps. `aria-live="polite"` on metrics/
  states; `role="alert"` on form errors; icons get accessible names or
  `aria-hidden="true"` when decorative.
- **Motion:** hover/press 120–180ms; view/toast/modal entrance 260–360ms;
  emphasis 360–450ms with the spring curve. Entrances animate only
  `transform` and `opacity`, once per element (IntersectionObserver).
  Everything honors `prefers-reduced-motion: reduce` (duration .01ms,
  `scroll-behavior: auto`) and `prefers-contrast: more` (stronger borders,
  no transparency on text). Cloud product surfaces: native scroll, no
  Lenis/GSAP, no decorative loops (loading indicators only while pending).
  That Cloud restriction does not ban expressive motion in other projects
  when appropriate and accessible (`IstarFormat/Frontend/README.md`).
- **Voice:** plain, specific, quiet. Spanish UI copy in Istar products;
  English for distributed technical surfaces. No filler, no exclamation
  marks, no generic "Something went wrong".

## Sync flow (vendored snapshot)

Single source: `IstarFormat/Frontend/web/shared/tokens.css` +
`IstarFormat/Frontend/web/shared/theme.js`. Generator:
`IstarFormat/Frontend/scripts/sync-web-assets.mjs` (no dependencies, no
network). Write mode propagates tokens/theme into the generated copies
under `IstarFormat/Frontend/` (portal, src/web, player, theme.js and
logo/favicon copies) and the example
`IstarFormat/Proyectos-Web-de-Ejemplo/IstarCloud-Design-System/tokens.css`;
the sync script is the exact list. Generated token blocks are never edited
by hand.

```powershell
# from the IstarFormat/ root (check only, exit 1 on drift, writes nothing):
cd Frontend && node scripts/sync-web-assets.mjs --check
# from inside IstarFormat/Frontend/ the same script runs as:
node scripts/sync-web-assets.mjs            # write mode
node scripts/sync-web-assets.mjs --check    # verify after writing
```

- A token change propagates to every generated copy **in the same session**,
  then `--check` must pass. Propagate, then re-run verification; never ship
  a drifted copy.
- Deliberate exception: the example `theme.js` in
  `IstarCloud-Design-System/` is a frozen snapshot and is **not** synced.
- `--check` verifies consistency *within this vendored copy only*. It does
  not compare against live IstarClaw, and drift versus IstarClaw is
  invisible to it (Player CSS/logo already differ; see
  `IstarFormat/Frontend/README.md`).
- **Dated snapshot:** vendored 2026-11-20 from the sibling IstarClaw repo
  (conceptual path `../IstarClaw`). Anchor SHA-256 of
  `web/shared/tokens.css` as of 2026-12-08 is recorded in
  `IstarFormat/Frontend/IMPORT.md` (recompute with `Get-FileHash` there).
  Refresh = copy manually from the sibling repo, update both dates +
  fingerprint, run sync write + `--check`, then `Test-RepoDocs.ps1`
  (its §17 requires every `DESIGN.md` hex in `tokens.css`).

## Lab ↔ Cloud mapping

- **Design Lab** (`IstarFormat/Proyectos-Web-de-Ejemplo/Istar-Design-Lab/`):
  provisional identity exploration, tokens in its own `tokens.css`
  (graphite/paper/sage primitives; semantic `--bg/--surface/--ink/--accent/
  --success/--warning/--danger/...`). Appearance via attributes on `<html>`
  (`data-theme` dark/light/oled, `data-accent` sage-default/lavender/
  butter/rose, `data-motion`, `data-glass`); sage is the *absence* of
  `data-accent`. Seven hash-routed surfaces; start at its README "Mapa para
  agentes", then one surface card, then the cited source file/function.
  Lab wins for experimental patterns only.
- **Cloud** (this reference's token table): destination product contract.
  For an IstarCloud surface, `DESIGN.md` + vendored Cloud tokens win over
  any Lab pattern. The runnable example
  `Proyectos-Web-de-Ejemplo/IstarCloud-Design-System/` consumes a synced
  copy of the Cloud tokens (its `theme.js` stays frozen by design).
- **Translating a Lab pattern to a product:** keep behavior, states, and
  invariants (semantic tokens, reduced-motion/transparency alternatives,
  visible focus destination, cleanup on exit, simulation labels, motion
  that can pause); restyle with the destination product's tokens. Map by
  role (background, border, solid accent, text), never by raw step number
  or hex: each token universe numbers and names its steps differently. Do
  not copy Lab density or CSS wholesale, and do not copy Lab accent
  experiments (lavender/butter/rose `data-accent`) into Cloud surfaces.

## Raw-hex exceptions (complete list)

Decided 2026-12-08 (`IstarFormat/DESIGN.md` § "Raw-hex exceptions"). The
only raw hex allowed outside `Frontend/web/shared/tokens.css` are inherited
portal usages in `Frontend/portal/ds.css`: the `#000` scrim/mask gradient
(`:225-226` in that file's numbering), the `prefers-contrast: more` line
overrides (`:645-646`), and the `@media print` `#fff`/`#000` rule (`:652`).
Do not copy them into new surface CSS; new code consumes tokens. Anything
else raw-hex in surface CSS is a defect, not an exception.
