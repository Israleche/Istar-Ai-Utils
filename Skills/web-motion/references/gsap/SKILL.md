---
name: gsap-integration
description: 'Integrate GSAP 3 (core plus every plugin, free on npm since 3.13) into Istar sites and dashboards. Use for scroll storytelling, section pinning, SplitText headlines, Flip layout transitions, SVG morph/draw or scrub animations, and when a project needs the most capable animation library (versus Anime.js for light cases). Covers ESM/UMD setup, ScrollTrigger, useGSAP cleanup, gsap.matchMedia for reduced motion and the Lenis integration.'
metadata:
  opencode/autoinvoke: false
---

# GSAP Integration

Motor de animación profesional: **todos los plugins son gratis en npm desde 3.13** (GSAP pertenece a Webflow; el repo privado ya no existe). Docs: https://gsap.com/docs/v3/ · React: https://gsap.com/resources/React/ · Accesibilidad: https://gsap.com/resources/a11y/ · ScrollTrigger: https://gsap.com/docs/v3/Plugins/ScrollTrigger/

Versión instalada en IstarClaw y doc completa: ver `$env:ISTARCLAW_DIR\package.json` y `$env:ISTARCLAW_DIR\docs\herramientas\gsap.md`.

## Setup

```js
// ESM
import { gsap } from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import { SplitText } from "gsap/SplitText";
import { useGSAP } from "@gsap/react"; // React
gsap.registerPlugin(ScrollTrigger, SplitText, useGSAP);

// UMD standalone (sin bundler)
gsap.registerPlugin(ScrollTrigger, SplitText);
```

## Recursos existentes (no re-instalar)

- npm `gsap` en IstarClaw (todos los plugins incluidos en el paquete)
- Standalone: `$env:ISTARCLAW_DIR\portal\demos\gsap.min.js`, `$env:ISTARCLAW_DIR\portal\demos\gsap-ScrollTrigger.min.js`, `$env:ISTARCLAW_DIR\portal\demos\gsap-SplitText.min.js` (otros plugins en `node_modules/gsap/dist/`)
- Demo verificada: `$env:ISTARCLAW_DIR\portal\demos\gsap-demo.html` (SplitText + ScrollTrigger scrub)

## Patrones clave

```js
// Reveal on scroll
gsap.from(".card", { y: 40, opacity: 0, stagger: 0.1,
  scrollTrigger: { trigger: ".grid", start: "top 80%", invalidateOnRefresh: true } });

// Scrub (progreso ligado al scroll)
gsap.to(".hero", { scale: 0.8, ease: "none",
  scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: 0.5 } });

// Pinning
ScrollTrigger.create({ trigger: ".section", start: "top top", end: "+=500", pin: true, anticipatePin: 1 });

// Input de alta frecuencia sin jank
const move = gsap.quickTo(".cursor", "x", { duration: 0.2, ease: "power2.out" });
addEventListener("mousemove", (e) => move(e.clientX));
```

## Reduced motion con matchMedia

```js
const mm = gsap.matchMedia();
mm.add("(prefers-reduced-motion: no-preference)", () => {
  gsap.from(".hero", { y: 60, opacity: 0 });
});
mm.add("(prefers-reduced-motion: reduce)", () => {
  gsap.set(".hero", { opacity: 1 }); // estado final, sin movimiento
});
// cleanup: mm.revert()
```

## Cleanup

```js
// Vanilla: contexto revertible (incluye tweens y ScrollTriggers)
const ctx = gsap.context(() => {
  gsap.to(".box", { x: 100 });
  ScrollTrigger.create({ trigger: ".box", start: "top center" });
}, rootElement);
// al desmontar:
ctx.revert();
```

```jsx
// React: useGSAP limpia el contexto solo al desmontar
function Panel({ items }) {
  const scope = useRef(null);
  const { contextSafe } = useGSAP({ scope });

  useGSAP(() => {
    gsap.to(".item", { y: 0, stagger: 0.05 });
  }, { scope, dependencies: [items], revertOnUpdate: true });

  // Animaciones creadas en handlers deben ser context-safe
  const onClick = contextSafe(() => gsap.to(".item", { rotation: 180 }));

  return <div ref={scope}><button onClick={onClick}>toggle</button></div>;
}
```

## Lenis + ScrollTrigger (integración canónica)

```js
const lenis = new Lenis(); // sin autoRaf: el ticker de GSAP manda
lenis.on("scroll", ScrollTrigger.update);
const raf = (time) => lenis.raf(time * 1000);
gsap.ticker.add(raf);
gsap.ticker.lagSmoothing(0);
// cleanup: gsap.ticker.remove(raf); lenis.destroy();
```

Si Lenis usa `autoRaf: true`, NO añadirlo también al ticker (doble rAF). Detalle en `references/lenis/SKILL.md`.

## Decisión de stack (regla del repo)

1. Estados diseñados → **Rive** (`references/rive/SKILL.md`)
2. Scroll suave → **Lenis** (`references/lenis/SKILL.md`)
3. Animación ligera modular → **Anime.js** (`references/animejs/SKILL.md`)
4. **Scroll storytelling, pinning, SplitText, Flip, morphing → GSAP** (el más potente)

## Pitfalls

- `from()` + ScrollTrigger renderiza al instante (`immediateRender`): usa `fromTo()` o `immediateRender: false` si el trigger está fuera de pantalla.
- Anima `x/y/scale/rotation/opacity`; para tamaño usa `scale`, no `width/height`.
- Tras cambios de layout (fuentes, imágenes) llama `ScrollTrigger.refresh()`; `invalidateOnRefresh: true` recalcula valores.
- No añadas `will-change` manual a todo: GSAP ya compone transforms; mide antes de forzar capas.

## Verificación

Playwright: transforms computados + consola sin errores (patrón `$env:ISTARCLAW_DIR\portal\demos\gsap-demo.html`). En React usar `@gsap/react` (hook `useGSAP`).

Reglas compartidas (reduced motion, performance, testing): ver `SKILL.md` del skill.
