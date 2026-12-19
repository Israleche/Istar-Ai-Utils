---
name: animejs-integration
description: 'Integrate Anime.js v4 JavaScript animations into Istar sites and dashboards. Use for micro-interactions, complex timelines, on-scroll reveals, count-ups, text splitting/scramble, SVG morphing or motion paths on the web, or when choosing an animation engine (Rive vs Anime.js vs CSS). Covers ESM/subpath/UMD setup, splitText, onScroll with Lenis, createScope cleanup and the reference demo.'
metadata:
  opencode/autoinvoke: false
---

# Anime.js v4 Integration

Motor de animación JS modular. Docs: https://animejs.com/documentation · Imports: https://animejs.com/documentation/getting-started/module-imports · onScroll: https://animejs.com/documentation/events/onscroll · Scope: https://animejs.com/documentation/scope

Versión instalada en IstarClaw y doc completa: ver `$env:ISTARCLAW_DIR\package.json` y `$env:ISTARCLAW_DIR\docs\herramientas\animejs.md`.

## Setup

```js
// ESM (bundler): todo se puede importar del módulo principal
import { animate, createTimeline, createScope, stagger, onScroll, utils, svg, text } from 'animejs';

// Subpaths (sin bundler o para tree-shaking máximo)
import { animate } from 'animejs/animation';
import { onScroll } from 'animejs/events';
import { spring } from 'animejs/easings/spring';

// UMD standalone (global anime)
const { animate, createTimeline, stagger, onScroll, utils } = anime;
```

⚠️ API v4: `animate(targets, params)` — NO usar la sintaxis v3 `anime({...})`.

## Recursos existentes (no re-instalar)

- npm `animejs` en IstarClaw
- UMD standalone: `$env:ISTARCLAW_DIR\portal\demos\anime.min.js`
- Demo verificada: `$env:ISTARCLAW_DIR\portal\demos\animejs-demo.html` (timeline + stagger + onScroll)

## Módulos por necesidad (v4)

| Necesidad | API |
|-----------|-----|
| Tween básico / count-up | `animate` |
| Secuencia con offsets | `createTimeline` + `stagger` |
| Animar según scroll | `onScroll` (`autoplay: onScroll({...})` o `.link(anim)`) |
| Drag con física | `createDraggable` (`releaseStiffness`, `releaseDamping`) |
| SVG path/morph/draw | `svg.morphTo`, `svg.createDrawable`, `svg.createMotionPath` |
| Split / scramble de texto | `splitText`, `scrambleText` |
| Spring easing | `spring` de `animejs/easings/spring` |

## Patrones clave

```js
// Stagger de entrada
animate('.card', { y: [40, 0], opacity: [0, 1], duration: 600, ease: 'outQuad', delay: stagger(60) });

// Timeline con offsets relativos
const tl = createTimeline({ defaults: { ease: 'outQuad', duration: 500 } });
tl.add('.title', { y: [20, 0], opacity: [0, 1] })
  .add('.sub', { opacity: [0, 1] }, '-=200');

// Scroll: el observer controla el autoplay
const [container] = utils.$('.scroll-container');
const [section] = utils.$('.section');
animate('.bar', {
  scaleX: [0, 1],
  autoplay: onScroll({ container, target: section })
});
```

Con Lenis: Lenis envuelve el scroll nativo, así que `onScroll` sigue viéndolo. Añade Lenis solo si hace falta su suavizado (ver `references/lenis/SKILL.md`).

## Cleanup

```js
const anim = animate('.box', { x: 100 });
anim.revert();            // revierte valores y estilos inline

const scope = createScope({ root: el }).add(() => {
  animate('.item', { y: 0 });
});
scope.revert();           // limpia todo lo creado dentro del scope

const split = splitText('h1');
// ...
split.revert();           // restaura el texto original
utils.cleanInlineStyles();
```

## Reduced motion

```js
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
animate('.hero', reduce
  ? { opacity: [0, 1], duration: 200 }
  : { opacity: [0, 1], y: [40, 0], duration: 800 });
```

`createScope({ mediaQueries })` permite declarar condiciones una vez y consultarlas dentro del scope (ver docs de Scope).

## Pitfalls

- Propiedades CSS: usa nombres de transform cortos (`x`, `y`, `scale`, `rotate`), no `transform: "translate(...)"`.
- Eases v4 son `outQuad`, `inOutCubic`... (sin el prefijo `ease` de v3).
- Los timers de v4 viven en un engine interno: `anim.pause()/play()` en vez de manipular `requestAnimationFrame`.
- `splitText()` envuelve el texto en spans; usa la opción `accessible` y `split.revert()` al desmontar.

## Verificación

Como toda UI: Playwright snapshot + transforms computados no estáticos + consola sin errores (patrón `$env:ISTARCLAW_DIR\portal\demos\animejs-demo.html`).

Reglas compartidas (reduced motion, performance, testing): ver `SKILL.md` del skill.
