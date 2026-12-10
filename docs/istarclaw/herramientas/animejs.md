# Anime.js (animejs.com) — Motor de animación JavaScript

> Registrado: 2026-08-26 · Fuente: animejs.com + context7 (`/websites/animejs`) · v4.5.0 instalada

## Qué es

Motor de animación JS rápido, multipropósito y modular de Julian Garnier. La v4 es module-first: cada feature se importa por separado (tree-shakeable, ~5-20KB según uso). Compite con GSAP; API moderna y peso menor.

## Módulos v4

| Módulo | KB aprox | Qué hace |
|--------|----------|----------|
| `animate` / Timer | ~11 | Animaciones básicas + temporizadores |
| `createTimeline` | +0.6 | Secuencias encadenadas con offsets `<`, `>` |
| `stagger` | +0.5 | Distribución escalonada (array/grid/from-center) |
| `onScroll` (ScrollObserver) | +4.3 | Sincronizar anims a scroll (enter/leave/sync) |
| `createDraggable` | +6.4 | Drag físico con spring release |
| `createSpring` | +0.5 | Easings físicos |
| SVG (`motionPath`, `morphTo`, `drawable`) | ~1-2 | Path follow, morphing, line drawing |
| `text` (split/scramble) | ~33 | Split chars/words, efecto scramble |
| `createScope` | +0.2 | Media queries responsive dentro del JS |
| WAAPI | +3.5 | Backend Web Animations API |

## Instalado en IstarClaw (2026-08-26)

| Artefacto | Ubicación |
|-----------|-----------|
| npm `animejs@4.5.0` | `package.json` raíz |
| Runtime standalone UMD | `portal/demos/anime.min.js` (118KB, global `anime.*`) |
| Demo verificada | `portal/demos/animejs-demo.html` — timeline+stagger y animación sync a scroll, Playwright OK |

## Patrones

```js
// ESM (proyectos con bundler)
import { animate, createTimeline, onScroll, stagger } from 'animejs';

// Standalone UMD (portals/dashboards estáticos — patrón demo)
const { animate, createTimeline, onScroll, stagger } = anime;

animate('.card', { opacity: [0,1], y: [20,0], delay: stagger(80), ease: 'outExpo' });

// Sync a scroll
const tl = createTimeline().add('.hero', {...});
onScroll({ enter: 'bottom top' }).link(tl);
```

## Elección vs otras herramientas del repo

| Necesidad | Usar |
|-----------|------|
| UI con lógica de estados dibujada por diseñadores | **Rive** (.riv + State Machine) |
| Scroll suave de página | **Lenis** (compone bien con Anime.js) |
| Animación programática de elementos DOM/SVG, timelines complejas, scroll-driven | **Anime.js** |
| Toggles/hovers simples | CSS transitions |

## Aplicación en Istar

Portal istarcloud.uk y dashboards del agent: micro-interacciones, count-ups, reveals on-scroll (con Lenis), text scramble para headers. El combo `Lenis + Anime.js onScroll` reemplaza el rol que GSAP+ScrollTrigger tiene en agencias.

## Notas

- MIT. Docs: <https://animejs.com/documentation>
- v4 cambió API respecto a v3 (`anime({})` → `animate(target, {})`); no mezclar ejemplos antiguos.
- **Realidad de producción (2026-08-26, verificado):** muchos sitios siguen con **v3.2.1** (ej. realestateabbey.com — bundle ESM 18KB con `x.version="3.2.1"` analizado). Al copiar código de la web, distinguir v3/v4 antes de asumir.
- Tip tooling: para descargar assets que cuelgan con `Invoke-WebRequest`, usar `curl.exe -L --max-time N`.

## Bundle v3 de referencia

Guardado en `%TEMP%\site-analysis\abbey-animejs.js` (transitorio): ESM minificado 18KB, exporta `x as a` con `stagger`, `timeline`, `path`, `setDashoffset`, springs y easings penner — útil como referencia de tamaño (v3 full ≈ 18KB min vs v4 modular ~11KB para features equivalentes).
