---
name: motion-react-animations
description: 'Integrate Motion (formerly Framer Motion, v13) into React projects and Istar dashboards, plus its vanilla JS runtime for static HTML. Use when the project is React (layout animations, AnimatePresence, hover/press/drag gestures, springs) or when natural springs, exit animations, framer motion or motion.dev are requested. Covers ESM/UMD setup, inView, scroll linking and the decision table versus GSAP and Anime.js.'
metadata:
  opencode/autoinvoke: false
---

# Motion (ex-Framer Motion)

La referencia en React para animación (layout animations + AnimatePresence + gestos). v13.1.1 instalada en IstarClaw, MIT. Doc: `docs/herramientas/motion.md`.

## Setup

```js
// React
import { motion, AnimatePresence } from "motion/react";

// Vanilla ESM
import { animate, inView, scroll, stagger } from "motion";

// UMD standalone (sin bundler): copiar portal/demos/motion.js (global Motion)
const { animate, inView, stagger } = Motion;
```

## Recursos existentes (no re-instalar)

- npm `motion@13.1.1` en package.json raíz IstarClaw
- UMD standalone: `portal/demos/motion.js`
- Demo verificada: `portal/demos/motion-demo.html`

## Patrones clave

```js
// Spring (la firma de Motion)
animate("#card", { y: [30, 0] }, { type: "spring", stiffness: 120, damping: 14 });

// inView reveal
inView(".card", (info) => animate(info.target, { opacity: [0, 1] }));

// Scroll-linked nativo (ScrollTimeline hardware-accelerated)
scroll(animate(".bar", { scaleX: [0, 1] }), { target: document.body });
```

```jsx
// React: layout animation + exit
<AnimatePresence>{open && <motion.div layout exit={{ opacity: 0 }} />}</AnimatePresence>
```

## Decisión de stack (regla del repo, actualizada)

1. Estados diseñados → **Rive** (`skill: rive-integration`)
2. Scroll suave → **Lenis** (`skill: lenis-smooth-scroll`)
3. Timeline/scroll storytelling → **GSAP** (`skill: gsap-integration`)
4. Ligera modular vanilla → **Anime.js** (`skill: animejs-integration`)
5. **Proyecto React (gestos, layout, springs, exit) → Motion** — default en React

## Notas

- Mini build `motion/mini` (~5KB) para necesidades simples.
- React 19 OK. Hardware-accelerated SVG desde jul-2026.
- En componentes React NO mezclar con GSAP para lo mismo; Motion para UI state, GSAP para timeline global si el proyecto lo exige.
