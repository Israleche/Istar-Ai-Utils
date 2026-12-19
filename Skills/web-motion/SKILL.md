---
name: web-motion
description: "Choose and implement web motion: GSAP, Motion/Framer, Anime.js v4, Lenis, Rive and Spline for scroll effects, micro-interactions, transitions and 3D, plus reduced-motion and accessibility. Use when adding or reviewing motion in a web project, picking an animation engine, or syncing scroll with WebGL/Rive. Not for designing the interface itself (→frontend-design), for naming an effect without building it (→references/vocabulary/SKILL.md), or for motion tokens inside a design system (→design-system)."
---

# Web motion

Pick the smallest engine that expresses the interaction, then make it accessible, interruptible and cheap.

## Route by need

| Need | Read |
|---|---|
| Name an effect or find the right term | `references/vocabulary/SKILL.md` |
| Timelines, scroll storytelling, pinning, SplitText, SVG | `references/gsap/SKILL.md` |
| React layout, gestures, springs, `inView`, exit animations | `references/motion/SKILL.md` |
| Lightweight vanilla timelines and micro-interactions | `references/animejs/SKILL.md` |
| Smooth scrolling, anchor scrolling, nested scroll | `references/lenis/SKILL.md` |
| Interactive state-machine animation with `.riv` | `references/rive/SKILL.md` |
| Interactive 3D scene | `references/spline/SKILL.md` |

## Selection rules (smallest first)

1. CSS transitions/keyframes for hover, focus, color and simple open/close states.
2. Native CSS scroll-driven animations (`animation-timeline: scroll() | view()`) for simple reveals and parallax that can degrade to a static layout.
3. View Transitions (`document.startViewTransition`, `@view-transition`) for page/route morphs, with a plain fallback state.
4. WAAPI (`element.animate()`) for one-shot JS-triggered animations without a library.
5. Motion for React lifecycle, gestures, layout, springs and exit animations.
6. GSAP for complex timelines, scroll-linked sequences, pinning and SVG.
7. Anime.js for small vanilla pages without a framework.
8. Lenis only when native scroll is not enough; it wraps native scroll, never hijack input by default.
9. Rive for stateful interactive characters or icons.
10. Spline for 3D scenes; budget the payload before choosing it.

One engine per concern: never animate the same property with two engines on the same element.

## Shared rules

- Respect `prefers-reduced-motion`: provide a reduced or instant variant (baseline below).
- Animate `transform` and `opacity`; avoid layout-affecting properties (`width`, `height`, `top`, `left`).
- `will-change` only right before an animation and removed after; never a blanket rule.
- Clean up every timeline, observer, ticker and listener on unmount.
- Keep motion interruptible; never queue input behind an animation.
- Set a bundle budget; lazy-load heavy engines and 3D scenes.
- Test on a low-end device and with keyboard-only navigation.

## Reduced motion

CSS baseline for pages that do not handle it per component:

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

Prefer targeted variants: keep functional feedback (progress, loading) and crossfades; drop movement, parallax, autoplay and large scale/pan effects. Per-engine hooks:

| Engine | Hook |
|---|---|
| CSS | `@media (prefers-reduced-motion: reduce)` |
| GSAP | `gsap.matchMedia()` with a `(prefers-reduced-motion: reduce)` condition |
| Motion (React) | `<MotionConfig reducedMotion="user">` + `useReducedMotion()` |
| Motion (JS) | `matchMedia` in your code |
| Anime.js | `matchMedia` in your code; `createScope({ mediaQueries })` |
| Lenis | honored by default (`respectReducedMotion: true`) |
| Rive | `matchMedia` → no autoplay, show the idle frame |
| Spline | `matchMedia` → no autoplay, `stop()` |

Reference: https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion

## Performance

- `transform`/`opacity` go to the compositor; `filter`, `box-shadow` and layout properties are expensive.
- Batch reads and writes; avoid layout thrashing between frames.
- Pause offscreen work (IntersectionObserver) and loops when `document.hidden`.
- Refresh scroll measurements after fonts/images load (ScrollTrigger, `onScroll`, `scroll()`).
- One rAF owner per page: GSAP ticker or Lenis `autoRaf`, never both.

## Testing

- Playwright: computed transforms are non-static, console clean, `.riv`/`.splinecode` network entries OK.
- Toggle reduced motion and repeat: no movement, final state visible.
- Keyboard-only pass: focus visible, no input trapped behind an animation.

## References

- `references/vocabulary/` — reverse-lookup glossary of motion terms.
- `references/gsap/` — GSAP core and plugins.
- `references/motion/` — Motion/Framer for React and vanilla.
- `references/animejs/` — Anime.js v4.
- `references/lenis/` — smooth scroll integration.
- `references/rive/` — Rive runtime and state machines.
- `references/spline/` — Spline 3D integration.
