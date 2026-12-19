---
name: frontend-design
description: "Design or review a frontend interface: visual hierarchy, typography, spacing, color, motion, accessibility, and UX copy. Use for new UI, redesigns, critiques, polish, or when a design feels bland, overloaded, or generic. Not when a motion engine is the deliverable (→web-motion), a ready-made component library (→ui-components), a token system (→design-system), or a 1:1 visual reference reproduction (→antislop-pixel)."
---

# Frontend design

Design decisions first, pixels second. A page is a hierarchy of attention, not a pile of components.

## Route by need

| Need | Read |
|---|---|
| Audit, critique, polish, or harden an existing interface | `references/impeccable/SKILL.md` (in-hub summary/router; playbooks live in the globally installed impeccable skill) |
| Gesture-driven UI, springs, materials, optical type, Apple feel | `references/apple-design/SKILL.md` |
| Style, palette, font pairing, UX rules, chart or icon lookup | `references/ui-ux-data/SKILL.md` |

## Workflow

1. Write the brief in one sentence: who uses it, what they must do, what must be true after.
2. List constraints: stack, brand, content, performance, accessibility, breakpoints.
3. Establish hierarchy before styling: one primary action, one focal point per view.
4. Set the spacing and type scales; use them consistently.
5. Choose one accent color and a neutral ramp; verify contrast.
6. Design states: empty, loading, error, success, disabled, focus, hover.
7. Add motion only where it explains a change; respect reduced motion.
8. Review at 320, 768, 1280, and 1440 px; then review with keyboard only.

## Rules

- Avoid the generic AI look: no random gradients, no three equal cards as the default answer, no icon soup.
- One accent; everything else is neutral.
- Body text at least 16 px; line length 45-75 characters.
- Never remove a focus ring without replacing it.
- Text and controls must meet WCAG AA contrast.
- Motion must be interruptible and must not block input.
- Prefer real content over lorem ipsum for layout decisions.

## References

- `references/impeccable/` — design audit, UX review, anti-patterns, polish.
- `references/apple-design/` — fluid motion, gestures, materials, typography.
- `references/ui-ux-data/` — searchable styles, palettes, fonts, UX guidelines, icons, charts.

