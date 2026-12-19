---
name: design-system
description: "Builds and applies a design system: token architecture (primitive, semantic, component), naming rules, light/dark theme strategy, contrast verification, component specs, brand identity and voice, and Tailwind v4/shadcn mapping. Use when defining design tokens, theming, checking brand consistency, or starting a component library. Not for one-off page styling or visual hierarchy critique (→frontend-design), not for ready-made shadcn/21st.dev blocks (→ui-components), not for Istar house format or IstarFormat tokens (→istarformat), and not for accessibility-only audits of existing UI (→antislop-human)."
---

# Design system

A design system is a contract: tokens are the API, components are consumers, and documentation is the proof that both agree.

Istar house tokens live under `IstarFormat/Frontend/` (`IstarFormat/Frontend/web/shared/tokens.css`); use the `istarformat` skill to apply the Istar house format. This skill is for designing, auditing and extending token systems.

## Route by need

| Need | Read |
|---|---|
| Three-layer tokens, CSS variables, component specs, slide generation | `references/tokens/SKILL.md` |
| Full identity program, logo, corporate design deliverables | `references/design/SKILL.md` |
| Brand voice, messaging, asset management, consistency | `references/brand/SKILL.md` |
| Anthropic brand colors and typography | `references/anthropic-brand/SKILL.md` |
| Tailwind + shadcn/ui styling, accessible components, canvas | `references/styling/SKILL.md` |

## Token architecture

1. **Primitive** — raw values, named by scale: `--blue-600`, `--space-4`, `--radius-md`.
2. **Semantic** — intent, named by role: `--color-action`, `--color-surface`, `--text-muted`.
3. **Component** — local decisions: `--button-bg`, `--card-padding`.

Components consume semantic or component tokens, never primitives or raw hex.

**Naming rules**

- Name by purpose, not appearance: `--color-danger`, not `--color-red`.
- Pattern `--{category}-{role}-{variant}-{state}`: `--color-action-hover`, `--button-bg-hover`.
- One token, one job: reuse before adding, and a synonym needs a migration.
- States (`hover`, `active`, `focus-visible`, `disabled`, `loading`, `error`) live on the semantic or component layer, never as new primitives.

## Themes

- The semantic layer is the theme API: light and dark override semantics only, never primitives or component CSS.
- Drive themes with `.dark` (class) or `[data-theme="dark"]`, and set `color-scheme` per theme so native controls follow.
- CSS `light-dark()` is an option for values that flip with the scheme, but token names stay identical across themes.

## Contrast verification

WCAG 2.2 AA minimums, checked in every theme and state:

- Text: 4.5:1 (3:1 for large text, 18pt or 14pt bold).
- UI component boundaries, icons and focus indicators: 3:1 (SC 1.4.11 Non-text Contrast).
- Check hover, placeholder, disabled and error pairs too; disabled controls are exempt but should still read as disabled.
- Measure the rendered foreground/background pair, not the hex in the token file: opacity and alpha change the result.

## Workflow

1. Audit existing values and find near-duplicates.
2. Define primitives, then semantic aliases, then component tokens.
3. Document each token with its purpose and allowed contexts.
4. Build or refactor components against tokens.
5. Verify light and dark parity, contrast, and focus states.
6. Add a drift check: no raw colors or spacing in component code.

## Component spec anatomy

Every component spec covers: purpose; anatomy (parts and slots); variants × sizes; states (default, hover, active, focus-visible, disabled, loading, error); tokens consumed; content rules; accessibility contract (role, keyboard, focus); do/don't examples. Details in `references/tokens/references/component-specs.md`.

## Rules

- No hard-coded hex, px spacing, or font sizes in components.
- One token, one job; do not create synonyms without a migration.
- Dark mode is a token map, not a second stylesheet.
- Brand voice and visual identity must agree.
- Deprecate a token with a migration path, not a silent rename.

## Verification

Tests live in `references/*/scripts/tests/`. `scripts/verify.ps1 -Only
istarformat` runs BOTH the `Archive/IstarFormat-Skills-frozen-2026/` copies
(frozen snapshot of the test logic) and these live copies: the live run checks
the CURRENT layout, so a reorganized directory fails there instead of passing
unnoticed in the Archive. The live brand test resolves its starter template
under `references/tokens/templates/` (fixed 2026-12-16; the pre-reorganization
sibling path it used before no longer exists).

## References

- `references/tokens/` — token layers, CSS variables, component specs.
- `references/design/` — identity, logo, corporate deliverables.
- `references/brand/` — voice, messaging, assets.
- `references/anthropic-brand/` — Anthropic palette and typography.
- `references/styling/` — Tailwind/shadcn implementation.

