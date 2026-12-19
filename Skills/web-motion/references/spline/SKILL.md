---
name: spline-integration
description: 'Integrate Spline (spline.design) production-ready interactive 3D scenes into Istar websites, React/Next apps and dashboards. Use for 3D, interactive scenes, 3D heroes, 3D products or mockups, or when deciding on a visual engine (Spline vs Rive vs plain Three.js). Covers spline-viewer (native HTML, no build), @splinetool/runtime (full API: objects, events, variables, transitions, materials, WebGPU TSL), react-spline with Next SSR, and the decision table versus Rive.'
metadata:
  opencode/autoinvoke: false
---

# Spline Integration — Istar Ecosystem

Spline = diseño 3D colaborativo en browser → export `.splinecode` → runtime JS lo renderiza en canvas (WebGPU con fallback WebGL). Docs: https://docs.spline.design · Runtime: https://www.npmjs.com/package/@splinetool/runtime · React: https://github.com/splinetool/react-spline

Versiones: runtime 2.x y viewer 2.x (hoy viewer 2.0.258) — verificar en npm antes de fijar; en producción fija una versión exacta de CDN.

## Decisión de motor visual (Istar)

| Necesitas | Usa |
|-----------|-----|
| Escenas 3D completas (productos, heroes, personajes, mockups) | **Spline** |
| Animaciones vectoriales interactivas ligeras, loading states, personajes 2D | **Rive** (`references/rive/SKILL.md`) |
| Micro-interacciones 2D, timelines, scroll storytelling | **GSAP/Anime.js/Motion** (referencias del skill) |
| 3D con control total de shaders/engine, sin editor visual | Three.js puro (avanzado) |

Regla Istar: portal HTML nativo sin build step → spline-viewer (abajo), nunca react-spline.

## Opción 1: HTML nativo (portal IstarClaw — PREFERIDA, sin build)

```html
<!-- Preload de la escena (fetch siempre es CORS: crossorigin es obligatorio) -->
<link rel="preload" href="https://prod.spline.design/XXXX/scene.splinecode" as="fetch" crossorigin />

<script type="module" src="https://unpkg.com/@splinetool/viewer@2/build/spline-viewer.js"></script>
<spline-viewer url="https://prod.spline.design/XXXX/scene.splinecode"></spline-viewer>
```

- Cero JS propio, cero bundler. Ideal para `portal/` (Nginx :6790).
- `loading="auto"` (default) ya espera al viewport: no lo cambies a `eager`. Con varias escenas en una página, `unloadable`.
- CORS: si falla, descarga el `.splinecode` (ícono download del panel de export) y self-hostéalo junto al sitio.
- Dale tamaño al custom element (`width/height` o CSS) o colapsa antes de cargar.

## Opción 2: Vanilla JS (@splinetool/runtime)

```js
import { Application } from '@splinetool/runtime'; // named export, no hay default
const app = new Application(document.getElementById('canvas3d'));
await app.load('https://prod.spline.design/XXXX/scene.splinecode');
// ... tocar la escena solo después del await
// cleanup al desmontar: app.dispose();  (libera el contexto WebGL/WebGPU)
```

API esencial (la que usa el agente al codificar):

| Necesidad | API |
|-----------|-----|
| Objeto por nombre/ID | `app.findObjectByName('Cube')` / `findObjectById(uuid)` / `getAllObjects()` |
| Mover/rotar/escalar | `obj.position.x += 10` (Vector3; `rotation` es Euler de three.js en **radianes**) |
| Eventos (desde el editor) | `app.addEventListener('mouseDown', e => e.target.name === 'Cube' && ...)` — nombres: `mouseDown`, `mouseUp`, `mouseHover`, `keyDown`, `keyUp`, `start`, `lookAt`, `follow`, `scroll`, `collision`, `rendered` |
| Disparar animación externa | `app.emitEvent('mouseHover', 'Cube')` / `emitEventReverse` |
| Variables de escena | `app.setVariable(name, value)` · `setVariables({...})` · `getVariable(name)` · `getVariables()` |
| Transiciones procedurales | `obj.transition({ to: 'State', duration: 1000, easing: Easing.LINEAR }).transition({ to: 'State 2' })` — encadenable; `.play()/.pause()/.seek()` |
| Estados | `obj.state = 'StateName'` (undefined = Base) |
| Crear objetos runtime | `app.createObject('Sphere', { position: [x,y,z], material: { color: '#f00' } })` — tipos: Cube..Text, CustomMesh (hasta 60K vértices), Group, luces; solo viven en la sesión |
| Clonar/eliminar | `app.cloneObject('Rocket', { position: [...] })` · `app.removeObject(obj)` |
| Swap geometry lazy | `app.swapGeometry('Animal', 'url/cat.splinegeometry')` — achica el `.splinecode` inicial |
| Materiales | `obj.material.layers` — tipos: color, fresnel, gradient, texture (updateTexture), noise, toon, transmission, matcap, displace, outline... `obj.color = '#hex'` shortcut |
| Shader custom (WebGPU) | `app.createCustomMaterial((three) => { const m = new three.MeshStandardNodeMaterial(); m.colorNode = three.tsl....; return m; })` — TSL only (GLSL ShaderMaterial lanza throw) |
| Control | `setZoom`, `setSize`, `stop`, `play`, `setBackgroundColor` |

Gotchas:
- Solo cargar `.splinecode` (el `.spline` es del editor).
- `rotation` en options de `createObject` = **grados**; el proxy devuelto = radianes.
- Objetos creados en runtime NO entran a simulaciones de physics ya inicializadas.
- Los eventos solo disparan si el humano los creó en el panel Events: `getSplineEvents()` dice qué tiene la escena.
- HTML overlay de escena: `htmlContentMode: 'sandbox'` (default, seguro para escenas de terceros) vs `'inline'` (solo si el autor de la página = autor de la escena).

## Opción 3: React/Next

```jsx
import Spline from '@splinetool/react-spline';
<Spline scene="https://prod.spline.design/XXXX/scene.splinecode"
        onLoad={(app) => { const cube = app.findObjectByName('Cube'); }} />
```

- Next SSR: `import Spline from '@splinetool/react-spline/next'` (placeholder blur; exportar como Next.js desde el editor).
- Lazy: `React.lazy(() => import('@splinetool/react-spline'))` + Suspense.
- Props de eventos: `onSplineMouseDown` etc. (los `onMouseDown` normales son DOM del wrapper). Ref = Application completa.

## Performance (reglas Istar)

1. Lazy-mount SIEMPRE fuera del above-the-fold; preload link solo para heroes.
2. Escenas pesadas: `swapGeometry` para lo opcional.
3. `renderOnDemand` (react-spline) evita render continuo — no lo apagues salvo física.
4. `dispose()` al desmontar en runtime vanilla: cada mount sin dispose filtra un contexto.
5. Un solo backend por página (WebGL o WebGPU, no ambos).
6. Mobile: escenas Spline + WebGPU degradan a WebGL — testear en el dispositivo real (V6 smoke con IstarAuto/playwright).

## Workflow con agentes

1. La escena se diseña en Spline editor (humano o agente de Spline) → Export → Code → copiar URL `.splinecode`.
2. El agente integra con la opción correcta según el proyecto (portal nativo → viewer; React → react-spline).
3. Interacción código↔escena: nombrar objetos/variables en el editor con nombres claros (`Cube`, `mySize`) — el runtime los busca por nombre.
4. Verificación: V6 con playwright — snapshot del canvas, consola sin errores, y event handler responde.

Reglas compartidas (reduced motion, performance, testing): ver `SKILL.md` del skill.
