---
name: design-system
description: "Build and apply a design system: token architecture (primitive, semantic, component), brand identity and voice, component specs, themes, and Tailwind/shadcn styling. Use for tokens, theming, brand consistency, or a component library. Not for one-off page styling (→frontend-design)."
---

# Design system

A design system is a contract: tokens are the API, components are consumers, and documentation is the proof that both agree.

## Route by need

| Need | Read |
|---|---|
| Three-layer tokens, CSS variables, component specs, slide generation | `references/tokens/SKILL.md` |
| Full identity program, logo, corporate design deliverables | `references/design/SKILL.md` |
| Brand voice, messaging, asset management, consistency | `references/brand/SKILL.md` |
| Anthropic brand colors and typography | `references/anthropic-brand/SKILL.md` |
| Tailwind + shadcn/ui styling, accessible components, canvas | `references/styling/SKILL.md` |

## Token architecture

1. **Primitive** — raw values: `--blue-600`, `--space-4`, `--radius-md`.
2. **Semantic** — intent: `--color-action`, `--color-surface`, `--text-muted`.
3. **Component** — local decisions: `--button-bg`, `--card-padding`.

Components consume semantic or component tokens, never primitives or raw hex.

## Workflow

1. Audit existing values and find near-duplicates.
2. Define primitives, then semantic aliases, then component tokens.
3. Document each token with its purpose and allowed contexts.
4. Build or refactor components against tokens.
5. Verify light and dark parity, contrast, and focus states.
6. Add a drift check: no raw colors or spacing in component code.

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

