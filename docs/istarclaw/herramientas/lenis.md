# Lenis (lenis.dev) — Smooth scroll para web

> Registrado: 2026-08-26 · Fuente: lenis.dev + context7 (`/darkroomengineering/lenis`) · Verificación web-first

## Qué es

Librería open-source de **smooth scroll** de darkroom.engineering (<5kb). Convierte el scroll nativo en interpolado/suave, manteniendo accesibilidad. Usada por Netflix, Rockstar (GTA VI), Google. Es el motor detrás de Locomotive Scroll.

## Capacidades

| Feature | Detalle |
|---------|---------|
| Setup 1 línea | `new Lenis({ autoRaf: true })` |
| Anchors | `anchors: true` — clicks en `#hash` interpolados |
| Snap | paquete `lenis/snap` (scroll snapping) |
| Horizontal / vertical / infinite | soportado |
| Wrapper arbitrario | scrollear cualquier elemento, no solo window |
| Touch nativo | delega al táctil (no interfiere) |
| Frameworks | JS vanilla · `lenis/react` · Framer plugin |

## Instalado en IstarClaw (2026-08-26)

| Artefacto | Ubicación |
|-----------|-----------|
| npm `lenis` | `package.json` raíz (incluye `lenis/react`) |
| Runtime standalone | `portal/demos/lenis.min.js` (18KB, copiado de node_modules) |
| Demo integrada con Rive | `portal/demos/lenis-rive-demo.html` — anchors + rive canvas, verificada con Playwright |

## Patrones de uso

```js
// Vanilla mínimo
const lenis = new Lenis({ autoRaf: true, anchors: true });

// Custom raf loop (sincronizar con WebGL/three.js)
function raf(time) { lenis.raf(time); requestAnimationFrame(raf); }
requestAnimationFrame(raf);
```

```jsx
// React
import { ReactLenis, useLenis } from 'lenis/react';
<ReactLenis root />
```

## Aplicación en Istar

- **Portal istarcloud.uk** y dashboards: scroll suave + anchors interpolados con 1 script tag.
- **Sinergia con Rive**: animaciones `.riv` reaccionan a scroll via `useLenis`/scroll events → loading states y hero sections premium.
- **Skill opencode**: `rive-integration` cubre Rive; usar este doc como referencia cuando se pidan landing pages o dashboards con scroll pulido.

CSS obligatorio junto a la lib:
```css
html.lenis, html.lenis body { height: auto; }
.lenis.lenis-smooth { scroll-behavior: auto !important; }
.lenis.lenis-stopped { overflow: hidden; }
```

## Notas

- MIT, sin dependencias.
- `allowNestedScroll` evita romper scroll internos (modales, tablas).
- No usar junto a `scroll-behavior: smooth` CSS (la clase `lenis-smooth` ya lo desactiva).
