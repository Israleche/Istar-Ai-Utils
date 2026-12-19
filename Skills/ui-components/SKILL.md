---
name: ui-components
description: "Selects and integrates UI component sources for React/Next interfaces: shadcn/ui primitives, 21st.dev, KokonutUI and Skiper UI. Use when a project needs ready-made primitives, blocks or premium animated components, or when an existing shadcn registry/CLI workflow must be configured, installed or debugged. Not for designing an interface from scratch (frontend-design), building a token or brand system (design-system), reproducing a screenshot 1:1 (antislop-pixel) or Istar house-format surfaces (istarformat)."
---

# UI components

Start from owned primitives, then add a premium block only when it earns its complexity.

## Route by need

| Need | Source | Read |
|---|---|---|
| Base primitives, forms, dialogs, tables, chat primitives, theming, `components.json` | shadcn/ui | `references/shadcn/SKILL.md` |
| AI chat/agent UI, animated cards, buttons, inputs, backgrounds | KokonutUI | `references/kokonutui/SKILL.md` |
| Unusual, high-detail micro-interactions (cursor trails, reveals, dynamic island) | Skiper UI | `references/skiper/SKILL.md` |
| Broad catalog search (12K+ items, 700+ authors), heroes, pricing sections, shaders | 21st.dev | `references/21st/SKILL.md` |

Source choice in order: is it a primitive? shadcn. Is it app/AI UI? KokonutUI. Is it an
unusual interaction? Skiper. Still nothing? search 21st.dev before hand-writing it.

## Install: copy-in vs CLI

Registry items are **source code, not packages**: the CLI writes the file into the repo and
you own it from then on. There is no semver for a component, so provenance is the commit.

- **Never `@latest` in a repo.** Pin the CLI once as a devDependency
  (`pnpm add -D shadcn@<version>`) and run the local binary (`pnpm exec shadcn add ...`).
  `npx shadcn@latest` is only for a throwaway shell outside a repo. Same for
  `@21st-dev/cli` when a script depends on it.
- **Preview before writing:** `shadcn add <item> --dry-run`, `--diff <file>`, `--view`.
  Commit before any `--overwrite`.
- **Read the added file after every install:** missing sub-components, hardcoded import
  paths, icon library mismatch, undeclared dependencies.
- **Copy-in by hand** only when the CLI cannot run (no `components.json`, no registry):
  install the declared dependencies yourself and note source URL + date in the file header.
- Do not install two primitives for the same job.

## Workflow

1. Read project context: `shadcn info --json` (aliases, base radix/base/aria, icon library,
   Tailwind version) or `components.json` directly.
2. Check what is already installed before adding anything.
3. Search (`shadcn search`, `21st find`), preview (`shadcn view`), then add.
4. Review the added file and fix imports/composition.
5. Replace hardcoded values with project tokens (see Styling).
6. Verify accessibility (see checklist), then remove demo-only code and unused imports.

## Styling with tokens

- Never raw colors (`bg-blue-500`, `text-emerald-600`, hex) in a copied component. Use
  semantic pairs: `bg-primary text-primary-foreground`, `muted-foreground`, `destructive`,
  `border-border`, `ring-ring`, `chart-1..5`.
- Need a new token? Define it in `:root` and `.dark`, then expose it with `@theme inline`
  (Tailwind v4) instead of inlining the value.
- `className` is for layout, not for overriding the component's own colors or typography.
- Prefer built-in `variant`/`size` before custom classes.

## Accessibility verification

- **Keyboard:** Tab reaches every control; Enter/Space activate; Esc closes overlays; arrow
  keys work inside menus, tabs and selects.
- **Focus:** visible ring, focus returns to the trigger on close, no trap leaks.
- **Labels:** every input has a label; icon-only buttons get `aria-label`;
  Dialog/Sheet/Drawer always need a Title (`sr-only` if visually hidden).
- **States:** `aria-invalid` on the control + `data-invalid` on the field; async status in a
  live region.
- **Contrast:** text ≥ 4.5:1, large text and UI borders ≥ 3:1, checked in light and dark.
- **Motion:** honor `prefers-reduced-motion` (`useReducedMotion`); not every catalog
  component does it for you.
- A component that cannot be keyboard-operated is not done.

## Rules

- Own the code you copy; keep it consistent with the local style.
- Check the license before copying a block (free tiers often require attribution).
- Prefer composition over a monolithic block.
- Keep bundle impact visible; lazy-load heavy interactive components.
- Commit the component source; never fetch registry items at build time in CI.

## References

- `references/shadcn/SKILL.md` — shadcn/ui project management, CLI and composition.
- `references/kokonutui/SKILL.md` — KokonutUI registry and components.
- `references/skiper/SKILL.md` — Skiper UI components (free and Pro).
- `references/21st/SKILL.md` — 21st.dev catalog, CLI and install flow.
