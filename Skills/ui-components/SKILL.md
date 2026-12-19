---
name: ui-components
description: "Select and integrate UI component sources: shadcn/ui primitives, 21st.dev blocks, KokonutUI, and Skiper UI. Use when building React/Next interfaces that need ready-made, premium, or unusual components without reinventing primitives. Not for static/vanilla HTML with no React/Next or ready-made blocks."
---

# UI components

Start from owned primitives, then add a premium block only when it earns its complexity.

## Route by need

| Need | Read |
|---|---|
| Base primitives, forms, dialogs, tables, theming, `components.json` | `references/shadcn/SKILL.md` |
| Marketing or hero blocks, animated sections, premium patterns | `references/21st/SKILL.md` |
| Polished React/Tailwind blocks with Motion | `references/kokonutui/SKILL.md` |
| Unusual, highly crafted shadcn-compatible components | `references/skiper/SKILL.md` |

## Workflow

1. Check whether the project already has a primitive for the job.
2. If not, choose the smallest source that fits: shadcn first, then a catalog block.
3. Copy the component into the project; do not add a runtime dependency for a block.
4. Replace hard-coded values with the project's design tokens.
5. Verify keyboard, focus, labels, and contrast.
6. Remove unused imports and demo-only code.

## Rules

- Own the code you copy; keep it consistent with the local style.
- Do not install two primitives for the same job.
- Check the license before copying a block.
- Prefer composition over a monolithic block.
- Keep bundle impact visible; lazy-load heavy interactive components.
- A component that cannot be keyboard-operated is not done.

## References

- `references/shadcn/` — shadcn/ui project management and composition.
- `references/21st/` — 21st.dev catalog and install flow.
- `references/kokonutui/` — KokonutUI components.
- `references/skiper/` — Skiper UI components.

