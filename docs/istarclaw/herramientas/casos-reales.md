# Casos reales: Rive, Lenis y Anime.js en producción

> Análisis de sitios reales (2026-08-26): HTML descargado + bundles JS inspeccionados + network requests vía Playwright.
> Raw HTMLs en `%TEMP%\site-analysis\` (transitorio, este doc es la fuente permanente).

## Metodología

1. Listas de showcase oficiales (lenis.dev/showcase, awwwards.com/websites/anime-js).
2. Download HTML con headers de browser real → grep de marcadores (`lenis`, `data-lenis-*`, `@rive-app`, `.riv`, `animejs`).
3. Para SPAs: seguir bundles `_nuxt/*.js` / `build/assets/*.js` y grepear dentro.
4. Para Rive (lazy-load): Playwright + `performance.getEntriesByType('resource')` filtrando `rive|riv|wasm`.

## Hallazgos por librería

### Lenis — el más ubicuo (7 sitios confirmados)

| Sitio | Stack detectado | Patrón de integración |
|-------|-----------------|----------------------|
| **aardvarkbookclub.com** | Webflow + Barba.js + GSAP + **lenis@1.3.17 vía jsDelivr CDN** | CDN + CSS `lenis.css`; `data-lenis-prevent` en menú overlay |
| **pellmell.fr** | Nuxt + GSAP | Bundle `_nuxt`: **76x gsap, 36x lenis** — integración Lenis↔ScrollTrigger con `scrollerProxy` (patrón canónico GSAP), `anchors: true` |
| **agencefoudre.com** | Vite + Barba.js | `data-lenis-prevent` en popin de contacto |
| **dogelonmars.com** | Nuxt + canvas | `data-lenis-prevent` en drawer móvil |
| **evolveprivatewealth.com** | — | Las 3 variantes: `data-lenis-prevent`, `-touch`, `-wheel` (control fino de scroll anidado) |
| **linearity.io** | — | lenis detectado en HTML |
| lenis.dev (auto) | Next.js | — |

**Patrón transversal:** `data-lenis-prevent` (y variantes touch/wheel) en TODOS los overlays/menús — es la práctica estándar anti-scroll-lock. Validación de nuestra skill: configuración idéntica a la nuestra (CSS classes + anchors).

### Rive — dentro de bundles, invisible en HTML estático

| Sitio | Evidencia (network/HTML) | Patrón |
|-------|--------------------------|--------|
| **intercom.com** | `@rive-app/webgl2@2.38.5/rive.wasm` desde unpkg + **2 `.riv` self-hosted** (356KB + 133KB transferidos) | Render **webgl2** para hero animados; assets `.riv` versionados por hash en Sanity CMS (`type:"rive", pauseOffscreen:true`) |
| Duolingo | No visible en HTML/`app.js` inicial → carga lazy por bundle de ejercicio (SPA) | — |

**Patrones clave Intercom:**
- **`pauseOffscreen: true`** — pausa la animación fuera de viewport (perf crítico, doc nuestra no lo tenía).
- Runtime **webgl2** (no canvas) para visuales grandes — canvas-lite solo para listas.
- WASM desde unpkg CDN (~551ms), `.riv` desde su propio dominio (cache + control).
- CMS-driven: el `.riv` es un campo de asset del CMS, no hardcode.
- Solape media responsive: `align`, `fit: Contain` por breakpoint (small/large).

### Anime.js — chunk dedicado con bundler (y sorpresa de versión)

| Sitio | Evidencia | Patrón |
|-------|-----------|--------|
| **realestateabbey.com** | Vite build: `build/assets/animejs-37453147.js` (18KB) como chunk separado + `modulepreload` | **Code-splitting**: animejs en chunk propio con preload — no inline en el bundle principal |
| animejs.com (auto) | 28x animejs | — |
| aurora, irisventure, nominal, altis, slap | Sin marcadores (gsap u otras) | — |

**Hallazgo clave (bundle descargado y analizado):** el chunk de realestateabbey es **Anime.js v3.2.1** (`x.version="3.2.1"`, API `anime({...})` con `.timeline()`, `x.stagger`, easings penner) — **NO v4**. Muchos sitios "con anime.js" en awwwards siguen en v3: la migración v3→v4 (API module-first `animate()`) no es masiva todavía. Implicación: los ejemplos/copiloteados de la web siguen mayoritariamente en v3 — cuidado al copiar código de sitios reales, y valor diferencial en dominar v4.

**Lección de tooling:** `Invoke-WebRequest` de PowerShell se colgó 2 veces con este bundle; `curl.exe -L --max-time 40` lo descargó al primer intento. Para downloads de assets grandes, preferir `curl.exe`.

## Negative findings (también valiosos)

- **linear.app**: Next.js + framer-motion (29x) — los productos dev-SSR prefieren motion/framer, no lenis/animejs.
- **stripe.com**: cero marcadores de las 3 libs.
- Los showcases no siempre usan la lib en la home (lazy-load o campañas puntuales como Spotify Wrapped).

## Lecciones absorbidas para IstarClaw

| Lección | Acción |
|---------|--------|
| `pauseOffscreen: true` en toda animación Rive | ✅ Añadido a skill `rive-integration` (checklist) |
| webgl2 para hero grandes, canvas para widgets | ✅ Registrado en doc rive.md |
| `.riv` como asset de CMS versionado | Patrón a replicar si el portal crece (Sanity/contenido) |
| `data-lenis-prevent{-touch,-wheel}` en overlays | ✅ Confirmado en skill `lenis-smooth-scroll` |
| Lenis+GSAP → `scrollerProxy` | Referencia si algún día usamos GSAP |
| Anime.js como chunk separado con `modulepreload` | Patrón para Vite en suite/dashboards |
| Lenis vía CDN (`lenis@X.Y.Z/dist/lenis.css`) es opción válida vs npm | Ya documentado |

## Fuentes

- HTML raw + bundles: `%TEMP%\site-analysis\` (aardvark, pellmell×4 bundles, intercom, dogelon, linearity, evolve, realestateabbey, linear, stripe, duolingo, duo-app.js)
- Network traces Playwright: intercom.com (rive wasm + 2 riv), simpleclub.com (sin rive en landing)
