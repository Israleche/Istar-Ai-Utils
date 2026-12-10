---
name: lenis-smooth-scroll
description: 'Integrate Lenis smooth scroll into Istar websites and dashboards. Use for smooth scrolling, polished landing pages, anchor scrolling, horizontal/infinite/snap scroll, or syncing scroll with WebGL/Rive; also when choosing a scroll library for a new web project. Covers vanilla and React setup, the required CSS and the reference demo.'
metadata:
  opencode/autoinvoke: false
---

# Lenis Smooth Scroll

Librería de scroll suave (<5kb) ya integrada en IstarClaw. Doc completa: `docs/herramientas/lenis.md`.

## Setup rápido

```js
// Vanilla — incluye raf automático y anchors interpolados
const lenis = new Lenis({ autoRaf: true, anchors: true });
```

```jsx
// React
import { ReactLenis } from 'lenis/react';
<ReactLenis root />
```

CSS obligatorio (sin esto se rompe el comportamiento):
```css
html.lenis, html.lenis body { height: auto; }
.lenis.lenis-smooth { scroll-behavior: auto !important; }
.lenis.lenis-stopped { overflow: hidden; }
```

## Recursos existentes (no re-instalar)

- npm `lenis` en package.json raíz de IstarClaw
- Standalone sin bundler: copiar `portal/demos/lenis.min.js`
- Demo de referencia (Lenis + Rive juntos): `portal/demos/lenis-rive-demo.html` — verificada con Playwright

## Opciones clave

| Opción | Uso |
|--------|-----|
| `autoRaf` | true = maneja su propio requestAnimationFrame |
| `anchors` | true u objeto `{offset, onComplete}` para links #hash |
| `wrapper` / `content` | scrollear un contenedor específico, no window |
| `allowNestedScroll` | no romper modales/tablas con scroll interno |
| `duration` + `easing` | afinar la curva del scroll |

## Decisiones por defecto en proyectos Istar

1. Landing pages y dashboards web: activar por defecto (barato, 18KB standalone).
2. Apps internas con grids/modales: añadir `allowNestedScroll: true`.
3. Combinar con Rive (`skill: rive-integration`) para heros animados; sincronizar via scroll callback si la animación reacciona al scroll.
4. Nunca combinar con CSS `scroll-behavior: smooth`.
