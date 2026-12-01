---
name: spline-integration
description: 'Integrate Spline (spline.design) production-ready interactive 3D scenes into Istar websites, React/Next apps and dashboards. Use for 3D, interactive scenes, 3D heroes, 3D products or mockups, or when deciding on a visual engine (Spline vs Rive vs plain Three.js). Covers spline-viewer (native HTML, no build), @splinetool/runtime (full API: objects, events, variables, transitions, materials, WebGPU TSL), react-spline with Next SSR, and the decision table versus Rive.'
metadata:
  opencode/autoinvoke: false
---

# Spline Integration — Istar Ecosystem

Spline = diseño 3D colaborativo en browser → export `.splinecode` → runtime JS lo renderiza en canvas (WebGPU con fallback WebGL). 554K descargas/semana (runtime v2.x, muy activo).

## Decisión de motor visual (Istar)

| Necesitas | Usa |
|-----------|-----|
| Escenas 3D completas (productos, heroes, personajes, mockups) | **Spline** |
| Animaciones vectoriales interactivas ligeras, loading states, personajes 2D | **Rive** (skill `rive-integration`) |
| Micro-interacciones 2D, timelines, scroll storytelling | **GSAP/Anime.js/Motion** (skills existentes) |
| 3D con control total de shaders/engine, sin editor visual | Three.js puro (avanzado) |

Regla Istar: portal HTML nativo sin build step → spline-viewer (ver abajo), nunca react-spline.

## Opción 1: HTML nativo (portal IstarClaw — PREFERIDA, sin build)

```html
<!-- Import runtime del viewer -->
<script type="module" src="https://unpkg.com/@splinetool/viewer@1.9.82/build/spline-viewer.js"></script>

<!-- La escena completa en un tag -->
<spline-viewer url="https://prod.spline.design/XXXX/scene.splinecode"></spline-viewer>
```

- Cero JS propio, cero bundler. Ideal para `portal/` (Nginx :6790).
- CORS: si falla, descarga el `.splinecode` (ícono download en el panel de export) y self-hos tealo junto al sitio.
- Preload: `<link rel="preload" href="...scene.splinecode" as="fetch">` antes del viewer.

## Opción 2: Vanilla JS (@splinetool/runtime)

```js
import { Application } from '@splinetool/runtime';
const spline = new Application(document.getElementById('canvas3d'));
await spline.load('https://prod.spline.design/XXXX/scene.splinecode');
```

API esencial (la que usa el agente al codificar):

| Necesidad | API |
|-----------|-----|
| Objeto por nombre/ID | `spline.findObjectByName('Cube')` / `findObjectById(uuid)` |
| Mover/rotar/escalar | `obj.position.x += 10` (Vector3; rotation en three.js Euler **radianes**) |
| Eventos (desde el editor) | `spline.addEventListener('mouseDown', e => e.target.name === 'Cube' && ...)` — tipos: mouseDown/Hover/Up, keyDown/Up, start, scroll, lookAt, follow |
| Disparar animación externa | `spline.emitEvent('mouseHover', 'Cube')` / `emitEventReverse` |
| Variables de escena | `spline.load(url, {myVar: 1})` · `setVariable(s)()` · `getVariable()` |
| Transiciones procedurales | `obj.transition({ to: 'State', duration: 1000, easing: Easing.LINEAR }).transition({to: 'State 2'})` — encadenable; `.play()/.pause()/.seek()` |
| Estados | `obj.state = 'StateName'` (undefined = Base) |
| Crear objetos runtime | `spline.createObject('Sphere', {position:[x,y,z], material:{color:'#f00'}})` — 24 tipos (Cube..Text, CustomMesh hasta 60K vértices, Group, luces); solo viven en la sesión |
| Clonar/eliminar | `spline.cloneObject('Rocket', {position:[...]})` · `spline.removeObject(obj)` |
| Swap geometry lazy | `spline.swapGeometry('Animal', 'url/cat.splinegeometry')` — achica el .splinecode inicial |
| Materiales | `obj.material.layers` — tipos: color, fresnel, gradient, texture (updateTexture), noise, toon, transmission, matcap, displace, outline... `obj.color = '#hex'` shortcut |
| Shader custom (WebGPU) | `spline.createCustomMaterial((three) => { const m = new three.MeshStandardNodeMaterial(); m.colorNode = three.tsl....; return m; })` — TSL only (GLSL ShaderMaterial lanza throw); three bundled 0.185 |
| Control | `setZoom`, `setSize`, `stop`, `play`, `setBackgroundColor` |

Gotchas:
- Solo cargar `.splinecode` (el `.spline` es del editor).
- `rotation` en options de createObject = **grados**; el proxy devuelto = radianes.
- Objetos creados en runtime NO entran a simulaciones de physics ya inicializadas.
- HTML overlay de escena: `htmlContentMode: 'sandbox'` (default, seguro para escenas de terceros) vs `'inline'` (solo si el autor de la página = autor de la escena).

## Opción 3: React/Next

```jsx
import Spline from '@splinetool/react-spline';
<Spline scene="https://prod.spline.design/XXXX/scene.splinecode" onLoad={(app) => { const cube = app.findObjectByName('Cube'); }} />
```

- Next SSR con placeholder blur: `import Spline from '@splinetool/react-spline/next'` (exportar como Next.js desde el editor).
- Lazy: `React.lazy(() => import('@splinetool/react-spline'))` + Suspense.
- Props de eventos: `onSplineMouseDown` etc. Ref = Application completa.

## Performance (reglas Istar)

1. Lazy-load SIEMPRE fuera del above-the-fold crítico; preload link solo para heroes.
2. Escenas pesadas: swapGeometry para lo opcional.
3. `renderOnDemand` (default en react-spline) evita render continuo — no lo apagues salvo física.
4. Mobile: escenas Spline + WebGPU degradan a WebGL — testear en el dispositivo real (V6 smoke con IstarAuto/playwright).

## Workflow con agentes

1. El diseño de la escena se hace en Spline editor (humano o AI agente de Spline) → Export → Code → copiar URL .splinecode.
2. El agente integra con la opción correcta según el proyecto (portal nativo → viewer; React → react-spline).
3. Interacción código↔escena: nombrar objetos/variables en el editor con nombres claros (`Cube`, `mySize`) — el runtime los busca por nombre.
4. Verificación: V6 con playwright — snapshot del canvas, consola sin errores, y event handler responde.
