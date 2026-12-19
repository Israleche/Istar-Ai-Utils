---
name: antislop-human
description: "Human and accessibility skill for antislop. Contrast, keyboard, focus, WCAG 2.2, ARIA, states, and interaction affordances for real people, including the contrast checker. Load with the core. Use when building/editing UI with antislop active, or auditing accessibility (contrast, keyboard, focus, screen reader, WCAG). Not for backend or test-only work, general design direction (frontend-design), reproducing a screenshot pixel-for-pixel (antislop-pixel), or non-accessibility slop review alone (antislop core)."
allowed-tools: Bash(python *), Bash(python3 *), Read, Write, Edit, Glob, Grep
---
# antislop-human

> Anti Slop: Rules for AI Coding Agents. Human skill

> Part of the antislop system. Read together with `../antislop/SKILL.md` (the core). This skill deep-dives the human concern: the UI must stay usable by people with different eyes, hands, and setups. Contrast, keyboard, focus, states, and the mobile details that exclude people.

## How to use this skill

- Load together with `../antislop/SKILL.md` whenever the task builds or edits UI. The core holds the mechanism (the purpose test, the three tiers, the Delivery Gate); this skill holds the human-side depth: the parts of a UI that exclude people with different eyes, hands, and setups.
- Every entry has the same shape: **Tell** (the pattern), **Why** (who it excludes, and why it reads as unfinished), **Fix** (what to do instead), with the governing core rule cited as R-XX.
- Accessibility is not a checklist of extras bolted on at the end. It is part of the core promise that "the UI holds up" (C-4). The Delivery Gate in the core remains the gate; the "Human Skill Checklist" at the end of this file is the supplement to run alongside it.
- The contrast checker (formula + reference table + script) lives in this skill. Use it for every color pairing you cannot verify by eye.
- This skill keeps only the mobile details that exclude people: zooming, and the on-screen keyboard.

## Color & Contrast

### Low-Contrast Text

- **Tell:** light grey text on a white or near-white background, thin body text, muted labels chosen because they look "elegant" but are hard to read.
- **Why:** it excludes low-vision users and everyone in bright light. It is a visual choice made without checking the standard, which is exactly the kind of default the filter exists to catch.
- **Fix:** meet WCAG AA minimums (R-25): 4.5:1 for normal text, 3:1 for large text. "Large" is a size and weight, not a feeling: at least 24px regular (18pt) or 18.66px bold (14pt). A 20px medium heading is normal text and needs 4.5:1. Compute the ratio; do not eyeball it.

### Text Over a Photo or Gradient

- **Tell:** white text placed directly over an image or gradient that is light in some areas, checked at one bright spot only.
- **Why:** contrast is local. Where the image is light, the text drops below 4.5:1 even if the hero still "looks" fine. R-25 requires testing the whole area the text passes over, not a single point.
- **Fix:** add a scrim or a solid color block behind the text, then verify the worst spot, not the best. If any part of the text area fails, the treatment fails.

### The Grey-on-Grey Hallucination

- **Tell:** "dark grey on black" or "light grey on white" claimed to pass AA without a computation.
- **Why:** this is the most common accessibility hallucination. The eye overestimates contrast on grey pairs, and agents repeat the claim because it sounds plausible. #555555 on black is 2.8:1. It fails.
- **Fix:** never assert a pairing passes. Run the contrast checker (below) or apply the formula. When neither is possible, use the reference table.

### Non-Text Contrast

- **Tell:** interactive components (buttons, icons, input borders, focus indicators, chart segments) distinguished from their background by less than 3:1.
- **Why:** non-text UI carries information by shape and edge. When the edge is a hair of tint, low-vision users cannot find the control. The same bar applies to states like hover and selected.
- **Fix:** give every component boundary and every status indicator a 3:1 ratio against adjacent colors (WCAG 1.4.11). Pair icons with a text label that meets 4.5:1.

### The Contrast Checker

The home of the contrast checker. Three layers, from most to least convenient:

**The local script (checker of record).** When a script runtime is available and the file is present, run it instead of computing by hand. `contrast-check.py` ships in this skill's folder (next to this `SKILL.md`). Run it with `python3` on macOS and Linux, `python` on Windows:

```bash
python3 contrast-check.py "#FFFFFF" "#777777"
# normal text: FAIL (4.48 < 4.5)
# large text:  PASS (4.48 >= 3.0)
```

Run it from this skill's folder (the folder containing this `SKILL.md`), or point the path at wherever that folder is installed. The script exists so agents stop hallucinating AA. It takes two hex colors and prints the ratio and the verdict for both text sizes. No MCP or Claude-plugin tool is required in this hub. If the file is missing, the formula and table below are complete on their own. Never block on the script.

**The formula (WCAG 2.x).**

1. Contrast ratio = (L1 + 0.05) / (L2 + 0.05), where L1 is the lighter relative luminance and L2 the darker.
2. Relative luminance L of one color: convert each channel to 0-1 (`c = hex / 255`), then linearize: if `c <= 0.03928`, `c_lin = c / 12.92`; otherwise `c_lin = ((c + 0.055) / 1.055)^2.4`.
3. `L = 0.2126*R + 0.7152*G + 0.0722*B`.
4. Compare the unrounded ratio: 4.5:1 for normal text, 3:1 for large text (24px regular or 18.66px bold, per WCAG 1.4.3 and R-25). Round only for display, so a pairing at 4.498:1 prints as 4.50 and still fails 4.5:1. The maximum ratio is 21.0 (black on white).

**The reference table** (common pairings, computed with the formula):

| Pairing (text on background) | Ratio | Normal text (4.5) | Large text (3.0) |
|------------------------------|-------|-------------------|------------------|
| Black on white | 21.00 | Pass | Pass |
| White on black | 21.00 | Pass | Pass |
| White on #333333 | 12.63 | Pass | Pass |
| White on #666666 | 5.74 | Pass | Pass |
| #777777 on white | 4.48 | Fail | Pass |
| #777777 on #070707 | 4.50 | Fail | Pass |
| White on #888888 | 3.54 | Fail | Pass |
| White on #999999 | 2.85 | Fail | Fail |
| #555555 on black | 2.82 | Fail | Fail |

The `#777777 on #070707` row is the near-threshold case: 4.4983:1 rounds to 4.50 for display and still fails 4.5:1.

Read the table as a sanity check, not as a substitute. Any pairing not listed, or anything near a threshold, goes through the formula or the script.

## Keyboard

### Removed Focus Outline

- **Tell:** `outline: none` or `outline: 0` with no replacement focus style.
- **Why:** keyboard users cannot see where they are. It is the fastest way to make a UI unusable without a mouse, and R-32 forbids it outright.
- **Fix:** keep or replace the outline with a visible `:focus-visible` style that meets the same contrast bar (3:1 against its neighbors). Never set `outline: none` without a replacement.

### Mouse-Only Patterns

- **Tell:** menus that open on hover only, dropdowns that click-open but do not keyboard-open, drag-and-drop with no keyboard fallback.
- **Why:** each one excludes keyboard and assistive-technology users (R-32). If a control cannot be reached and operated by Tab, Enter, or Space, it does not exist for a whole group of people.
- **Fix:** every interactive element is reachable and operable by keyboard (R-32): logical tab order following visual order, activation with Enter or Space, and dialogs closable with Escape (R-26).

### Broken Tab Order

- **Tell:** focus jumps around the page, skips content, or lands on hidden elements because the DOM order does not match the visual order.
- **Why:** tab order that reads the code order instead of the visual order makes navigation unpredictable (R-32). Users lose their place and the page feels broken.
- **Fix:** keep the source order matching the visual order, add skip links for long pages, and never give real content `tabindex="-1"` unless it is part of a controlled focus trap such as a dialog. Positive `tabindex` values are the same trap from the other side: never use them to fake order.

### Focus Lost Behind Sticky Chrome

- **Tell:** a sticky header, cookie banner, or chat widget covers the focused element; tabbing through a long page scrolls the target under the fixed bar.
- **Why:** WCAG 2.2 added 2.4.11 Focus Not Obscured (Minimum, AA) exactly because focus that exists but cannot be seen is focus that is lost.
- **Fix:** `scroll-padding-top` equal to the sticky header height, keep overlays dismissible, and verify by tabbing the whole page with the header pinned. No focused element may be entirely hidden; 2.4.12 (AAA) asks that none of it is.

### Dialog, Menu and Tabs Baselines

Native first: `<dialog>` opened with `showModal()` gives the focus trap, the Escape close, and the inert background for free. When the pattern is hand-built, it must meet this minimum (full markup in [references/A11Y-PATTERNS.md](references/A11Y-PATTERNS.md)):

- **Dialog:** `role="dialog"` + `aria-modal="true"` only when the background really is inert, a name via `aria-labelledby` pointing at the visible title, focus moved inside on open, Tab and Shift+Tab cycling inside, Escape closes, and focus returned to the trigger on close.
- **Menu button:** `aria-expanded` and `aria-controls` on the trigger; Enter, Space, or ArrowDown opens and focuses the first item; arrows move between items; Escape closes and returns focus; Tab closes and moves on.
- **Tabs:** `role="tablist"`, `role="tab"`, `role="tabpanel"`, `aria-selected`, and `aria-controls`; roving `tabindex` (0 on the active tab, -1 on the rest); Arrow keys switch tabs, Home/End jump to the ends; the panel is labelled by its tab.

## Focus & States

### Weak or Invisible Focus Indicator

- **Tell:** a focus ring the same color as the background, a ring that only appears on hover, or an indicator thinner than a 1px border.
- **Why:** the focus indicator is how keyboard users know where they are. If it fails the contrast bar or only shows on hover, keyboard-only use breaks (R-32, R-34).
- **Fix:** a visible focus indicator on every interactive element, 3:1 against adjacent colors, in every theme you ship. Style `:focus-visible` rather than removing the ring: it keeps the indicator for keyboard and programmatic focus while a mouse click stays quiet. Never `outline: none` without a replacement. Do not rely on the browser default in a custom theme; check it in dark and light mode, and in forced-colors mode where the outline falls back to system colors. 2.4.13 Focus Appearance (AAA) additionally asks for enough area and contrast to see the ring, not just its existence.

### Color-Only Feedback

- **Tell:** success, error, and status communicated only by color: red error text, green success border, a tinted chip, with no icon, label, or text.
- **Why:** it excludes color-blind and low-vision users, and it disappears entirely in forced-colors mode. A status that depends on seeing hue is not a status (C-4).
- **Fix:** pair every color signal with text, an icon, or a pattern. Error states are text first: "Password must be at least 8 characters", not just a red border.

### Missing UI States

- **Tell:** a data view with no empty, loading, or error state, or states that exist but are invisible: a spinner with no text, an empty screen with no explanation.
- **Why:** R-27 requires the three states; the accessibility angle is that each must be perceivable and informative, not decorative. A loading spinner with no context reads as a frozen page to screen-reader users.
- **Fix:** every data view has all three states (R-27), each announced or visible: an explicit empty message, a loading state with text, and an error state that says what happened and how to proceed.

## Zoom & Mobile Use

The layout mechanics behind mobile (breakpoints, scale, grids, overflow, tap targets) are the concern of `antislop-layoutmobile` (optional upstream skill — not installed in this hub). This section keeps only the mobile details that exclude people: zooming, and the on-screen keyboard.

### Text That Cannot Zoom

- **Tell:** fixed pixel font sizes, or containers with `overflow: hidden` that clip text at 200% zoom.
- **Why:** users must be able to resize text (WCAG 1.4.4). If zooming to 200% clips the content or forces horizontal scroll, the text is not resizable in practice.
- **Fix:** fluid type that reflows with zoom, no clipping containers on text, and verify the layout holds at 200% zoom on a narrow viewport (R-35).

### Mobile Keyboard Covers the Form

- **Tell:** inputs at the bottom of the viewport hidden behind the on-screen keyboard, with no scroll-into-view and no room for the input.
- **Why:** a form the user cannot see or reach is a form they cannot complete. It is a mobile-only exclusion (R-03).
- **Fix:** when an input is focused, it scrolls into view above the keyboard, with enough bottom padding that the focused field is never covered. Test with a real device or an emulated keyboard.

## Interaction Affordances

Enforced by R-39: the small signals that tell a person "this can be used". Keyboard and focus stay with R-32, target size with R-03.

### Clickable Without a Pointer Cursor

- **Tell:** a `<button>`, a `<summary>`, a `<label>` for a checkbox, a custom `[role="button"]`, a clickable card, or a styled `<select>` that keeps the arrow cursor. Common after a CSS reset (Tailwind preflight resets `button` to `cursor: default`).
- **Why:** the cursor is the first affordance a mouse user reads. An arrow over a control says "this is text", so people hesitate or never click. It reads as a template that was styled but never used.
- **Fix:** every enabled interactive element gets `cursor: pointer`, set once in the base layer, not per component; disabled controls get `cursor: not-allowed`. Never put `cursor: pointer` on something that does nothing (R-26). The base-layer selector list is in [references/A11Y-PATTERNS.md](references/A11Y-PATTERNS.md).

### Div or Span Pretending to Be a Control

- **Tell:** `<div onClick>`, `<span onClick>`, or `<a>` without `href` used as a button; `<a href="#" onClick>` used for an action.
- **Why:** it has no role, so a screen reader does not announce it as a control, and it drops out of keyboard use.
- **Fix:** an action is a `<button type="button">`, a navigation is an `<a href>` to a real destination. A custom control that cannot be native gets a `role`, its state attributes (`aria-pressed`, `aria-expanded`), and full keyboard support (R-32).

### Icon-Only Control With No Name

- **Tell:** a close, menu, search, or social button that contains only an SVG or icon font, with no text, `aria-label`, or visually hidden label.
- **Why:** a screen reader announces "button" and nothing else. Voice-control users cannot say its name.
- **Fix:** give it an accessible name (`aria-label="Close dialog"` or a `.sr-only` span) that matches the visible word, and mark the icon `aria-hidden="true"`.

### ARIA Over Native Semantics

- **Tell:** `role="button"` on a real `<button>`, `aria-label` that does not contain the visible text, `aria-hidden="true"` on something focusable, or a role that contradicts the element (`role="menu"` on a plain link list).
- **Why:** ARIA changes only the accessibility tree, never behavior: it adds no keyboard handling, no focus, no click. Wrong ARIA is worse than no ARIA because it makes the announcement disagree with the thing people are using (R-39).
- **Fix:** native HTML first, ARIA only as a bridge for what native cannot express (`aria-expanded`, `aria-selected`, live regions). The accessible name must contain the visible label (WCAG 2.5.3 Label in Name). Remove redundant ARIA that duplicates native semantics, and never `aria-hidden` focusable content.

### Target Too Small

- **Tell:** icon buttons, close crosses, and row actions under 24×24 CSS px with no spacing between them; links in dense legal text crowded edge to edge.
- **Why:** WCAG 2.2 added 2.5.8 Target Size (Minimum, AA) because small, close targets exclude people with tremor, low vision, or a fat finger. Touch target size is R-03.
- **Fix:** at least 24×24 CSS px, or a 24px-diameter circle centered on the target that does not overlap another target (the spacing exception). Inline links in a sentence are exempt. 44×44 is the AAA target (2.5.5) and the comfortable default for primary actions.

### No Hover, Active, or Disabled State

- **Tell:** buttons and links that look identical at rest, on hover, while pressed, and when disabled; a disabled button that is only greyed out and still clickable.
- **Why:** state feedback tells people their action registered. Without it a click feels lost and a disabled control looks broken.
- **Fix:** distinct `:hover`, `:active`, and disabled styles, held to the Non-Text Contrast bar above. Prefer the `disabled` attribute; a disabled control that must stay focusable uses `aria-disabled="true"` and blocks the action in code.

### Motion That Ignores the User Setting

- **Tell:** parallax, auto-playing carousels, scroll-jacking, or large entrance animations that still run under `prefers-reduced-motion: reduce`.
- **Why:** motion can trigger nausea and vestibular disorders, and an auto-advancing carousel moves content away from slow readers.
- **Fix:** wrap non-essential motion in `@media (prefers-reduced-motion: no-preference)`, and give anything that moves for more than 5 seconds a visible pause control.

### Form Field Without a Real Label

- **Tell:** a placeholder as the only label, or a label not tied to its input.
- **Why:** the placeholder disappears on typing, and an unlabeled input is announced as "edit text".
- **Fix:** a visible `<label for>` on every field. Error text follows Color-Only Feedback above.

### Missing Page-Level Semantics (whole documents only)

- **Tell:** a page with no `lang` on `<html>`, no `<main>`, headings chosen for size instead of order, or a generic `<title>`.
- **Why:** screen-reader users move by landmarks, headings, and the title; without them the page is one undifferentiated stream, read in the wrong voice.
- **Fix:** applies only when the task produces a whole document, never to a single component: `<html lang>`, one `<main>` with `<header>`/`<nav>`/`<footer>`, one `<h1>` and no skipped levels, and a unique `<title>`. Skip links are under Broken Tab Order (R-32).

## WCAG 2.2 Depth

Read on demand, instead of guessing a success criterion:

- [references/A11Y-PATTERNS.md](references/A11Y-PATTERNS.md): copy-ready markup for the pointer-cursor base layer, focus-visible and reduced-motion baselines, modal dialogs and focus traps, menu buttons, skip links, form labels and error announcement, dragging alternatives, ARIA tabs, and live regions.
- [references/WCAG.md](references/WCAG.md): every WCAG 2.2 success criterion by level plus what changed since 2.1, for checking a conformance claim. A Lighthouse score alone never proves conformance (R-36).

What WCAG 2.2 added at A/AA, and the fix that covers it:

| Criterion | Level | What to do |
|---|---|---|
| 2.4.11 Focus Not Obscured (Minimum) | AA | `scroll-padding-top` for sticky chrome; no focused element fully hidden |
| 2.5.7 Dragging Movements | AA | every drag has a single-pointer or keyboard alternative (↑/↓ buttons, click-to-place) |
| 2.5.8 Target Size (Minimum) | AA | 24×24 CSS px, or 24px spacing between targets; inline links exempt |
| 3.2.6 Consistent Help | A | help/contact/chat in the same relative place on every page |
| 3.3.7 Redundant Entry | A | auto-fill or offer previously entered data in the same flow |
| 3.3.8 Accessible Authentication (Minimum) | AA | no puzzle or memory test for login; allow paste and password managers |

4.1.1 Parsing was removed in 2.2; the other 2.1 criteria still apply. 2.4.12, 2.4.13 and 3.3.9 are the AAA additions.

## Accessibility Audit Workflow

Run automated checks first, then the manual audit automation cannot do, then remediate in order. Automated coverage screens for measurable defects; it never proves WCAG conformance on its own (R-36).

**Automated checks:**

- Run axe-core or pa11y against the rendered page in its real states (default, error, empty, modal open). Pin the exact tool version in the project's lockfile or manifest (for example `@axe-core/cli@<exact-version>` or `pa11y@<exact-version>`); never run an unpinned `@latest` or a floating CDN build, so results are reproducible. axe-core has no CLI of its own: the CLI is a separate package, and in a test suite the runner (Playwright, Cypress) wraps `axe-core` directly.
- Triage by severity before fixing: critical and serious (missing names, labels, contrast) first; moderate (heading order, landmarks) next; minor last. Inspect each violation in the browser before changing code: automated results include false positives, and some are HTML defects rather than WCAG failures now that 4.1.1 is gone.
- Treat every violation as a defect to fix or explicitly waive with a reason; re-run after remediation and require zero new violations. Pair this with the local `contrast-check.py` for any pairing the tool does not reach.

**Manual audit:**

- Keyboard-only: Tab/Shift+Tab through every control in visual order; visible focus at all times, Enter/Space activation, Escape closes dialogs, no keyboard trap outside a controlled dialog, focus never fully behind sticky chrome.
- Screen reader: walk landmarks, headings, link/button names, form labels, and state announcements (NVDA/JAWS on Windows or VoiceOver on macOS) — plus forced-colors mode, where color-only feedback disappears. Record the browser + screen reader pair you used; if you did not test one, report it as not tested, never as verified.
- Visual: reduced motion honored, target sizes measured, text at 200% and page at ~320px width reflowing without clipping or two-dimensional scrolling (WCAG 1.4.4/1.4.10).

**Remediation order:**

1. Fix the root cause first: replace the `<div>` with `<button>`, add the `<label for>`, restore the heading level, give the image its `alt`. Most failures die here.
2. Styling and behavior next: visible focus, contrast, target size, and keyboard support for any custom control.
3. ARIA only as a bridge where native semantics are insufficient (`aria-expanded`, `aria-selected`, live regions); remove redundant ARIA that duplicates native semantics.
4. Re-test each fix: re-run the pinned automated check and repeat the manual pass on the affected state. A fix that was not re-tested is a guess.

**Verification:** re-run the pinned automated check, repeat the keyboard/screen-reader/200%-zoom passes on the fixed states, and confirm the Human Skill Checklist below is all yes before calling the UI done.

## Human Skill Checklist

Run these alongside the core Delivery Gate when the task involves UI. All answers must be **yes**:

- [ ] Is every text and background pairing verified against the contrast checker (formula, table, or script), including text over images and gradients? (R-25)
- [ ] Does every interactive component boundary and status indicator meet 3:1 against its background? (non-text contrast)
- [ ] Is the focus indicator visible, high-contrast, and present on every interactive element in every theme, and never fully obscured by sticky chrome? (R-32, R-34, 2.4.11)
- [ ] Is every interactive element reachable and operable by keyboard, with dialogs closable via Escape, focus returned to the trigger, and no `outline: none` without a replacement? (R-32, R-26)
- [ ] Are the empty, loading, and error states of every data view present and perceivable, not color-only? (R-27, C-4)
- [ ] Can text be resized to 200% without being clipped, and does the mobile keyboard never cover a focused input? (R-35)
- [ ] Does every enabled control show `cursor: pointer`, use a native element, carry an accessible name and a visible label, and respect `prefers-reduced-motion`? (R-39)
- [ ] Is every target at least 24×24 CSS px or spaced 24px apart, and does every drag have a non-drag alternative? (2.5.8, 2.5.7, R-03)
- [ ] Can a user log in without a puzzle or memory test, and is previously entered data not asked twice in one flow? (3.3.8, 3.3.7)
