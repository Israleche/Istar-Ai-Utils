# GSAP (gsap.com) — Plataforma de animación profesional

> Registrado: 2026-08-28 · Fuente: gsap.com + npm · **100% gratis desde 3.13** (todos los plugins bonus incluidos, gracias a Webflow)

## Qué es

El estándar de facto de animación JS profesional (usado por ~de la web premiada). Core + plugins modulares. Desde la adquisición por Webflow (2024/2025): licencia estándar gratuita para todo, incluyendo los ex-plugins premium (SplitText, MorphSVG, DrawSVG, ScrollSmoother, ScrambleText...). Versión instalada: **3.15.0**.

## Plugins clave

| Plugin | KB | Qué hace |
|--------|-----|----------|
| Core (gsap) | 73 | Tween/timeline universal: anima cualquier propiedad JS |
| **ScrollTrigger** | 45 | Animaciones ligadas a scroll (scrub, pin, snap, batch reveal) |
| **ScrollSmoother** | 13 | Smooth scroll con parallax nativo GSAP (alternativa a Lenis) |
| **SplitText** | 8 | Split chars/words/lines (rewrite completo en 3.13) |
| ScrambleText | 12 | Efecto scramble/descifrado de texto |
| Draggable + Inertia | ~50 | Drag físico con momentum |
| Flip | 26 | Transiciones de estado/layout fluidas (FLIP technique) |
| MorphSVG / DrawSVG | ~25 | Morphing y dibujo de paths SVG |
| Observer | 10 | Gestión unificada de gestures (scroll/touch/wheel) |

## Instalado en IstarClaw (2026-08-28)

| Artefacto | Ubicación |
|-----------|-----------|
| npm `gsap@3.15.0` | `package.json` raíz (incluye todos los plugins en dist/) |
| Standalone: `gsap.min.js` + `gsap-ScrollTrigger.min.js` + `gsap-SplitText.min.js` | `portal/demos/` |
| Demo verificada | `portal/demos/gsap-demo.html` — SplitText + ScrollTrigger scrub, Playwright OK |

## Patrones

```js
// ESM
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
gsap.registerPlugin(ScrollTrigger);

// UMD standalone (patrón demo)
gsap.registerPlugin(ScrollTrigger, SplitText);

// Reveal on scroll (el patrón más usado)
gsap.from(".card", {
  y: 40, opacity: 0, stagger: 0.1,
  scrollTrigger: { trigger: ".grid", start: "top 80%" },
});

// Scrub (ligado a la posición del scroll)
gsap.to(".hero", { scale: 0.8, scrollTrigger: { trigger: ".hero", scrub: 0.5 } });
```

## Elección de stack de animación Istar (regla completa)

| Necesidad | Usar |
|-----------|------|
| UI con lógica de estados diseñada por diseñador | **Rive** |
| Scroll suave de página | **Lenis** (o ScrollSmoother si todo lo demás es GSAP) |
| Animación programática ligera modular | **Anime.js** |
| Scroll storytelling complejo, pinning, SplitText, Flip, SVG morphing | **GSAP** — el más potente y completo |

**Lenis + ScrollTrigger**: integración canónica de la industria (scrollerProxy) — ver `docs/herramientas/casos-reales.md` (caso pellmell.fr: 76x gsap + 36x lenis en un solo bundle).

## Aplicación en Istar

Portal istarcloud.uk y dashboards: reveals on scroll con stagger, pinning de secciones, SplitText para titulares, Flip para transiciones de listas/filtros. En proyectos React usar hook oficial `useGSAP` (`@gsap/react`).

## Notas

- Licencia estándar gratuita (Webflow); registro solo para assets/foros.
- CDN oficial: `https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js`.
- `gsap.matchMedia()` para animaciones responsive (equivalente a createScope de anime.js).
