# Token Architecture

Three-layer token system for scalable, themeable design systems.

## Layer Overview

```
┌─────────────────────────────────────────┐
│  Component Tokens                       │  Per-component overrides
│  --button-bg, --card-padding            │
├─────────────────────────────────────────┤
│  Semantic Tokens                        │  Purpose-based aliases
│  --color-primary, --spacing-section     │
├─────────────────────────────────────────┤
│  Primitive Tokens                       │  Raw design values
│  --color-blue-600, --space-4            │
└─────────────────────────────────────────┘
```

## Why Three Layers?

| Layer | Purpose | When to Change |
|-------|---------|----------------|
| Primitive | Base values (colors, sizes) | Rarely - foundational |
| Semantic | Meaning assignment | Theme switching |
| Component | Component customization | Per-component needs |

## Layer 1: Primitive Tokens

Raw design values without semantic meaning.

```css
:root {
  /* Colors */
  --color-gray-50: #F9FAFB;
  --color-gray-900: #111827;
  --color-blue-500: #3B82F6;
  --color-blue-600: #2563EB;

  /* Spacing (4px base) */
  --space-1: 0.25rem;  /* 4px */
  --space-2: 0.5rem;   /* 8px */
  --space-4: 1rem;     /* 16px */
  --space-6: 1.5rem;   /* 24px */

  /* Typography */
  --font-size-sm: 0.875rem;
  --font-size-base: 1rem;
  --font-size-lg: 1.125rem;

  /* Radius */
  --radius-sm: 0.25rem;
  --radius-default: 0.5rem;
  --radius-lg: 0.75rem;

  /* Shadows */
  --shadow-sm: 0 1px 2px rgb(0 0 0 / 0.05);
  --shadow-default: 0 1px 3px rgb(0 0 0 / 0.1);
}
```

## Layer 2: Semantic Tokens

Purpose-based aliases that reference primitives.

```css
:root {
  /* Background */
  --color-background: var(--color-gray-50);
  --color-foreground: var(--color-gray-900);

  /* Primary */
  --color-primary: var(--color-blue-600);
  --color-primary-hover: var(--color-blue-700);

  /* Secondary */
  --color-secondary: var(--color-gray-100);
  --color-secondary-foreground: var(--color-gray-900);

  /* Muted */
  --color-muted: var(--color-gray-100);
  --color-muted-foreground: var(--color-gray-500);

  /* Destructive */
  --color-destructive: var(--color-red-600);
  --color-destructive-foreground: white;

  /* Spacing */
  --spacing-component: var(--space-4);
  --spacing-section: var(--space-6);
}
```

## Layer 3: Component Tokens

Component-specific tokens referencing semantic layer.

```css
:root {
  /* Button */
  --button-bg: var(--color-primary);
  --button-fg: white;
  --button-hover-bg: var(--color-primary-hover);
  --button-padding-x: var(--space-4);
  --button-padding-y: var(--space-2);
  --button-radius: var(--radius-default);

  /* Input */
  --input-bg: var(--color-background);
  --input-border: var(--color-gray-300);
  --input-focus-ring: var(--color-primary);
  --input-padding: var(--space-2) var(--space-3);

  /* Card */
  --card-bg: var(--color-background);
  --card-border: var(--color-gray-200);
  --card-padding: var(--space-4);
  --card-radius: var(--radius-lg);
  --card-shadow: var(--shadow-default);
}
```

## Dark Mode

Override semantic tokens for dark theme:

```css
.dark {
  --color-background: var(--color-gray-900);
  --color-foreground: var(--color-gray-50);
  --color-muted: var(--color-gray-800);
  --color-muted-foreground: var(--color-gray-400);
  --color-secondary: var(--color-gray-800);
}
```

## Theme Strategy

- **Semantic layer = theme API.** Themes override semantic (and optionally component) tokens; primitives and component CSS never change per theme.
- **Selector:** `.dark` class or `[data-theme="dark"]` attribute; keep exactly one mechanism per project.
- **Native UI:** set `color-scheme: light` / `color-scheme: dark` per theme so form controls, scrollbars and system colors follow.
- **`light-dark()`:** usable for values that only flip with the scheme (`color: light-dark(var(--gray-900), var(--gray-50))`) when `color-scheme` is set. Token names stay identical; only the resolved value changes.
- **Parity check:** every semantic token defined in light must exist in dark (even if it maps to the same primitive).

## Contrast Verification

Check token pairs, not individual colors, in every theme and state.

| Pair | Minimum (WCAG 2.2 AA) |
|------|----------------------|
| Body text on its surface | 4.5:1 |
| Large text (≥18pt or ≥14pt bold) | 3:1 |
| UI boundaries, icons, focus indicators | 3:1 (SC 1.4.11) |
| Placeholder / disabled / error text | as close as possible; disabled controls are exempt but must read as disabled |

- Verify hover, active, focus-visible, selected and destructive pairs, not only the default state.
- Compute from the final rendered colors: alpha, opacity and overlays change the result.
- Tools: the contrast checker in the `antislop-human` skill, or any WCAG contrast calculator.

## Naming Convention

```
--{category}-{item}-{variant}-{state}

Examples:
--color-primary           # category-item
--color-primary-hover     # category-item-state
--button-bg-hover         # component-property-state
--space-section-sm        # category-semantic-variant
```

Rules:

1. **Purpose over appearance:** `--color-danger`, not `--color-red`; `--text-muted`, not `--text-gray-500`.
2. **Stable and honest:** a name must not lie after a theme change; avoid values in names (`--blue-500`) outside the primitive layer.
3. **One job per token:** if two names map to the same value, keep one and migrate the other.
4. **States are suffixes:** `-hover`, `-active`, `-focus-visible`, `-disabled`, `-loading`, `-error`.
5. **Pair foreground with its surface:** `--color-surface` + `--color-surface-foreground` (shadcn convention: `primary` / `primary-foreground`).
6. **Deprecate, don't rename silently:** keep the old name as an alias with a migration note.

## Categories

| Category | Examples |
|----------|----------|
| color | primary, secondary, muted, destructive |
| space | 1, 2, 4, 8, section, component |
| font-size | xs, sm, base, lg, xl |
| radius | sm, default, lg, full |
| shadow | sm, default, lg |
| duration | fast, normal, slow |

## File Organization

```
tokens/
├── primitives.css     # Raw values
├── semantic.css       # Purpose aliases
├── components.css     # Component tokens
└── index.css          # Imports all
```

Or single file with layer comments:

```css
/* === PRIMITIVES === */
:root { ... }

/* === SEMANTIC === */
:root { ... }

/* === COMPONENTS === */
:root { ... }

/* === DARK MODE === */
.dark { ... }
```

## Migration from Flat Tokens

Before (flat):
```css
--button-primary-bg: #2563EB;
--button-secondary-bg: #F3F4F6;
```

After (three-layer):
```css
/* Primitive */
--color-blue-600: #2563EB;
--color-gray-100: #F3F4F6;

/* Semantic */
--color-primary: var(--color-blue-600);
--color-secondary: var(--color-gray-100);

/* Component */
--button-bg: var(--color-primary);
--button-secondary-bg: var(--color-secondary);
```

## W3C DTCG Alignment

The Design Tokens Community Group format is a **Draft Community Group Report**, not a W3C standard; check the current draft at https://www.designtokens.org/tr/drafts/format/ before implementing.

Token JSON format (DTCG, `$`-prefixed properties, `.tokens.json` extension):

```json
{
  "color": {
    "blue": {
      "600": {
        "$type": "color",
        "$description": "Brand blue, 600 step",
        "$value": {
          "colorSpace": "srgb",
          "components": [0.145, 0.388, 0.922],
          "hex": "#2563EB"
        }
      }
    }
  },
  "button": {
    "background": {
      "$description": "Alias of the semantic action color",
      "$value": "{color.action}"
    }
  }
}
```

- `$value` (required), `$type` (inheritable from groups), `$description`, `$extensions`, `$deprecated`.
- Aliases use `{group.token}` syntax (JSON Pointer is also supported in the 2025.10 draft).
- Composite types: `shadow`, `typography`, `border`, `transition`, `gradient`, `strokeStyle`.
