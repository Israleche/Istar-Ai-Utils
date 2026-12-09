---
name: rive-integration
description: 'Integrate interactive Rive (.riv) animations into Istar web and mobile projects. Use for animations, micro-interactions, loading states or stateful UI (spinners, toggles, characters, dashboards) on web, React, Flutter or mobile; or when comparing Lottie, CSS and GIF against Rive. Covers the installed runtimes, demo assets, the standalone no-bundler pattern and the canvas/canvas-lite/webgl2 variants.'
metadata:
  opencode/autoinvoke: false
---

# Rive Integration

Animaciones interactivas state-driven vía rive.app. Stack ya instalado en el `<IstarClaw repo>` (rutas relativas a ese repo, no absolutas de máquina).

## Cuándo usar Rive vs alternativas

| Caso | Elegir |
|------|--------|
| Animación con lógica de estados (hover/tap/data-driven) | **Rive** |
| Muchas animaciones simples concurrentes, peso crítico | `@rive-app/canvas-lite` o CSS |
| Animación lineal simple decorativa | CSS keyframes |
| Video real | `<video>` |

## Recursos disponibles (no re-instalar)

- npm raíz del repo destino (`<IstarClaw repo>`): `@rive-app/canvas`, `@rive-app/react-canvas`
- Runtime standalone (sin bundler): copiar `portal/demos/rive.js` (ruta relativa al `<IstarClaw repo>` destino)
- Assets demo: `portal/assets/rive/*.riv` · Demo funcional referencia: `portal/demos/rive-demo.html`
- Doc completa: `docs/herramientas/rive.md`

## Patrón standalone (HTML estático / dashboard agent)

```html
<canvas id="rv" width="500" height="500"></canvas>
<script src="rive.js"></script>
<script>
  const r = new rive.Rive({
    src: "../assets/rive/file.riv",   // ruta RELATIVA al HTML — gotcha: verificar
    canvas: document.getElementById("rv"),
    autoplay: true,
    stateMachines: "nombreStateMachine",
    onLoad: () => r.resizeDrawingSurfaceToCanvas(),
  });
  // disparar inputs:
  // r.contents.stateMachineInputs("nombreStateMachine").find(i => i.name === "trigger")?.fire();
</script>
```

## Patrón React

```tsx
import { useRive } from "@rive-app/react-canvas";
const { rive, RiveComponent } = useRive({ src: "anim.riv", autoplay: true });
// <RiveComponent style={{width:200}} />
```

## Checklist de implementación

1. `.riv` del editor (o marketplace rive.app/community); nunca commitear `.riv` sin verificar `.gitattributes` (`*.riv binary`). La regla vive en `IstarFormat/.gitattributes` de este repo (IstarFormat) y debe verificarse —y estar también— en el repo destino donde se versionen los `.riv`.
2. **`pauseOffscreen: true`** en toda animación (patrón Intercom en producción — pausa fuera de viewport).
3. Runtime webgl2 para heros/visuales grandes; `@rive-app/canvas` (o lite) para widgets pequeños.
4. WASM vía CDN (unpkg) + `.riv` self-hosted con hash de versión.
5. Para PySide6/Manager local: WebView con el patrón standalone (NO existe runtime Qt nativo).
6. Wear OS 32-bit: validar compatibilidad antes de asumir soporte runtime Android.
7. Verificar siempre con Playwright: render + consola sin errores + screenshot + network entries de `.riv`.

Caso real de referencia (analizado 2026-08-26): intercom.com — `@rive-app/webgl2@2.38.5`, `.riv` de 133-356KB, `pauseOffscreen:true`, assets vía CMS. Detalles: `docs/herramientas/casos-reales.md`.

## Diseño (para cuando IstarCode genere la UI alrededor)

- Renderer GPU vectorial 120fps; los archivos `.riv` son hasta 90% más livianos que Lottie/AE.
- La lógica vive en la State Machine dentro del `.riv` — el código solo dispara inputs/listens events.
- Data binding permite conectar datos runtime a propiedades visuales sin tocar código de animación.
