---
name: lenis-smooth-scroll
description: 'Integrate Lenis smooth scroll into Istar websites and dashboards. Use for smooth scrolling, polished landing pages, anchor scrolling, horizontal/infinite/snap scroll, or syncing scroll with WebGL/Rive; also when choosing a scroll library for a new web project. Covers vanilla and React setup, the required CSS, reduced-motion behavior, nested scroll, cleanup and the reference demo.'
metadata:
  opencode/autoinvoke: false
---

# Lenis Smooth Scroll

Librería de scroll suave (unos pocos KB, cero dependencias) que **envuelve el scroll nativo**: `position: sticky`, anchors y accesibilidad siguen funcionando. Docs: https://github.com/darkroomengineering/lenis · https://lenis.dev

Versión instalada en IstarClaw y doc completa: ver `$env:ISTARCLAW_DIR\package.json` y `$env:ISTARCLAW_DIR\docs\herramientas\lenis.md`.

## Setup rápido

```js
// Vanilla
import Lenis from 'lenis';
const lenis = new Lenis({ autoRaf: true, anchors: true });

// React
import { ReactLenis } from 'lenis/react';
<ReactLenis root options={{ anchors: true }} />
```

`autoRaf` es **false** por defecto: si no lo activas, llama `lenis.raf(time)` en tu loop (o en el ticker de GSAP).

## CSS obligatorio

```js
import 'lenis/dist/lenis.css';
```

O, manual, lo esencial (archivo completo en el repo de Lenis):

```css
html.lenis, html.lenis body { height: auto; }
.lenis:not(.lenis-autoToggle).lenis-stopped { overflow: clip; }
.lenis [data-lenis-prevent] { overscroll-behavior: contain; }
.lenis.lenis-smooth iframe { pointer-events: none; }
.lenis.lenis-autoToggle {
  transition-property: overflow;
  transition-duration: 1ms;
  transition-behavior: allow-discrete;
}
```

`autoToggle` (opcional) necesita la última regla y la clase `.lenis-autoToggle`.

## Recursos existentes (no re-instalar)

- npm `lenis` en IstarClaw
- Standalone sin bundler: `$env:ISTARCLAW_DIR\portal\demos\lenis.min.js`
- Demo de referencia (Lenis + Rive juntos): `$env:ISTARCLAW_DIR\portal\demos\lenis-rive-demo.html` — verificada con Playwright

## Opciones clave

| Opción | Uso |
|--------|-----|
| `autoRaf` | true = maneja su propio requestAnimationFrame |
| `anchors` | true u objeto `{offset, onComplete}` para links #hash |
| `wrapper` / `content` | scrollear un contenedor específico, no window |
| `allowNestedScroll` | `true` (nativo) o `'smooth'` para modales/tablas con scroll interno; con coste de performance |
| `prevent` | callback `(node) => true` para excluir zonas del suavizado |
| `autoToggle` | arranca/para según overflow del wrapper (requiere CSS) |
| `stopInertiaOnNavigate` | corta la inercia al navegar |
| `duration` + `easing`, o `lerp` | afinar la curva (`lerp` gana a duration/easing) |
| `orientation`, `infinite` | horizontal / scroll infinito |
| `smoothWheel`, `syncTouch` | suavizar wheel / touch (`syncTouch` puede ser inestable en iOS<16) |

## Métodos y eventos

```js
lenis.scrollTo('#seccion', { offset: -80, duration: 1.2, onComplete: () => {} });
lenis.stop(); lenis.start();          // pausa/reanuda el scroll
lenis.lock(); lenis.unlock();         // bloquea gestos, scrollTo sigue funcionando
lenis.reset();                       // sincroniza antes de una navegación SPA
lenis.on('scroll', ({ progress, velocity }) => {});
lenis.destroy();                     // cleanup: quita todos los eventos
```

Con `autoResize: false` debes llamar `lenis.resize()` tras cambios de layout.

## Nested scroll

- `data-lenis-prevent` en el contenedor (o `-wheel`, `-touch`, `-keyboard`, `-vertical`, `-horizontal`) para que scrollee nativo.
- `allowNestedScroll: true` detecta contenedores anidados (más cómodo, más caro por frame); `prevent` si eso importa.

## Reduced motion

`respectReducedMotion` es **true** por defecto: con `prefers-reduced-motion: reduce`, Lenis desactiva el suavizado (lerp = 1) y los `scrollTo`/anchors saltan directos, sin recargar. Consulta `lenis.prefersReducedMotion` para adaptar tus propias animaciones. No lo desactives salvo justificación.

## GSAP ScrollTrigger

```js
const lenis = new Lenis(); // sin autoRaf
lenis.on('scroll', ScrollTrigger.update);
const raf = (time) => lenis.raf(time * 1000);
gsap.ticker.add(raf);
gsap.ticker.lagSmoothing(0);
// cleanup: gsap.ticker.remove(raf); lenis.destroy();
```

## Decisiones por defecto en proyectos Istar

1. Landing pages con scroll storytelling: OK; en dashboards añadirlo solo si aporta (respeta reduced motion igualmente).
2. Apps internas con grids/modales: `allowNestedScroll: true` o `data-lenis-prevent`.
3. Combinar con Rive (`references/rive/SKILL.md`) para heros animados; sincronizar via callback `scroll` si la animación reacciona al scroll.
4. Nunca combinar con CSS `scroll-behavior: smooth`.
5. Sin CSS scroll-snap: usar `lenis/snap`. Safari está limitado a 60fps.

Reglas compartidas (reduced motion, performance, testing): ver `SKILL.md` del skill.
