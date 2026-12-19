---
name: motion-react-animations
description: 'Integrate Motion (formerly Framer Motion) into React projects and Istar dashboards, plus its vanilla JS runtime for static HTML. Use when the project is React (layout animations, AnimatePresence, hover/press/drag gestures, springs) or when natural springs, exit animations, framer motion or motion.dev are requested. Covers setup via motion/react and motion, inView, scroll linking, reduced-motion hooks and the decision table versus GSAP and Anime.js.'
metadata:
  opencode/autoinvoke: false
---

# Motion (ex-Framer Motion)

La referencia en React para animación (layout animations + AnimatePresence + gestos), con runtime vanilla para HTML estático. MIT. Docs: https://motion.dev/docs · React: https://motion.dev/docs/react · JS: https://motion.dev/docs/quick-start · Reduced motion: https://motion.dev/docs/react-accessibility

Versión instalada en IstarClaw y doc completa: ver `$env:ISTARCLAW_DIR\package.json` y `$env:ISTARCLAW_DIR\docs\herramientas\motion.md`. La API actual es la de motion.dev; no fijes versiones de memoria.

## Setup

```js
// React
import { motion, AnimatePresence, MotionConfig, useReducedMotion } from "motion/react";

// Vanilla ESM
import { animate, inView, scroll, stagger } from "motion";

// UMD standalone (sin bundler): global Motion
const { animate, inView, stagger } = Motion;
```

Variantes mini: `motion/mini` y `motion/react-mini` (~3.2KB la de JS, según docs).

## Recursos existentes (no re-instalar)

- npm `motion` en IstarClaw
- UMD standalone: `$env:ISTARCLAW_DIR\portal\demos\motion.js`
- Demo verificada: `$env:ISTARCLAW_DIR\portal\demos\motion-demo.html`

## Patrones clave (vanilla)

```js
// Spring (la firma de Motion)
animate("#card", { y: [30, 0] }, { type: "spring", stiffness: 120, damping: 14 });

// inView: devuelve stop(); el callback puede devolver cleanup al salir
const stop = inView(".card", (el) => {
  const anim = animate(el, { opacity: [0, 1], y: [20, 0] });
  return () => anim.stop();
}, { amount: 0.5, margin: "0px 0px -10% 0px" });

// Scroll-linked (usa ScrollTimeline cuando el browser lo soporta)
const cancel = scroll(
  animate(".bar", { scaleX: [0, 1] }, { ease: "linear" }),
  { target: ".section", offset: ["start end", "end start"] }
);
```

## React

```jsx
// Layout + exit: AnimatePresence gestiona el unmount
<AnimatePresence>
  {open && <motion.div layout exit={{ opacity: 0, y: 8 }} />}
</AnimatePresence>

// Scroll-triggered con una sola pasada
<motion.section
  initial={{ opacity: 0, y: 24 }}
  whileInView={{ opacity: 1, y: 0 }}
  viewport={{ once: true, amount: 0.4 }}
/>

// Scroll-linked: MotionValue directo al style (sin re-render)
const { scrollYProgress } = useScroll();
<motion.div style={{ scaleX: scrollYProgress }} />
```

## Reduced motion

```jsx
// Global: desactiva transforms y layout, conserva opacity/backgroundColor
<MotionConfig reducedMotion="user">{children}</MotionConfig>

// Puntual
const reduce = useReducedMotion();
<motion.div animate={reduce ? { opacity: 1 } : { opacity: 1, y: 0 }} />
```

En reduced motion: reemplaza transforms por fades, y desactiva parallax y autoplay de video. En vanilla consulta `matchMedia("(prefers-reduced-motion: reduce)")`.

## Cleanup

| API | Cleanup |
|---|---|
| `inView(...)` | llama la función devuelta (`stop()`) |
| `scroll(...)` | llama la función devuelta (`cancel()`) |
| `animate(...)` | `anim.stop()` |
| Componentes React | `AnimatePresence` gestiona el exit; no hace falta cleanup manual |

## Performance

- `x`, `y`, `scale`, `rotate`, `opacity` se aceleran por hardware; `width`, `height`, `top`, `left` no.
- Prefiere `layout` (FLIP con transforms) a animar `width/height`.
- No apiles engines: Motion para UI state y GSAP para una timeline global solo si son elementos distintos.

## Decisión de stack (regla del repo)

1. Estados diseñados → **Rive** (`references/rive/SKILL.md`)
2. Scroll suave → **Lenis** (`references/lenis/SKILL.md`)
3. Timeline/scroll storytelling → **GSAP** (`references/gsap/SKILL.md`)
4. Ligera modular vanilla → **Anime.js** (`references/animejs/SKILL.md`)
5. **Proyecto React (gestos, layout, springs, exit) → Motion** — default en React

Notas: peer deps React 18/19. En un mismo componente no mezcles Motion y GSAP para la misma propiedad.

Reglas compartidas (reduced motion, performance, testing): ver `SKILL.md` del skill.
