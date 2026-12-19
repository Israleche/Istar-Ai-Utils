---
name: frontend-design
description: "Design or review a frontend interface end to end: design direction, visual hierarchy, typography, spacing, color, states, motion, accessibility, responsive behavior, and UX copy. Use when building a new UI, redesigning or critiquing an existing one, or when a design feels bland, overloaded, or generic. Not when a motion engine is the deliverable (→web-motion), a ready-made component library (→ui-components), a token or brand system (→design-system), a 1:1 visual reference reproduction (→antislop-pixel), or Istar house-format surfaces (→istarformat)."
---

# Frontend design

Design decisions first, pixels second. A page is a hierarchy of attention, not a pile of components.

Work in two passes: **decide** the design, **build** it, then **verify** it against the brief. Do not start writing code before the design plan survives its own review.

## Route by need

| Need | Read |
|---|---|
| New surface, redesign, or a full visual direction | This workflow, then `references/ui-ux-data/SKILL.md` for `--design-system` generation |
| Audit, critique, polish, harden, or clarify an existing interface | `references/impeccable/SKILL.md` (in-hub summary/router; the playbooks and scripts live in the globally installed impeccable skill) |
| Gesture-driven UI, springs, momentum, materials, optical type, Apple feel | `references/apple-design/SKILL.md` |
| Style, palette, font pairing, UX rules, chart, icon, or stack lookup | `references/ui-ux-data/SKILL.md`; search with `python references/ui-ux-data/scripts/search.py "<intent>" --domain <domain>` (use `python`, not `python3`, on Windows) |
| UX copy for one screen | `references/impeccable/SKILL.md` (`clarify`) plus the Copy rules below |

## Workflow

### Plan (before code)

1. Write the brief in one sentence: who uses it, what they must do, what must be true after.
2. Ground it in the subject. If the brief does not say what the product is, name one concrete subject, its audience and its primary job, and confirm. Industry, materials and vernacular are where distinctive choices come from; a toy for 8-year-olds and a trading dashboard must not share a look.
3. List constraints: stack, brand, real content, performance, accessibility, breakpoints, platform conventions.
4. Draft a compact design plan:
   - **Color:** 4-6 named hex values for the core palette.
   - **Type:** families and their roles (display, body, data).
   - **Layout:** one-sentence concept plus a small ASCII wireframe; alignment decided (left, center, justified).
   - **Principles:** 3 rules for what makes this page specific to this brief.
5. Review the plan against the brief: would the same plan come out of any similar prompt? If yes, revise that part, say what changed and why. Only then write code.

### Build

6. Establish hierarchy before styling: one primary action and one focal point per view. Design in grayscale first; add color last.
7. Set the spacing and type scales and use them everywhere. Spacing between groups must exceed spacing within groups; ambiguous spacing is a bug.
8. Choose one accent and a neutral ramp (tinted, not pure gray). Verify contrast before decorating.
9. Design every state in the checklist below, not just the happy path.
10. Add motion only where it explains a change (see Motion).
11. Write the copy as design content (see Copy).

### Verify (after build)

12. Responsive: review at 320, 768, 1280 and 1440 px, plus the behavior *between* breakpoints. Test content extremes (empty, one item, many, long text) and decide overflow per element: truncate, wrap, or scroll.
13. Keyboard-only pass: tab through the whole view; focus order, visibility, and operability.
14. Accessibility sweep: contrast in both themes, reduced motion, 200% text size, 400% zoom reflow, labels and error announcements.
15. Screenshot self-critique when the environment supports it: inspect the rendered result, fix everything one batched round shows, confirm with at most one more round, then stop polishing. Remove one accessory before shipping.

## States checklist

- default, hover, focus-visible, active/pressed, disabled
- loading: skeleton or progress that keeps layout stable; a lone spinner is not enough for slow work
- empty: invites the next action, never a shrug
- error: what happened and how to fix it; inline field errors, plus a linked error summary after submit for multi-error forms
- success / confirmation
- partial: offline, permission denied, stale or unknown data
- content extremes: none, one, many, long text, overflow

## Accessibility floor

- WCAG AA contrast: 4.5:1 for body text, 3:1 for large text and meaningful non-text (icons, control boundaries). Check placeholders, text over images, and each theme independently.
- Every interactive element is keyboard reachable and operable; focus order matches visual order; overlays never obscure focus; no keyboard trap.
- Visible focus ring on everything focusable; never remove it without a replacement.
- Icon-only controls get an accessible name; decorative icons are hidden from the accessibility tree; selected/pressed/expanded states are exposed.
- Color is never the only signal (add icon, shape, or text).
- Target sizes: at least 24x24 CSS px on web (WCAG 2.2), 44 px for primary controls, 44 pt iOS / 48 dp Android.
- Fields have labels, hints and errors tied to them; authentication allows password managers and paste.
- Drag- or swipe-only interactions have a button or keyboard alternative.
- Anything substantial that moves has a reduced-motion alternative; auto-rotating content can pause.
- Text reflows at 400% zoom without horizontal scrolling and resizes without breaking layout.

## Responsive rules

- Choose breakpoints from content, not device names: find where the layout breaks, then break there.
- Mobile first. Test 320, 768, 1280, 1440 px and the states in between.
- Full-height sections use `svh`, not `vh` (mobile toolbars).
- Large elements must shrink faster than small ones across breakpoints; never scale proportionally (a 2.5em headline on 14 px body is 35 px on mobile, not 20-24).
- Constrain measure: 45-75 characters of body text (80 max), forms 300-500 px wide, never edge-to-edge paragraphs on tablets.
- Verify at 200% text size and with one long localized string.

## Anti-generic rules

The current AI-default look; avoid unless the brief explicitly asks for it:

- warm cream background + high-contrast serif display + terracotta accent
- near-black background + one acid-green or vermilion accent
- broadsheet hairline rules, zero radius, dense newspaper columns
- the SaaS-card kit: everything chopped into identical rounded cards, one radius regardless of hierarchy, the same soft shadow, gradient washes as decoration
- template chrome: ALL-CAPS eyebrow above every heading, middle-dot meta strings, `WORD - fragment` labels, monospace micro-labels, `→` appended to every link or button

Also:

- No random gradients, no three equal cards as the default answer, no icon soup, no emoji as structural icons.
- One accent; everything else neutral. Use fewer borders: prefer spacing, background shifts, or a shadow.
- Numbered markers only when the content really is a sequence.
- Structural devices (rules, eyebrows, dividers, numbering) must encode information, not decorate.
- Spend boldness in one place; let one element be memorable and keep the rest quiet.

## Motion

Motion only when it explains a change:

- It answers an action (open, expand, confirm, reorder) or shows causality and continuity; otherwise cut it.
- One orchestrated moment beats scattered effects. Fade-and-slide-up on every section and hover-lift on every card reads as generated.
- Interruptible, never blocks input, and animates from the current on-screen value, not the target.
- Respect `prefers-reduced-motion` with a real alternative, not just a shorter duration.
- For springs, gestures, momentum, and materials, read `references/apple-design/SKILL.md`.

## Typography quick rules

- One family, or two clearly distinct ones. Body at least 16 px; line height about 1.5 for body, tighter for headlines.
- Weight and color carry hierarchy before size.
- Align mixed sizes by baseline; left-align most text, right-align numbers in tables; justify only with hyphenation.
- Tighten tracking on headlines, loosen all-caps.
- Use tabular numbers for changing data.
- At most 2-3 text colors, and every body-size color still needs 4.5:1.

## Copy

Words are design content, not decoration:

- Active voice; a CTA names the outcome ("Save changes", not "Submit").
- One vocabulary through the flow: the button "Publish" produces "Published".
- Errors say what happened and how to fix it, in the interface's voice; never vague, never apologetic.
- Empty states invite the next action.
- Sentence case, plain verbs, no filler; each element does one job.

## References

- `references/impeccable/` - design audit, UX review, anti-patterns, polish (summary; playbooks in the global install).
- `references/apple-design/` - fluid motion, gestures, materials, typography.
- `references/ui-ux-data/` - searchable styles, palettes, fonts, UX guidelines, icons, charts, stacks.
