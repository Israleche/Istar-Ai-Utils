# Rive (rive.app) — Motor de experiencias interactivas

> Registrado: 2026-08-26 · Fuente: rive.app + docs oficiales · Verificación web-first

## Qué es

Rive es el "interactive experience engine" detrás de Spotify Wrapped, Duolingo, Disney, ESPN y LinkedIn (~2B usuarios alcanzados). Combina en una sola herramienta:

1. **Editor** — diseño + animación + código (scripting ya en vivo, 2026) colaborativo
2. **Formato stateful** (.riv) — archivo con State Machines que es lo que shippea a producción (no mockup ni handoff)
3. **Runtimes open-source** — librerías nativas por plataforma
4. **Rive Renderer** — motor vectorial GPU-accelerated, 120fps, archivos hasta 90% más livianos que Lottie/After Effects

## Capacidades principales

| Feature | Qué permite |
|---------|-------------|
| **State Machine** | Lógica de estados (inputs, triggers, blend states) definida visualmente; controlada desde código en runtime. El puente animator↔developer |
| **Scripting** | Código dentro del editor (LIVE 2026) para lógica avanzada sin runtime externo |
| **Data binding** | Vincular propiedades de la animación a datos dinámicos en runtime |
| **Events** | Disparar eventos desde la animación hacia la app (ej. SwiftUI nativo) |
| **Layouts / constraints** | Responsive adaptativo (como flexbox) dentro del arte mismo |
| **Bones + IK** | Rigging esquelético para personajes |
| **Trimmables / text** | Texto dinámico y audio/video embebido |
| **Marketplace** | Assets/community files reutilizables |

## Runtimes disponibles

Web (JS/WASM) · React · React Native · iOS · macOS · Android · Flutter · Framer · Webflow · Wix Studio · C++ · Unity · Unreal · Defold.

Docs: <https://rive.app/docs/runtimes/getting-started> · awesome-list: <https://github.com/rive-app/awesome-rive>

## Uso en el ecosystem Istar

| Contexto | Aplicación concreta |
|----------|---------------------|
| **Manager local (PySide6)** | Widgets UI animados vía WebView + `@rive-app/canvas` (no hay runtime Qt nativo); alternativa ligera a GIFs/Lottie |
| **Dashboards web** (agent `/agent`, portal istarcloud.uk) | Loading states, feedback interactivo, micro-interacciones con `.riv` + runtime JS (`npm i @rive-app/canvas`) |
| **IstarCode / opencode workflow** | Al pedir animaciones interactivas para web/móvil, preferir Rive sobre Lottie/CSS cuando hay lógica de estados; el agente genera/integra el runtime, el diseño se hace en editor Rive |
| **Apps móviles mesh** (Wear OS / Android) | Runtime Android/Kotlin soporta .riv — peso mínimo ideal para hardware limitado (Watch 5 Pro 32-bit requiere validar compatibilidad WASM/artefactos antes) |
| **Games** (Pterodactyl/MCPE ecosistema aparte) | Game UI en Unity/Unreal via runtimes oficiales |

## Quick start (web)

```html
<canvas id="canvas" width="500" height="500"></canvas>
<script src="https://unpkg.com/@rive-app/canvas@2"></script>
<script>
  const r = new rive.Rive({
    src: "assets/anim.riv",
    canvas: document.getElementById("canvas"),
    autoplay: true,
    stateMachines: "bumpy",
    onLoad: () => r.resizeDrawingSurfaceToCanvas(),
  });
</script>
```

Inputs de la State Machine se disparan desde JS: `r.contents.stateMachineInputs("bumpy")`.

## Notas

- Free tier del editor permite crear/colaborar; planes pagos agregan funciones de equipo.
- Ventajas citadas vs Lottie/AE: ~4x más rápido en producción, -90% peso de archivo, sin handoff (lo del editor ES producción).
- No confundir con Rive (rive.app) vs otros productos homónimos.

## Instalado en IstarClaw (2026-08-26)

| Artefacto | Ubicación | Notas |
|-----------|-----------|-------|
| `@rive-app/canvas` + `@rive-app/react-canvas` (npm) | `package.json` raíz | Runtime web completo y binding React |
| Assets demo `.riv` | `portal/assets/rive/` (`vehicles.riv`, `off_road_car.riv`) | Descargados de `cdn.rive.app/animations/` |
| Demo smoke-tested | `portal/demos/rive-demo.html` + `rive.js` (copiado desde node_modules, uso sin bundler) | State Machine "bumpy" renderiza vehículo — verificado con Playwright (0 errores consola) |
| `.gitattributes` | raíz repo | `*.riv binary` (previene corrupción CRLF/LF, recomendación oficial Rive) |

**Variantes runtime web:** `@rive-app/canvas` (completo: texto/layout/audio/scripting) · `@rive-app/canvas-lite` (mismo API, más chico, sin texto/audio/scripting — ideal para muchas animaciones concurrentes) · `@rive-app/webgl2` (GPU directa para UI compleja).

**Uso futuro:** copiar `portal/demos/rive.js` como patrón standalone o importar `@rive-app/canvas` desde npm donde haya bundler (suite, dashboards React).
