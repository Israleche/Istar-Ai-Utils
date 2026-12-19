# Accessibility Code Patterns

> Reference for antislop. Adapted from the MIT-licensed web-quality-skills by Addy Osmani (https://github.com/addyosmani/web-quality-skills); see LICENSE-web-quality-skills in the skill folder.

Practical, copy-paste-ready patterns for common accessibility requirements. Each pattern is self-contained and linked from the main [SKILL.md](../SKILL.md). Native HTML comes first in every pattern; ARIA appears only where native semantics cannot express the thing.

---

## Focus-visible baseline

Style keyboard focus, keep mouse clicks quiet, and never remove the indicator without a replacement (R-32):

```css
:focus-visible {
  outline: 2px solid var(--color-focus); /* at least 3:1 against the adjacent colors */
  outline-offset: 2px;
}

/* Only if the outline is genuinely replaced, never as a bare reset. */
.custom-control:focus-visible {
  outline: none;
  box-shadow: 0 0 0 3px var(--color-focus);
}
```

The outline must survive every theme and forced-colors mode. In forced-colors the browser maps `outline` to a system color, so keep the outline rather than a box-shadow that disappears.

## Pointer cursor base layer

Set once, in the base CSS layer, so no component has to remember it (R-39). A CSS reset such as Tailwind preflight sets `button` to `cursor: default`, so this layer comes after the reset.

```css
a[href], button, summary, select, label[for],
label:has(> input[type="checkbox"], > input[type="radio"]),
[role="button"], [role="link"], [role="tab"], [role="menuitem"], [role="option"], [role="switch"],
input[type="checkbox"], input[type="radio"], input[type="file"],
input[type="submit"], input[type="button"], input[type="reset"], input[type="range"], input[type="color"] {
  cursor: pointer;
}
:disabled, [aria-disabled="true"] { cursor: not-allowed; }
```

Text inputs keep `cursor: text`, and drag handles use `grab` / `grabbing`. An implicit label that wraps a checkbox or radio is included, since clicking it toggles the control.

## Dialog (modal)

The native element already does the hard parts: focus trap, Escape, inert background, focus return. Prefer it.

```html
<dialog id="settings" aria-labelledby="settings-title">
  <h2 id="settings-title">Settings</h2>
  <form method="dialog">
    <label for="name">Display name</label>
    <input id="name" name="name" autocomplete="name">
    <button value="cancel">Cancel</button>
    <button>Save</button>
  </form>
</dialog>
```

```javascript
const dialog = document.getElementById('settings');
dialog.showModal();          // modal: background inert, Escape works, focus enters
dialog.addEventListener('close', () => {
  // returnValue is "cancel", "save", or "" when Escape closed it
});
```

Use `showModal()`, never `show()` or `display: block`, or the background stays interactive. `method="dialog"` closes the form without JavaScript. Focus returns to the trigger automatically; if you render the dialog dynamically, return focus yourself.

## Modal focus trap (hand-built)

Only when `<dialog>` is not an option. Trap Tab/Shift+Tab inside, close on Escape, and restore focus to the trigger on release.

```javascript
function trapFocus(modal, { onClose, initialFocus } = {}) {
  const selector = [
    'a[href]', 'button:not([disabled])', 'input:not([disabled]):not([type="hidden"])',
    'select:not([disabled])', 'textarea:not([disabled])', '[tabindex]:not([tabindex="-1"])',
  ].join(',');

  const focusables = () =>
    [...modal.querySelectorAll(selector)].filter(
      (el) => el.getClientRects().length > 0 && !el.closest('[hidden], [inert], [aria-hidden="true"]')
    );

  const previous = document.activeElement;

  function onKeydown(e) {
    if (e.key === 'Escape') { e.preventDefault(); onClose(); return; }
    if (e.key !== 'Tab') return;
    const items = focusables();
    if (items.length === 0) { e.preventDefault(); return; }
    const first = items[0];
    const last = items[items.length - 1];
    const active = document.activeElement;
    if (e.shiftKey && (active === first || !modal.contains(active))) {
      e.preventDefault(); last.focus();
    } else if (!e.shiftKey && (active === last || !modal.contains(active))) {
      e.preventDefault(); first.focus();
    }
  }

  modal.addEventListener('keydown', onKeydown);
  (initialFocus ?? focusables()[0] ?? modal).focus();

  return function release() {
    modal.removeEventListener('keydown', onKeydown);
    if (previous instanceof HTMLElement) previous.focus();
  };
}
```

```javascript
const release = trapFocus(dialog, { onClose: () => dialog.close() });
dialog.addEventListener('close', release, { once: true });
```

The `aria-modal="true"` attribute is honest only when the background really is inert for every user: application code blocks interaction and styling obscures it. Otherwise use a non-modal dialog or mark the outside content `inert`.

---

## Skip link

Allows keyboard users to bypass repetitive navigation and jump straight to main content.

```html
<body>
  <a href="#main-content" class="skip-link">Skip to main content</a>
  <header><!-- navigation --></header>
  <main id="main-content" tabindex="-1">
    <!-- main content -->
  </main>
</body>
```

```css
.skip-link {
  position: absolute;
  top: -40px;
  left: 0;
  background: #000;
  color: #fff;
  padding: 8px 16px;
  z-index: 100;
}

.skip-link:focus {
  top: 0;
}
```

`tabindex="-1"` on `<main>` is there only so the skip target can receive programmatic focus; it does not add the element to the tab order. Keep the link first in the DOM and visible on focus.

---

## Menu button (disclosure)

For navigation or a list of actions. `role="menu"` is for application command menus only; a plain list of links is better as a disclosure without it.

```html
<button id="menu-button" aria-expanded="false" aria-controls="menu-list">
  Actions
</button>
<ul id="menu-list" role="menu" aria-labelledby="menu-button" hidden>
  <li role="none"><a role="menuitem" href="/save">Save</a></li>
  <li role="none"><a role="menuitem" href="/export">Export</a></li>
</ul>
```

```javascript
const button = document.getElementById('menu-button');
const menu = document.getElementById('menu-list');
const items = () => [...menu.querySelectorAll('[role="menuitem"]')];
const open = (focusFirst) => {
  menu.hidden = false;
  button.setAttribute('aria-expanded', 'true');
  if (focusFirst) items()[0]?.focus();
};
const close = (returnFocus = true) => {
  menu.hidden = true;
  button.setAttribute('aria-expanded', 'false');
  if (returnFocus) button.focus();
};

button.addEventListener('click', () => (menu.hidden ? open(false) : close(false)));
button.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowDown' || e.key === 'Enter' || e.key === ' ') {
    e.preventDefault(); open(true);
  }
});
menu.addEventListener('keydown', (e) => {
  const list = items();
  const index = list.indexOf(document.activeElement);
  if (e.key === 'ArrowDown') { e.preventDefault(); list[(index + 1) % list.length]?.focus(); }
  if (e.key === 'ArrowUp') { e.preventDefault(); list[(index - 1 + list.length) % list.length]?.focus(); }
  if (e.key === 'Home') { e.preventDefault(); list[0]?.focus(); }
  if (e.key === 'End') { e.preventDefault(); list[list.length - 1]?.focus(); }
  if (e.key === 'Escape') { e.preventDefault(); close(); }
  if (e.key === 'Tab') close(false); // Tab leaves the menu, so let it move on
});
```

---

## Error handling

Announce errors to screen readers and focus the first invalid field on submit. One announcer only: the summary is the live region, and each field error is read through `aria-describedby` when the field is focused.

```html
<form novalidate>
  <div id="error-summary" tabindex="-1" role="alert" hidden></div>
  <div class="field">
    <label for="email">Email</label>
    <input type="email" id="email"
           aria-invalid="true"
           aria-describedby="email-error">
    <p id="email-error" class="error">
      Please enter a valid email address (e.g., name@example.com)
    </p>
  </div>
</form>
```

```javascript
const form = document.querySelector('form');
const summary = document.getElementById('error-summary');

form.addEventListener('submit', (e) => {
  const invalid = [...form.querySelectorAll('[aria-invalid="true"]')];
  if (invalid.length === 0) return;

  e.preventDefault();
  summary.innerHTML = `${invalid.length} errors found. Please fix them and try again.`;
  summary.hidden = false;
  invalid[0].focus();
});
```

This handler reports what the validation already marked: set `aria-invalid="true"` and the field's error text before submit runs. Do not also put `role="alert"` on the inline error inside an `aria-live` wrapper: that announces twice.

---

## Form labels

Every input needs an associated label, either explicit (`for`/`id`) or implicit (wrapping `<label>`). Pair it with the right `autocomplete` token so 1.3.5 Identify Input Purpose is met and password managers work.

```html
<!-- ❌ No label association -->
<input type="email" placeholder="Email">

<!-- ✅ Explicit label -->
<label for="email">Email address</label>
<input type="email" id="email" name="email"
       autocomplete="email" required>

<!-- ✅ Implicit label -->
<label>
  Email address
  <input type="email" name="email" autocomplete="email" required>
</label>

<!-- ✅ With instructions -->
<label for="password">Password</label>
<input type="password" id="password"
       autocomplete="new-password"
       aria-describedby="password-requirements">
<p id="password-requirements">
  Must be at least 8 characters with one number.
</p>
```

A placeholder is never a label: it disappears on typing and is announced inconsistently.

---

## Dragging movements

Any action triggered by dragging must offer a single-pointer alternative (WCAG 2.5.7).

```html
<!-- ❌ Drag-only reorder -->
<ul class="sortable-list" draggable="true">
  <li>Item 1</li>
  <li>Item 2</li>
</ul>

<!-- ✅ Drag + button alternatives -->
<ul class="sortable-list">
  <li>
    <span>Item 1</span>
    <button aria-label="Move Item 1 up">↑</button>
    <button aria-label="Move Item 1 down">↓</button>
  </li>
  <li>
    <span>Item 2</span>
    <button aria-label="Move Item 2 up">↑</button>
    <button aria-label="Move Item 2 down">↓</button>
  </li>
</ul>
```

Also applies to sliders, map panning, colour pickers, and similar drag-based widgets, always provide an equivalent click/tap or keyboard path.

---

## ARIA tabs

Tabs require `role="tablist"`, `role="tab"`, and `role="tabpanel"` with proper `aria-selected`, `aria-controls`, and keyboard support.

```html
<div role="tablist" aria-label="Product information">
  <button role="tab" id="tab-1" aria-selected="true"
          aria-controls="panel-1">Description</button>
  <button role="tab" id="tab-2" aria-selected="false"
          aria-controls="panel-2" tabindex="-1">Reviews</button>
</div>
<div role="tabpanel" id="panel-1" aria-labelledby="tab-1" tabindex="0">
  <!-- Panel content -->
</div>
<div role="tabpanel" id="panel-2" aria-labelledby="tab-2" hidden>
  <!-- Panel content -->
</div>
```

```javascript
const tablist = document.querySelector('[role="tablist"]');
const tabs = [...tablist.querySelectorAll('[role="tab"]')];
function activate(tab) {
  for (const t of tabs) {
    const selected = t === tab;
    t.setAttribute('aria-selected', String(selected));
    t.tabIndex = selected ? 0 : -1;
    document.getElementById(t.getAttribute('aria-controls')).hidden = !selected;
  }
  tab.focus();
}
tablist.addEventListener('keydown', (e) => {
  const index = tabs.indexOf(document.activeElement);
  if (e.key === 'ArrowRight') { e.preventDefault(); activate(tabs[(index + 1) % tabs.length]); }
  if (e.key === 'ArrowLeft') { e.preventDefault(); activate(tabs[(index - 1 + tabs.length) % tabs.length]); }
  if (e.key === 'Home') { e.preventDefault(); activate(tabs[0]); }
  if (e.key === 'End') { e.preventDefault(); activate(tabs[tabs.length - 1]); }
});
tabs.forEach((tab) => tab.addEventListener('click', () => activate(tab)));
```

Roving tabindex: the active tab is `0`, the rest are `-1`, so Tab enters the tablist once and arrows move within it. The panel gets `tabindex="0"` only when it contains no focusable content of its own.

---

## Live regions and notifications

Use `aria-live` to announce dynamic content changes to screen readers without moving focus.

```html
<!-- Status updates (polite, waits for pause in speech) -->
<div id="polite-announcer" role="status" aria-live="polite" aria-atomic="true" class="status">
  <!-- Content updates announced to screen readers -->
</div>

<!-- Urgent alerts (assertive, interrupts) -->
<div id="assertive-announcer" role="alert" aria-live="assertive">
  <!-- Interrupts current announcement -->
</div>
```

```javascript
function showNotification(message, type = 'polite') {
  const container = document.getElementById(`${type}-announcer`);
  container.textContent = '';
  requestAnimationFrame(() => {
    container.textContent = message;
  });
}
```

The region must exist in the DOM before you update it; inserting a live region and its text in the same frame often announces nothing. Clear the container before writing so the same message triggers a new announcement. `role="status"` implies polite + atomic, `role="alert"` implies assertive; do not nest one inside the other.

---

## Motion that respects the user

Opt non-essential motion in only when the user has no preference, and keep a reduced fallback that still communicates state:

```css
@media (prefers-reduced-motion: no-preference) {
  .panel { transition: transform 200ms ease, opacity 200ms ease; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
  .panel { transition: opacity 100ms linear; } /* keep the state change, drop the motion */
}
```

The blanket reset is the safety net for third-party CSS; the per-component reduced variant is the better fix. Never leave a spinner or loading state frozen with no change at all: replace motion with a text or opacity change.

## Target size

```css
.icon-button {
  min-width: 24px;
  min-height: 24px;
}
```
24×24 is the AA minimum (2.5.8) with a spacing exception; 44×44 (2.5.5, AAA) is the comfortable touch default. Inline links inside a sentence are exempt.

## Sources

- WAI-ARIA Authoring Practices (dialog, menu button, tabs): https://www.w3.org/WAI/ARIA/apg/patterns/
- MDN `:focus-visible`: https://developer.mozilla.org/en-US/docs/Web/CSS/:focus-visible
- MDN `prefers-reduced-motion`: https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion
- axe-core rules: https://github.com/dequelabs/axe-core
- WebAIM contrast guidance: https://webaim.org/articles/contrast/
