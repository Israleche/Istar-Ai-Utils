---
name: motion-react-animations
description: 'Integrate Motion (formerly Framer Motion) in React or vanilla JavaScript. Covers layout, gestures, springs, inView, scroll linking, and reduced-motion support.'
metadata:
  opencode/autoinvoke: false
---

# Motion (ex-Framer Motion)

Animación para React y JavaScript vanilla: layout, presencia, gestos, springs y
scroll. Comprueba las dependencias del proyecto y la [documentación oficial](https://motion.dev/docs)
para las APIs y versiones actuales.

## Setup

```js
// React
import { motion, AnimatePresence } from "motion/react";

// Vanilla ESM
import { animate, inView, scroll, stagger } from "motion";

```

## Recursos y alcance

Las referencias `portal/demos/` pertenecen a IstarClaw, no a este repositorio.
Comprueba su checkout antes de reutilizar archivos o asumir dependencias instaladas.

## Patrones clave

```js
// Spring (la firma de Motion)
animate("#card", { y: [30, 0] }, { type: "spring", stiffness: 120, damping: 14 });

// inView reveal
inView(".card", (element) => { animate(element, { opacity: [0, 1] }); });

// Scroll-linked; aceleración disponible en navegadores y animaciones compatibles
scroll(animate(".bar", { scaleX: [0, 1] }), { target: document.body });
```

```jsx
// React: layout animation + exit
<AnimatePresence>{open && <motion.div layout exit={{ opacity: 0 }} />}</AnimatePresence>
```

## Decisión de stack (regla del repo, actualizada)

1. Estados diseñados → **Rive** (`skill: rive-integration`)
2. Scroll suave → nativo si basta; **Lenis** opcional (`skill: lenis-smooth-scroll`)
3. Timeline/scroll storytelling → **GSAP** (`skill: gsap-integration`)
4. Animación vanilla → **Motion** o **Anime.js** según necesidades y stack
5. **Proyecto React (gestos, layout, springs, exit) → Motion** — default en React

## Notas

- Diseña motion expresivo por defecto y adapta movimiento espacial, parallax y autoplay a `prefers-reduced-motion`; en React usa `useReducedMotion` o `MotionConfig` según el caso. Conserva contenido y estados finales, y prueba ambas preferencias.
- En componentes React NO mezclar con GSAP para lo mismo; Motion para UI state, GSAP para timeline global si el proyecto lo exige.
