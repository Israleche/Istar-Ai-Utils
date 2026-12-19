---
name: web-motion
description: "Choose and implement web motion: GSAP, Motion/Framer, Anime.js, Lenis, Rive, and Spline, plus naming animations and reducing motion. Use for scroll effects, micro-interactions, transitions, 3D, or a motion review. Not for merely naming an effect without building it (→references/vocabulary/SKILL.md)."
---

# Web motion

Pick the smallest engine that expresses the interaction, then make it accessible, interruptible, and cheap.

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

## Selection rules

- CSS transitions first for hover, focus, and simple state changes.
- Motion/Framer for React component lifecycle, gestures, and layout.
- GSAP for complex timelines, scroll-linked sequences, and SVG.
- Anime.js for small vanilla pages without a framework.
- Lenis only when native scroll is not enough; never hijack scroll by default.
- Rive for stateful interactive characters or icons.
- Spline for 3D scenes; budget the payload before choosing it.

## Shared rules

- Respect `prefers-reduced-motion`: provide a reduced or instant variant.
- Animate `transform` and `opacity`; avoid layout-affecting properties.
- Clean up every timeline, observer, and listener on unmount.
- Keep motion interruptible; never queue input behind an animation.
- Set a bundle budget; lazy-load heavy engines and 3D scenes.
- Test on a low-end device and with keyboard-only navigation.

## References

- `references/vocabulary/` — reverse-lookup glossary of motion terms.
- `references/gsap/` — GSAP core and plugins.
- `references/motion/` — Motion/Framer for React and vanilla.
- `references/animejs/` — Anime.js v4.
- `references/lenis/` — smooth scroll integration.
- `references/rive/` — Rive runtime and state machines.
- `references/spline/` — Spline 3D integration.

