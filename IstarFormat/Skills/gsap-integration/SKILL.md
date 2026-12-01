---
name: gsap-integration
description: 'Integrate GSAP (core plus every plugin, free since 3.13) into Istar sites and dashboards. Use for scroll storytelling, section pinning, SplitText headlines, Flip layout transitions, SVG morph/draw or scrub animations, and when a project needs the most capable animation library (versus Anime.js for light cases). Covers ESM/UMD setup, ScrollTrigger and the Lenis integration.'
metadata:
  opencode/autoinvoke: false
---

# GSAP Integration

Plataforma de animación profesional — **100% gratis con todos los plugins** (era premium; Webflow la liberó). v3.15.0 instalada en IstarClaw. Doc: `docs/herramientas/gsap.md`.

## Setup

```js
// ESM
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";
gsap.registerPlugin(ScrollTrigger, SplitText);

// UMD standalone (sin bundler): copiar portal/demos/gsap*.min.js
gsap.registerPlugin(ScrollTrigger, SplitText);
```

## Recursos existentes (no re-instalar)

- npm `gsap@3.15.0` en package.json raíz IstarClaw (dist/ con TODOS los plugins)
- Standalone: `portal/demos/gsap.min.js`, `gsap-ScrollTrigger.min.js`, `gsap-SplitText.min.js` (otros plugins en node_modules/gsap/dist/)
- Demo verificada: `portal/demos/gsap-demo.html` (SplitText + ScrollTrigger scrub)

## Patrones clave

```js
// Reveal on scroll
gsap.from(".card", { y: 40, opacity: 0, stagger: 0.1,
  scrollTrigger: { trigger: ".grid", start: "top 80%" } });

// Scrub (progreso ligado al scroll)
gsap.to(".hero", { scale: 0.8, scrollTrigger: { trigger: ".hero", scrub: 0.5 } });

// Pinning
ScrollTrigger.create({ trigger: ".section", start: "top top", end: "+=500", pin: true });

// Responsive
const mm = gsap.matchMedia();
mm.add("(min-width: 768px)", () => { /* anims desktop */ });
```

## Lenis + ScrollTrigger (integración canónica)

Si el proyecto usa Lenis (`skill: lenis-smooth-scroll`) + ScrollTrigger:
```js
lenis.on("scroll", ScrollTrigger.update);
gsap.ticker.add((time) => lenis.raf(time * 1000));
gsap.ticker.lagSmoothing(0);
```
(patrón validado en producción — caso pellmell.fr, ver casos-reales.md)

## Decisión de stack (regla del repo)

1. Estados diseñados → **Rive** (`skill: rive-integration`)
2. Scroll suave → **Lenis** (`skill: lenis-smooth-scroll`)
3. Animación ligera modular → **Anime.js** (`skill: animejs-integration`)
4. **Scroll storytelling, pinning, SplitText, Flip, morphing → GSAP** (el más potente)

## Verificación

Playwright: transforms computados + consola sin errores (patrón demo gsap-demo.html). En React usar `@gsap/react` (hook `useGSAP`).
