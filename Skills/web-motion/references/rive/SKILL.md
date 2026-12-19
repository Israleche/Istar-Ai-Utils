---
name: rive-integration
description: 'Integrate interactive Rive (.riv) animations into Istar web and mobile projects. Use for animations, micro-interactions, loading states or stateful UI (spinners, toggles, characters, dashboards) on web, React, Flutter or mobile; or when comparing Lottie, CSS and GIF against Rive. Covers the installed runtimes, demo assets, the standalone no-bundler pattern and the canvas/canvas-lite/webgl2 variants.'
metadata:
  opencode/autoinvoke: false
---

# Rive Integration

Animaciones interactivas state-driven vía rive.app. Stack en IstarClaw (`$env:ISTARCLAW_DIR`; si no está definida, localizar la copia local en el workspace, no asumir ruta). Docs: https://rive.app/docs/runtimes/web/web-js · React: https://rive.app/docs/runtimes/react/react · Renderer: https://rive.app/docs/runtimes/web/canvas-vs-webgl

## Cuándo usar Rive vs alternativas

| Caso | Elegir |
|------|--------|
| Animación con lógica de estados (hover/tap/data-driven) | **Rive** |
| Muchas animaciones simples concurrentes, peso crítico | `@rive-app/canvas-lite` o CSS |
| Animación lineal simple decorativa | CSS keyframes |
| Video real | `<video>` |

## Elegir runtime

| Paquete | Renderer | Cuándo |
|---------|----------|--------|
| `@rive-app/webgl2` | Rive Renderer | **default web**: fidelidad total (Vector Feathering, GPU canvas) |
| `@rive-app/canvas` | Canvas2D | muchas instancias en pantalla, paquete algo menor, sin features exclusivas del Rive Renderer |
| `@rive-app/canvas-lite` | Canvas2D | mínimo peso: sin text/layout/audio/scripting |
| `@rive-app/react-webgl2` | Rive Renderer | default en React |
| `@rive-app/react-canvas` / `-lite` | Canvas2D | misma lógica en React |

## Recursos disponibles (no re-instalar)

- npm raíz IstarClaw: `@rive-app/canvas`, `@rive-app/react-canvas` (otras variantes: ver `$env:ISTARCLAW_DIR\package.json`)
- Runtime standalone (sin bundler): `$env:ISTARCLAW_DIR\portal\demos\rive.js`
- Assets demo: `$env:ISTARCLAW_DIR\portal\assets\rive` (`.riv`) · Demo funcional: `$env:ISTARCLAW_DIR\portal\demos\rive-demo.html`
- Doc completa: `$env:ISTARCLAW_DIR\docs\herramientas\rive.md`

## Patrón standalone (HTML estático / dashboard agent)

```html
<canvas id="rv" width="500" height="500"></canvas>
<script src="rive.js"></script>
<script>
  const r = new rive.Rive({
    src: "../assets/rive/file.riv",       // ruta RELATIVA al HTML: verificar
    canvas: document.getElementById("rv"),
    stateMachine: "nombreStateMachine",   // plural stateMachines solo en runtime < 2.41
    autoplay: true,
    onLoad: () => r.resizeDrawingSurfaceToCanvas(),
  });
  // disparar inputs:
  // r.contents.stateMachineInputs("nombreStateMachine").find(i => i.name === "trigger")?.fire();
</script>
```

## Patrón React

```tsx
import { useRive, Layout, Fit, Alignment } from "@rive-app/react-canvas"; // o react-webgl2
const { rive, RiveComponent } = useRive({
  src: "anim.riv",
  stateMachine: "State Machine 1",
  autoplay: true,
  layout: new Layout({ fit: Fit.Contain, alignment: Alignment.Center }),
});
// <RiveComponent style={{ width: 200 }} />
```

Data binding: `rive.viewModelInstance` + hooks `useViewModelInstance*` (ver docs de React).

## Pausar fuera del viewport

`pauseOffscreen` no es un parámetro del runtime: se implementa con IntersectionObserver.

```js
const io = new IntersectionObserver(([entry]) => {
  entry.isIntersecting ? rive?.play() : rive?.pause();
}, { rootMargin: "200px" });
io.observe(canvasEl); // cleanup: io.disconnect() al desmontar
```

## Checklist de implementación

1. `.riv` del editor (o marketplace rive.app/community); nunca commitear `.riv` sin verificar `.gitattributes` (`*.riv binary`).
2. **Pausa fuera del viewport** con IntersectionObserver (arriba), y cleanup del observer.
3. `webgl2` para heros/visuales grandes; `canvas` (o lite) para widgets pequeños o muchas instancias.
4. WASM vía CDN (unpkg; `enableRiveAssetCDN` default true) o self-host con hash de versión; `.riv` self-hosted.
5. `enableSettling` / `deferDecoding` para bajar render idle y tiempo de carga (ver Rive Parameters).
6. Para PySide6/Manager local: WebView con el patrón standalone (NO existe runtime Qt nativo).
7. Wear OS 32-bit: validar compatibilidad antes de asumir soporte del runtime Android.
8. Reduced motion: si `prefers-reduced-motion: reduce`, no autoplay; mostrar frame idle/estado estático.
9. Verificar siempre con Playwright: render + consola sin errores + screenshot + network entries de `.riv`.

Caso real de referencia (analizado 2026-08-26): intercom.com usa `@rive-app/webgl2`, `.riv` de 133-356KB, assets vía CMS. Detalles: `$env:ISTARCLAW_DIR\docs\herramientas\casos-reales.md`.

## Diseño (para cuando IstarCode genere la UI alrededor)

- Renderer GPU vectorial 120fps; los `.riv` son hasta 90% más livianos que Lottie/AE.
- La lógica vive en la State Machine dentro del `.riv` — el código solo dispara inputs/listens events.
- Data binding conecta datos runtime a propiedades visuales sin tocar código de animación.

Reglas compartidas (reduced motion, performance, testing): ver `SKILL.md` del skill.
