---
name: animejs-integration
description: 'Integrate Anime.js v4 JavaScript animations into Istar sites and dashboards. Use for micro-interactions, complex timelines, on-scroll reveals, count-ups, text scramble/split, SVG morphing or motion paths on the web, or when choosing an animation engine (Rive vs Anime.js vs CSS). Covers ESM/UMD setup, onScroll with Lenis and the reference demo.'
metadata:
  opencode/autoinvoke: false
---

# Anime.js v4 Integration

Motor de animación JS modular ya integrado en IstarClaw. Doc completa: `docs/herramientas/animejs.md`.

## Setup

```js
// ESM (con bundler)
import { animate, createTimeline, stagger } from 'animejs';

// Standalone UMD sin bundler — copiar portal/demos/anime.min.js (global anime)
const { animate, createTimeline, onScroll, stagger } = anime;
```

⚠️ API v4: `animate(targets, params)` — NO usar sintaxis v3 `anime({...})`.

## Recursos existentes (no re-instalar)

- npm `animejs@4.5.0` en package.json raíz IstarClaw
- UMD standalone: `portal/demos/anime.min.js`
- Demo verificada: `portal/demos/animejs-demo.html` (timeline+stagger + onScroll)

## Módulos por necesidad

| Necesidad | Import |
|-----------|--------|
| Tween básico / count-up | `animate` |
| Secuencia con offsets | `createTimeline` + `stagger` |
| Animar según scroll | `onScroll().link(anim)` |
| Drag físico | `createDraggable` + `createSpring` |
| SVG path/morph/draw | `motionPath`, `morphTo`, `createDrawable` |
| Split text / scramble | `text.split`, `text.scramble` |

## Decisión de stack (regla del repo)

1. Estados dibujados por diseñador → **Rive** (`skill: rive-integration`)
2. Scroll suave → **Lenis** (`skill: lenis-smooth-scroll`) — compone perfecto: Lenis interpola el scroll, `onScroll({sync})` liga la animación
3. Elementos DOM/SVG/timelines/count-ups → **Anime.js**
4. Hover/toggle simple → CSS

## Verificación

Como toda UI: Playwright snapshot + comprobar transforms computados no estáticos + consola sin errores (patrón demo).
