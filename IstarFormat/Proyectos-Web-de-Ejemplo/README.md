---
title: Web Project Examples — Index
description: Curated local web examples, isolated references, and provenance notes.
---

# Web Project Examples — Index

Most hand-authored examples are safe to open locally without installation; the
Istar Design Lab is the exception and requires `npm install` plus its local
server (`npm start`). The upstream project snapshots have their own dependencies
and runtime requirements; isolated component references are not standalone
applications. Review their local notes.

| Example | Stack | What it demonstrates | Run |
|---|---|---|---|
| [`Istar-Design-Lab/`](Istar-Design-Lab/README.md) | Native web modules + SVG + WebGL | Shared Istar identity, seven functional surfaces, and three interactive creative directions | `npm install` → `npm start`; `npm run check`; start with the [Agent map](Istar-Design-Lab/README.md#mapa-para-agentes-elegir-superficie-sin-leer-todo-el-c%C3%B3digo) |
| [`Istar-Identity-Draft/`](Istar-Identity-Draft/index.html) | Static HTML + CSS + JS | SVG identity, adaptive glass and motion, local conversation demo, and a sample activity chart | Open `index.html` |
| [`IstarCloud-Design-System/`](IstarCloud-Design-System/README.md) | Static HTML + CSS + JS | Current IstarCloud tokens, semantic status, responsive cards/forms/table, best-effort saved theme preference | Open `index.html` |
| [`HTML-Presentation-Starter/`](HTML-Presentation-Starter/README.md) | Static HTML + CSS + JS | Accessible slide navigation, keyboard controls, reduced motion, live slide announcement | Open `index.html` |
| [`Vite-Vanilla-TypeScript/ISTAR-README.md`](Vite-Vanilla-TypeScript/ISTAR-README.md) | Vite + TypeScript | Minimal typed app baseline without a UI framework | `npm install` → `npm run dev` |
| [`Astro-Blog-Starter/ISTAR-README.md`](Astro-Blog-Starter/ISTAR-README.md) | Astro + Markdown/MDX | Official content-focused blog starter with collections and sample content | `npm install` → `npm run dev` |
| [`Agent-Blog-Generator/ISTAR-README.md`](Agent-Blog-Generator/ISTAR-README.md) | Bun + TypeScript | Static blog generator whose content/core/presentation boundaries are designed for agent edits | Requires Bun 1.x; see local notes |
| [`Motion-Primitives-Animated-Number/ISTAR-README.md`](Motion-Primitives-Animated-Number/ISTAR-README.md) | React + Motion | Isolated Animated Number component from Motion Primitives, MIT, commit `120f64f6ca60348e251f929e9c81f11ccbe45eda`; license and source notes included | Not runnable or tested; React, Motion, and the consuming project's helper are not included |

In the Istar identity draft, **Apariencia** controls theme, motion, background,
and transparency. **Constelación** draws connections across the SVG scene.
IstarClaw returns preset responses in the browser. IstarCloud interpolates the
chart between two sample periods and lets users inspect individual points by
pointer or keyboard. The draft runs offline with inline SVG, CSS gradients and
native web animation. The glass material stays on functional controls.

The same sage palette and line icons span the landing, assistant and control
panel. The [IstarCloud example](IstarCloud-Design-System/index.html) informs
the separation of controls from data surfaces. The native scroll and
reduced-motion behavior also follow the [presentation starter](HTML-Presentation-Starter/index.html).
The [web stack guide](../Stack-Web.md) supports native animation for this
static draft, while [Motion](https://motion.dev/docs/layout-animations) is an
option for shared layouts in React, [GSAP](https://gsap.com/docs/v3/Plugins/ScrollTrigger/)
for complex scroll timelines and [Rive](https://rive.app/) for authored
interactive vector assets. [Linear](https://linear.app/) and [Raycast](https://www.raycast.com/)
inform hierarchy and control feedback. The SVG artwork is original to this draft.

Third-party projects retain their upstream `LICENSE` and README. The local notes
record the pinned source commit, setup, and any reuse caveats. Review bundled
assets and dependencies before publishing derivatives.

Source projects that were inspected but intentionally not copied wholesale,
including IstarClaw, Istar-A2DP, CrossFiles, and the HTML ticket manager, are
listed with reuse boundaries in [`../Web/LOCAL-RESOURCES.md`](../Web/LOCAL-RESOURCES.md).

These examples are references, not a universal product theme. Start from the
target project's product identity and actual stack.
