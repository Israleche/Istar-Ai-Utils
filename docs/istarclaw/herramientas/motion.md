# Motion (motion.dev) — ex-Framer Motion, animación híbrida

> Registrado: 2026-08-28 · Fuente: motion.dev · v13.1.1 instalada · MIT, gratis

## Qué es

Sucesor independiente de **Framer Motion** (rebrand 2025). Librería de animación "hybrid engine": JS + APIs nativas del navegador (**WAAPI + ScrollTimeline**) → hasta 120fps GPU-accelerated. Runtime para **React, vanilla JS y Vue**. Usada por Framer y Figma. Footprint menor que GSAP (~17KB core vanilla; APIs hasta 90% más chicas que su equivalente GSAP).

## Fortalezas distintivas

| Feature | Detalle |
|---------|---------|
| Layout animations | Prop `layout` — transiciona entre cualquier layout (lo mejor de su clase) |
| AnimatePresence | Exit animations (React) |
| Gestos nativos | `hover`, `press`, `drag` first-class |
| ScrollTimeline | Scroll-linked hardware-accelerated |
| Motion values | Estado animado reactivo en tiempo real |
| Springs reales | Física de resorte que reacciona a input |
| **Built for AI** | Docs agent-compatible, AI Kit, 430+ ejemplos copy-paste |

## Instalado en IstarClaw (2026-08-28)

| Artefacto | Ubicación |
|-----------|-----------|
| npm `motion@13.1.1` | `package.json` raíz |
| Standalone UMD (`Motion.*` global) | `portal/demos/motion.js` (139KB) |
| Demo verificada | `portal/demos/motion-demo.html` — spring entrance + hover + inView stagger + scroll-linked, Playwright OK |

## Patrones

```js
// ESM
import { animate, inView, scroll, stagger } from "motion";

// UMD standalone
const { animate, inView, scroll, stagger } = Motion;

// Spring entrance
animate("#card", { opacity: [0,1], y: [30,0] }, { type: "spring", stiffness: 120, damping: 14 });

// Reveal on view
inView(".card", (info) => animate(info.target, { opacity: [0,1] }));

// Scroll-linked (ScrollTimeline nativo si existe)
scroll(animate(".bar", { scaleX: [0,1] }), { target: document.body });
```

```jsx
// React
import { motion, AnimatePresence } from "motion/react";
<motion.div layout animate={{ opacity: 1 }} />
```

## Elección de stack de animación Istar (regla actualizada)

| Necesidad | Usar |
|-----------|------|
| UI con estados diseñados por diseñador | **Rive** |
| Scroll suave de página | **Lenis** |
| Timeline/scroll storytelling complejo | **GSAP** |
| Animación ligera modular vanilla | **Anime.js** |
| **Proyecto React** (layout animations, AnimatePresence, gestos, springs) | **Motion** — la referencia en React |
| Dashboards estáticos con springs/inView simples | **Motion vanilla** (UMD 139KB) o Anime.js (más chico) |

## Notas

- Changelog activo (agos-2026: hardware accel SVG/backgroundColor, Reorder multidim, toast stack).
- React 19 compatible (strict mode fixed 18-ago-2026).
- En React usar `motion/react`; mini build `motion/mini` (~5KB) para casos simples.
