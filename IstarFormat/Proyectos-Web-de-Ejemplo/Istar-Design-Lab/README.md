---
title: Istar Design Lab
description: Functional identity experiments for the Istar ecosystem.
---

# Istar Design Lab

From this directory, run `npm install` followed by `npm start` and open
<http://127.0.0.1:4175/>. The project requires Node.js and a modern browser.
GSAP and ScrollTrigger are served locally from the installed package; no remote
service is needed at runtime. The product pages use local simulation data. The
[prior draft](../Istar-Identity-Draft/index.html) remains available for comparison.

## Mapa para agentes: elegir superficie sin leer todo el código

Start here: pick one row, read only that surface card in
[Fichas por superficie](#fichas-por-superficie),
then open only the cited source file and function. The lab is an integrated
demonstration, not a drop-in component library and not a production adapter.

| I want to prototype | Route | Source to copy or adapt | Do not use it for |
|---|---|---|---|
| Product-first presentation, editorial index, simulated decision narrative | `#inicio` | `mountHome` and `atlasField` in [`creative.js`](creative.js); `shell.css` (`atlas`, `story`, `intent`) | Dense operational UI, data entry, or content that exists only after a scroll animation |
| Agent conversation with drafts, simulated replies and retry | `#claw` | `mountClaw` in [`products.js`](products.js); [`products.css`](products.css) | A real chat backend, model calls, or drafts persisted across reload (drafts are in memory only) |
| Operational dashboard, filters, service table and detail | `#cloud` | `mountCloud` in [`products.js`](products.js); [`products.css`](products.css) | Live infrastructure data or control; treat every reading as a local simulation |
| Component states, icons, typography specimen, shared-indicator tabs, form flow | `#componentes` | `mountComponents` in [`labs.js`](labs.js); [`labs.css`](labs.css) | A finished product theme or a copy-paste component library |
| Springs, retargeting, FLIP reorder, interruptible transitions | `#movimiento` | `mountMotion` in [`labs.js`](labs.js); [`labs.css`](labs.css) | Decorative loops that carry no state, or motion that cannot be interrupted or paused |
| Glass, liquid refraction and material comparison | `#materiales` | `mountMaterials` and `makeLensMap` in [`labs.js`](labs.js); [`labs.css`](labs.css) | Dense lists, repeated cards, or production use before measuring slider cost on target hardware |
| Art-direction studies: generated field, editorial paper scene, WebGL lens | `#creativo` | `mountCreative`, `mountMeridian`, `mountArchive`, `mountThreshold` in [`creative.js`](creative.js); `createOptics` in [`optics.js`](optics.js); `shell.css` creative stages | Primary content that depends on WebGL, or operational density copied from the Archivo display scene |

## Contrato de ejecución del laboratorio

| File | Contract an agent must preserve |
|---|---|
| [`index.html`](index.html) | The single shell: the rail with the seven `data-route` links, the SVG symbol library (`<symbol>` + `<use>`), `main#workspace` (`tabindex="-1"`, skip-link target), the Apariencia `<dialog>` (theme, accent, reduced motion, reduced transparency, interface sound) and the visually hidden announcer `p#announcement` (`role="status"`). It loads [`tokens.css`](tokens.css) and [`shell.css`](shell.css) eagerly; every other module and stylesheet is lazy. |
| [`app.js`](app.js) | Hash router: `routes` maps each hash to a title and a lazy loader; an unknown hash falls back to `#inicio`; `#workspace` (skip link) and a repeated hash do not remount. The query string becomes `routeParams`. Module and CSS load in parallel (`product()`, `lab()`, cached `loadStyles()`; a failed stylesheet is evicted so a retry can succeed). A navigation revision counter discards stale async loads. On route change: announce the title, scroll to top, focus the new `h1` (or `main` when there is none) if a view was already shown, and run the entry animation only when motion is allowed. On failure: if loading failed before disposal, the previous hash and view stay together and the error is announced; if mounting failed after disposal, an error notice replaces the view instead of presenting the old view as the new route. `renderAppearance()` writes `data-theme`, `data-motion`, `data-glass` and `data-accent` on `<html>` (sage deletes `data-accent`), disables a toggle the operating system already forces, and dispatches `istar:appearance`. Ctrl/Cmd+K opens the command palette (`#command-palette`, filterable route links in a native dialog); Ctrl/Cmd+, opens Appearance. |
| `mount*(host, context)` | Every surface is `mount*(host, context)`: the mount owns `host` and fills it; `context.motionAllowed()` re-reads the current `data-motion` (call it at action time, never cache it at import); `context.announce(text)` writes the announcer; `context.routeParams` is a `URLSearchParams` from the hash query; `context.onCleanup(cb)` registers teardown (listeners, timers, RAF, observers, animations, renderers) that runs when the surface is left. A mount may also return a `dispose` function, which the router calls before the `onCleanup` callbacks. Documented exception: the home GSAP scroll narrative in `mountHome` is released through the returned dispose rather than an early `onCleanup` registration, so that GSAP context is not covered by the same guarantee. |
| [`serve.js`](serve.js) | Closed whitelist server: only file names in its `files` map are served, so every new served file must be added there. It binds `127.0.0.1`, accepts only `GET` and `HEAD`, sends `Cache-Control: no-store`, and maps the two GSAP entries to the local `node_modules` package. |
| [`package.json`](package.json) | `npm start` runs [`serve.js`](serve.js); `npm run check` runs `node --check` over every lab script. The only dependency is the local GSAP package; there is no runtime service and no CDN. |

## Invariantes al traducir un patrón

| Invariant | In the lab | When translating |
|---|---|---|
| Semantic tokens, not primitives | Components consume `--bg`, `--surface`, `--raised`, `--ink`, `--muted`, `--line`, `--accent`, `--on-accent`, `--success`, `--warning`, `--danger`, `--data-second`, `--glass`, `--edge`, `--shadow`, `--space-*`, `--radius-*`, `--font-*` and `--motion-*` from [`tokens.css`](tokens.css) | Use semantic tokens. Primitives (`--graphite-*`, `--paper-*`, `--sage-*`) stay inside `tokens.css`; direct scene values are allowed only as a declared scene exception (see Tokens below). |
| Theme and preference attributes | `data-theme` (`dark`, `light`, `oled`), `data-accent` (`sage` by default with no attribute, `lavender`, `butter`, `rose`), `data-motion` (`full`, `reduced`), `data-glass` (`clear`, `solid`) on `<html>` | Never hardcode a theme branch in a component; react to the attributes and `istar:appearance` instead. |
| Reduced motion keeps feedback | Reduced motion cancels springs, entry animation, field aiming and scroll effects, but focus feedback stays instant and every animated control keeps an equivalent direct control (position sliders in Umbral and Meridiano, pause state in Materiales) | Replace motion with an instant final state plus an equivalent control; never remove the state change itself. |
| Reduced transparency stays legible | `data-glass="solid"` and the system media query set solid surfaces (`--surface` or a declared solid scene value) and remove `backdrop-filter` | A reduced-transparency surface must be opaque and readable, never merely less blurred glass over busy content. |
| Visible focus and a focus destination | Skip link to `main#workspace`; route change focuses the new heading or `main`; in-surface indexes jump to sections; focus and hover aim the home field | After any jump, dialog or route change, focus must land somewhere logical and visible, never on `body`. |
| Everything is released on exit | Surfaces register listeners, timers, RAF, observers, WAAPI/GSAP animations and the WebGL renderer with `onCleanup` or the returned dispose | Leaving a surface must stop its simulations, ticks and render loops; test by navigating away and back. |
| Usable without GSAP or WebGL | Content is in the DOM before animation; the home intent stage falls back to setting SVG attributes directly; Umbral falls back to a vector view with disabled controls and a status line | The animated or rendered layer is an enhancement; the task must be completable without it. |
| Simulated data is always labeled | Claw and Cloud carry simulation badges and notes; the home intent stage says `DATOS SIMULADOS`; the continuity demo is labeled simulated | Never present lab data, latency or status as live, and keep the label when copying the pattern. |
| Continuous motion explains state and can pause | The Cloud network signal pauses off screen; the Materials backdrop has a pause control; springs are bounded interactions | No decorative loop may be the only carrier of information, and continuous movement needs a pause path. |
| Performance budgets | Pointer and scroll handlers throttle through `requestAnimationFrame` and reuse cached layout; displacement maps are generated at half resolution and cached (at most eight); off-screen animation pauses; slider map generation still runs on the main thread | No heavy work per pointer or scroll event; measure the hot path (Materials sliders, field aiming, springs) on target hardware before promoting it. |

## Fichas por superficie

### #inicio: Presentation

- **Use for:** product-first presentation; numbered editorial index; a generated field that aims at pointer and keyboard focus; a three-step simulated Cloud review (explore, compare, decide) linked into `#cloud?service=index`; an optional GSAP scroll narrative.
- **Do not use for:** dense operational screens, forms, or any content that only exists while a scroll animation runs.
- **Pattern:** framed specimen field plus editorial index, then narrative chapters with a stable reading layer over a responding SVG path.
- **Source:** `mountHome` and `atlasField` in [`creative.js`](creative.js); styles in [`shell.css`](shell.css). GSAP loads through `loadMotionEngine` in the same file. The field renders on canvas, not per-frame SVG path mutation, so pointer aiming stays cheap on low-end GPUs; keep that boundary when adapting it.
- **Invariants:** usable without GSAP; reduced motion keeps instant focus feedback and shows the final intent state; intent changes are announced with `context.announce`; pointer aiming is rAF-throttled and yields to a focused entry; the Cloud link survives reload and resets Cloud filters through `routeParams`.
- **Verify:** move the pointer and Tab through the entries; switch each intent by keyboard; open the Cloud link; repeat with reduced motion and on a narrow screen.

### #claw: IstarClaw

- **Use for:** choosing an agent, keeping separate unsent drafts per conversation, showing replies in progress and recoverable errors, cancel and retry, and preserving reading position.
- **Do not use for:** a production chat integration, model calls, or persistent drafts. Drafts live in memory until page reload; no adapter is provided.
- **Pattern:** conversation list that identifies drafts, pending replies and recoverable errors; a new reply keeps the reading position when scrolled away and offers a keyboard-accessible jump; suggestions append only within the character limit.
- **Source:** `mountClaw` in [`products.js`](products.js); styles in [`products.css`](products.css).
- **Invariants:** simulation is labeled in the UI; retry reuses the original agent without duplicating the message; pending simulations are cancelled on exit through `onCleanup` and the returned dispose; header jumps scroll to conversations, active conversation and composer.
- **Verify:** type drafts in two conversations, switch views and confirm both survive in-session, reload and confirm they are gone; simulate a response error, retry, cancel; check the jump-to-latest control by keyboard.

### #cloud: IstarCloud

- **Use for:** combined service and status filters, density and sample-period changes, service detail, a horizontally scrollable service table, and a simulated refresh error.
- **Do not use for:** live infrastructure state or control, and do not copy this surface as the IstarCloud token contract (see Tokens below).
- **Pattern:** filter summary with a clear action in the result context, an explanation when the selected service is filtered out, and a linked detail consistent with the home intent stage (`#cloud?service=index`).
- **Source:** `mountCloud` in [`products.js`](products.js); styles in [`products.css`](products.css).
- **Invariants:** local simulation is labeled; `Alt+/` focuses search only while this view is active and never intercepts text fields or dialogs; the table scrolls horizontally by touch and by arrow keys when focused; the network signal animation pauses while its strip is off screen; header jumps scroll to overview, table and detail.
- **Verify:** combine and clear filters, change density and period, simulate the refresh error, open `#cloud?service=index` cold, and test `Alt+/` inside and outside the view.

### #componentes: Components

- **Use for:** action hierarchy and feedback states, SVG iconography, a variable-weight typography specimen with a custom phrase, an interruptible shared-indicator view switch, and a create-space flow (form, review dialog, live table).
- **Do not use for:** adopting the lab density or CSS wholesale as a product component library; translate the states and behavior, then restyle with the target tokens.
- **Pattern:** editorial index jumps to actions, iconography, typography and the example flow; the shared indicator survives wrapped layouts.
- **Source:** `mountComponents` in [`labs.js`](labs.js); styles in [`labs.css`](labs.css).
- **Invariants:** preserve focus order and visible focus through the dialog flow; reduced motion moves the indicator instantly with no animation; phrase changes are announced.
- **Verify:** complete the form flow by keyboard only, resize through a wrapped layout and confirm the indicator still tracks, repeat with reduced motion on.

### #movimiento: Motion

- **Use for:** comparing soft and agile spring parameters, retargeting a spring mid-flight, FLIP reorder, and an interruptible transition to simulated signal detail.
- **Do not use for:** ambient loops, or transitions that cannot be interrupted by the next user action.
- **Pattern:** parameter controls with restore-defaults that keeps the current position, plus a continuity demo whose detail transition can be interrupted.
- **Source:** `mountMotion` in [`labs.js`](labs.js); styles in [`labs.css`](labs.css).
- **Invariants:** motion exists to explain focus, selection or continuity; spring values and the new order are announced; reduced motion cancels or skips the animation and lands on the final state; cleanup is registered with `onCleanup`.
- **Verify:** retarget mid-flight, reorder, restore defaults mid-animation, and repeat under reduced motion while listening for announcements.

### #materiales: Materials

- **Use for:** comparing five surfaces over one wide vector test bench; liquid refraction against glass; adjusting or resetting refraction, border and specular light; pausing the backdrop.
- **Do not use for:** glass on dense lists or data surfaces, or production refraction before measuring map generation (sliders generate maps on the main thread).
- **Pattern:** one bench, switchable surfaces, independent controls, and criteria notes that separate contrast, preferences and fallback.
- **Source:** `mountMaterials` and `makeLensMap` in [`labs.js`](labs.js); styles in [`labs.css`](labs.css).
- **Invariants:** at most eight displacement maps, generated at half resolution and refreshed when the surface is visible; the border control advances in 2px steps, so the readout always matches the border applied in the generated map; the control states when reduced motion already stopped the backdrop; the backdrop pauses off screen; glass stays on actionable floating layers.
- **Verify:** switch all five surfaces, move every slider, reset, pause, and repeat with reduced motion and reduced transparency; measure slider responsiveness with CPU throttling.

### #creativo: Creative

- **Use for:** comparing three art directions — Meridiano (field), Archivo (editorial paper) and Umbral (WebGL optical lens) — with only the selected direction mounted.
- **Do not use for:** mounting several variants at once, depending on WebGL for content, or carrying the Archivo display scale into operational views.
- **Pattern:** a direction gallery whose dispatcher (`mountCreative`) cleans up the previous variant before mounting the next; each variant exposes direct controls for tension, phrase or position and refraction.
- **Source:** `mountCreative`, `mountMeridian`, `mountArchive` and `mountThreshold` in [`creative.js`](creative.js); `createOptics` in [`optics.js`](optics.js); creative stage styles in [`shell.css`](shell.css).
- **Invariants:** Meridiano keeps pointer aim and position sliders synchronized; Archivo announces each phrase and cancels its transition under reduced motion; Umbral keeps pointer and sliders synchronized, repositions from the sliders under reduced motion, and degrades to a labeled vector view with disabled controls when WebGL is unavailable. Archivo and Umbral stage colors are declared scene exceptions (see Tokens below), not tokens to copy.
- **Verify:** switch directions repeatedly and confirm no duplicated listeners or renderers remain; drive every variant by keyboard; repeat Umbral with reduced motion and with WebGL blocked.

## Mapa completo de archivos fuente

| File | Role | Main trap |
|---|---|---|
| [`app.js`](app.js) | Hash router, lazy module and stylesheet loading, Apariencia state (`renderAppearance`), announcer, focus and failure recovery | A slow load must not dispose the current view; the revision counter, not the click order, decides which navigation wins |
| [`creative.js`](creative.js) | `#inicio` (`mountHome`, `atlasField`, GSAP narrative) and `#creativo` variants (`mountMeridian`, `mountArchive`, `mountThreshold`) | The home GSAP context is released only through the returned dispose; re-registering it early would change that guarantee |
| [`labs.js`](labs.js) | `#componentes` (`mountComponents`), `#movimiento` (`mountMotion`), `#materiales` (`mountMaterials`, `makeLensMap`) | Material sliders generate displacement maps; measure before promoting, and keep the cache and half-resolution budget |
| [`products.js`](products.js) | `#claw` (`mountClaw`) and `#cloud` (`mountCloud`) simulated product scenes | Timers and simulated replies must be cancelled on exit; drafts are memory-only and every datum is simulated |
| [`optics.js`](optics.js) | WebGL lens renderer for Umbral (`createOptics`) | It may return nothing when WebGL is unavailable; the caller must show the fallback and dispose the renderer on exit |
| [`sound.js`](sound.js) | Optional interface tick (`playTick`) through WebAudio, with no audio assets | Off by default; the audio context can only resume after a user gesture, so silence is not a bug |
| [`serve.js`](serve.js) | Whitelist static server on `127.0.0.1` for the lab | A new file is a 404 until it is added to the `files` map; the server never serves directories or arbitrary paths |
| [`tokens.css`](tokens.css) | Lab primitives, semantic themes, fonts, spacing, radii and motion tokens | Provisional lab tokens; they are not the IstarCloud contract and must not override a live product |
| [`shell.css`](shell.css) | Rail, dialog, home scenes and creative stages (Archivo, Umbral) | Older home layers carry direct scene values; treat them as scene exceptions, not as the token pattern |
| [`labs.css`](labs.css) | Styles for Componentes, Movimiento and Materiales | Selectors are coupled to the DOM and `data-*` states built by [`labs.js`](labs.js) |
| [`products.css`](products.css) | Styles for IstarClaw and IstarCloud scenes | Coupled to the simulated states (drafts, pending, errors) rendered by [`products.js`](products.js) |
| [`index.html`](index.html) | The single shell every route mounts into: rail, SVG symbols, workspace, Apariencia dialog, announcer | A route or icon added anywhere else is unreachable until the rail link and symbol exist here and in [`app.js`](app.js) |
| [`package.json`](package.json) | `start` (whitelist server) and `check` (`node --check` over all scripts); local GSAP dependency | Add every new script to `check` and every served file to [`serve.js`](serve.js), or `npm run check` and the browser will disagree |

## Tokens, temas y excepciones

| Key | Values in the lab |
|---|---|
| `data-theme` | `dark` (default graphite foundation), `light` (paper counterpart), `oled` (true-black background with adjusted surfaces) |
| `data-accent` | `sage` (default; `renderAppearance` removes the attribute), `lavender`, `butter`, `rose`; light theme uses darker accent values for contrast |
| `data-motion` | `full` or `reduced`; reduced when the local Apariencia setting **or** the system `prefers-reduced-motion` media query requests it, and the local toggle is disabled in the second case |
| `data-glass` | `clear` or `solid`; solid when the local setting **or** the system `prefers-reduced-transparency` media query requests it |

Boundary: this lab's `tokens.css` ≠ the vendored Cloud executable tokens ≠
`DESIGN.md` (IstarCloud).
The lab tokens are a provisional exploration. They do not sync from, or override,
the IstarCloud design system or any live product contract; before changing a
product, read that product's current source and instructions.

Declared scene exceptions (direct values, deliberate, not a token contract):

| Scene | Direct values | Why it is an exception |
|---|---|---|
| Archivo (`shell.css`, `.archive-stage`) | Paper background, ink text and border hexes in the creative stage | A light-only editorial exhibit that must not follow the surrounding theme |
| Umbral (`shell.css`, `.optic-stage`, `.optic-window`) | Near-black stage and window hexes around the WebGL canvas | A dark optical instrument whose contrast is tuned to the shader scene |
| Older home layers (`shell.css`, intent glass and story scenes) | Solid glass fallbacks and scene hexes for the simulated product windows | Contrast-tuned solid surfaces for `data-glass="solid"`; copy the behavior (opaque and legible), not the values |
| Local lab tokens (`labs.css`, `.lab-surface`) | `--lab-radius: 16px` and `--lab-duration: 170ms`, defined in `labs.css` rather than `tokens.css` | Component-local tokens for the Componentes, Movimiento and Materiales surfaces; they do not redefine the lab-wide radius or motion scales in `tokens.css` |
| Materiales light scene (`labs.css`, `[data-theme="light"]` Materiales overrides) | Direct hex/rgb values (e.g. `#fffdf4`, `#33483a`, rgb() shadows) around `.lab-material` | Paper counterpart of the material bench, contrast-tuned against the light test art; scene values, not a token contract |

Everything outside these declared scenes and the two local `labs.css` tokens above must consume semantic tokens from `tokens.css`.

### Token mapping vs Cloud system

Declared independence stands (Lab `tokens.css` ≠ vendored Cloud tokens ≠ `DESIGN.md`); equivalences below are informative only — no sync, no override. Values are dark · light unless noted.

| Lab variable ([`tokens.css`](tokens.css)) | Cloud equivalent ([`../../Frontend/web/shared/tokens.css`](../../Frontend/web/shared/tokens.css), [`../../DESIGN.md`](../../DESIGN.md)) | Relation |
|---|---|---|
| `--sage-200` `#bdcea4` | `--accent` dark `#bdcea4` (also `--primary-bg`) | Exact hex; Lab `--accent` resolves here in dark |
| `--sage-800` `#486443` | `--accent` light `#486443` | Exact hex; Lab `--accent` resolves here in light |
| Accent alternatives `lavender`/`butter`/`rose` `#dcd7ea`/`#f5ebaf`/`#ead8df` (dark) | `--lavender`/`--butter`/`--rose`, same hexes | Exact hex (dark); Lab light values are per-accent (lavender light `#5f5887` is the historical v2.1 accent) |
| `--bg` `#101112` · `#f3f2e9` | `--bg` `#171821` · `#f2f0f5` | Same role/name, different value |
| `--surface` `#1b1d1e` · `#fffdf4` | `--surface-1` `#20212c` · `#faf9fc` | Role equivalent; Cloud splits surfaces 1/2/3 |
| `--raised` `#282b2c` · `#e9ecdf` | `--surface-2` `#262735` · `#ffffff` (closest) | Role analogue |
| `--ink` `#f2f3ea` · `#16241d` | `--text` `#f0eff5` · `#262735` | Role equivalent |
| `--muted` `#bcc1bf` · `#4a6152` | `--text-2` `#b4b4c3` · `#656879` | Role equivalent |
| `--line` `#454b4c` · `#bac8ba` | `--line` white 10% · `#262735` 10% (`color-mix`) | Role equivalent, mechanism differs |
| `--glass` `rgb(27 29 30/83%)` · `rgb(255 253 244/85%)` | `--glass` `#20212c` 78% · `#faf9fc` 72% (`color-mix`) | Role equivalent |
| `--on-accent` `#142417` · `#fffdf6` | `--on-accent` `#1b1a24` · `#faf9fc` | Role equivalent, value differs (accent hex itself is exact, rows 1–2) |
| `--success` `#a8e1ae` · `#23643d` | `--success` `#9acb8f` · `#3e6a45` | Role equivalent |
| `--warning` `#f1cc80` · `#78541c` | `--warn` `#efd98a` · `#775a12` | Role equivalent (name differs) |
| `--danger` `#ffb2ac` · `#9f352f` | `--danger` `#e9a0b0` · `#96364a` | Role equivalent |
| `--data-second` `#9cc9eb` · `#315f84` | `--info` `#a9b6df` · `#4e5480` (closest analogue) | Analogue only, not a data-series token |
| `--font-ui` Manrope stack | `--font-sans` Manrope stack | Family equivalent; Lab self-hosts Latin subsets |
| `--font-data` "Istar Plex Mono" stack | `--font-mono` "IBM Plex Mono" stack | Family equivalent (Lab local face name) |
| `--font-display` Instrument Serif | — (Cloud `--font-display` = `--font-sans`, Manrope) | Same name, different family — (propio del Lab) |
| `--control-min` `44px` | `--control-h` `44px` | Exact value, different name |
| `--graphite-*`, `--paper-*` primitives | — (propio del Lab) | Lab primitives; Cloud inlines hexes in semantic vars |

No 1:1 pair: Lab `--space-*`/`--radius-*`/`--motion-*` vs Cloud `--sp-*`/`--r-*`/`--dur-*` (overlapping values only, e.g. `--radius-panel` 14px = `--r-md`); `--edge`, `--text-display`, `--leading-body`, `--focus-ring*`, `--grid-gap` — (propio del Lab).

## Verificación de un cambio

| Step | How |
|---|---|
| Script syntax | Run `npm run check` in this directory (after `npm install` once). It checks every lab script with `node --check`. |
| Affected route | Open the seven routes at desktop and mobile widths; exercise the interactive states of the route you touched. Visual acceptance requires opening the routes, not only a green syntax check. |
| Themes and accents | Switch `dark`, `light` and `oled`, plus at least one non-default accent in light theme, where accent values change. |
| Keyboard and focus | Tab through the surface, use the skip link and in-surface jumps, and confirm focus lands on the expected heading or control after a route change. |
| Reduced motion and transparency | Check both the system media query and the local Apariencia toggles (the system setting wins and disables its toggle); confirm animation stops but state changes and equivalent controls remain. |
| Navigation failure | If the router changed, reproduce a failed navigation: block or break a module load with another view active and confirm the previous hash and view survive with an announced error; repeat on first load and confirm an error is shown instead of a stale view. |
| Hot paths | If pointer, scroll, spring or slider code changed, measure the interaction with CPU throttling on target-like hardware before calling it done. |

## Surfaces

Interaction script: concrete states to try on each surface. The agent map and
surface cards above decide which source to copy or adapt.

| Surface | Try |
|---|---|
| Presentation | Move the pointer over the opening field or focus an entry to see it respond; reduced motion keeps pointer movement still while retaining instant focus feedback. Review a simulated Cloud latency signal, compare context and choose the next step while an SVG path responds. Open the same simulated service in Cloud using the contextual link; the link resets Cloud filters and survives reload. The Claw product scene uses a readable simulated conversation and responds to hover or keyboard focus. |
| IstarClaw | Choose an agent, start a conversation, inspect context, keep separate unsent drafts while switching views, cancel or simulate a response error, then retry with the original agent without duplicating the message. The conversation list identifies drafts, replies in progress and recoverable errors. A new reply preserves the reading position when scrolled away from the end and offers a keyboard-accessible jump to it. Suggestions append to drafts when they fit within the character limit. Drafts are held in memory until page reload. Header jump buttons scroll to conversations, the active conversation and the composer. |
| IstarCloud | Combine service and status filters, clear them from the result context, inspect services, change density and sample period, and simulate a refresh error. The service table can be scrolled horizontally by touch or by focusing it and using the arrow keys. Alt+/ focuses search while this view is active; the shortcut does not intercept text fields or open dialogs. Header jump buttons scroll to the overview, services table and selected-service detail; the network signal animation pauses while that strip is off screen. |
| Components | Use the editorial index to jump to actions, iconography, typography or the example flow. Explore action hierarchy, feedback states and SVG icons; choose a sample phrase or enter your own and adjust its variable weight, switch views with an interruptible shared indicator, then create a space through a form, review dialog and live table beside a session summary and a density preview that reacts to the slider. The indicator adjusts to wrapped layouts and moves instantly with reduced motion. |
| Motion | Compare soft and agile spring parameters or restore the parameter defaults (the position is retained); retarget the spring mid-flight, reorder items with FLIP and select a simulated signal to see an interruptible transition to its details, sparkline included. A header index jumps to the spring, reorder and continuity chapters. |
| Materials | Compare five surfaces over a wide vector test bench. Switch to liquid for edge refraction, compare it with glass, adjust or reset refraction, border and specular light, and pause the backdrop. The control explains when reduced motion has already stopped it; usage notes distinguish contrast, preferences and fallback. A header index jumps to the scene, surface controls and criteria notes. |
| Creative | Use the gallery index to compare Meridiano, Archivo and Umbral; only the selected direction is mounted. Adjust spatial tension, select or advance an editorial phrase or inspect optical refraction. Umbral keeps pointer and position controls synchronized; with reduced motion, use the controls to reposition the lens. |

## Source map

The lab is an integrated demonstration, not a drop-in component library.
Read the relevant behavior and translate it to the target project's stack:

| Need | Entry point | Boundary to preserve |
|---|---|---|
| Shared themes and preferences | [`tokens.css`](tokens.css), `renderAppearance` in [`app.js`](app.js) | The lab's provisional tokens do not override a live product's contract. |
| Generated field and scroll narrative | `atlasField` and `mountHome` in [`creative.js`](creative.js) | Keep the content usable without GSAP and revert animations on exit or reduced motion. |
| Agent or operational UI | `mountClaw` and `mountCloud` in [`products.js`](products.js), [`products.css`](products.css) | Data and operations are local simulations, not production integrations. |
| Component states and motion patterns | `mountComponents` and `mountMotion` in [`labs.js`](labs.js), [`labs.css`](labs.css) | Preserve focus, interrupted transitions and reduced-motion behavior. |
| Refractive materials and fallback | `mountMaterials` in [`labs.js`](labs.js); `mountThreshold` in [`creative.js`](creative.js) and [`optics.js`](optics.js) | WebGL and SVG refraction have fallbacks; verify contrast, browser support and performance in the target environment. |

## Provisional direction

The presentation now combines a numbered editorial index (informed by the
observed Miranda opening), a framed, responsive generated field as the specimen
(Pangram's object-led presentation), and a product-first narrative (Linear).
These are original compositions, not copied assets or layouts. On small screens
the field moves below the headline and the index becomes a vertical list; the
field still responds to pointer and keyboard focus. Accent selection remains in
Appearance, and reduced motion keeps focus feedback immediate.
The opening now places that generated field on a large accent-colored specimen
with a typographic underlay, followed by an inverted editorial chapter. The
color follows the selected accent rather than establishing a final palette.
This extends the earlier index and field composition, drawing on the observed
scale and specimen-led presentation of Miranda and Pangram and the expressive
product framing seen on Mana, without using their assets or layouts.

The default dark foundation uses neutral matte graphite, with an optional true
black OLED theme and green as an adaptable accent. Light mode remains available;
each product can adjust the balance while retaining legibility and contrast.

| Direction | Visual principle | Result |
|---|---|---|
| Meridiano | A field responds to changes in focus. Mineral neutrals, sparse green and an asymmetric editorial grid. | Adopted provisionally for the presentation. Geometry can carry interaction without changing product density. |
| Archivo | Paper, expressive serif type, editorial sequence and a reveal linked to the next phrase. | Suitable for reading and exhibits. Large display typography requires different spacing in operational views. |
| Umbral | A live optical instrument refracts a generated grid and responds to the pointer. | Useful for comparing material behavior. WebGL adds a platform dependency, so it loads on demand in the lab. |

## Applying the system

- **Required.** Consume semantic color tokens, preserve keyboard access and
  logical focus, label state changes, and provide reduced-motion and
  reduced-transparency behavior. Keep simulated activity explicitly labeled.
- **Recommended.** Keep detail and data on stable surfaces. Use glass for
  actionable floating layers. Use motion to explain focus, selection and
  continuity. Reserve continuous movement for a surface where it contributes
  to the activity and can be paused.
- **Adaptable.** Density, layout, degree of transparency, product accent,
  editorial type treatment and use of 3D.
- **Experimental.** Optical shader, SVG displacement tier and the astral mark.
  The lab provides independent controls and fallback states for evaluation.

`tokens.css` is the shared source for primitive colors, semantic themes,
typographic roles, spacing and motion, except the declared `labs.css` local
tokens and scene exceptions (see Tokens above). Each surface owns its component rules.
The provisional typography is hosted locally: Manrope for interface text,
Instrument Serif for editorial accents and IBM Plex Mono for data. Original
font files and their individual SIL OFL 1.1 notices live in `fonts/`, sourced
from [Google Fonts](https://github.com/google/fonts). Latin WOFF2 subsets are
preferred for ordinary Spanish content. Full TTF faces remain as a local fallback
for other characters, followed by system fonts. Production integrations should
measure their own language coverage and loading costs.
The native module router loads views on demand. GSAP and ScrollTrigger enhance
the presentation's scroll narrative; the view reverts its animations on exit
or when reduced motion is selected. Content remains available if the library
cannot load. The product scenes additionally move the simulated reply into
place and draw a decorative telemetry line as the reader scrolls; neither
animation hides the product link or carries information needed to use it.
The router releases active simulations, listeners and shader
resources when leaving a surface. A React or Tauri
implementation can consume the same CSS variables and translate the patterns
into its component model. The experiment has no production adapters.

Use [IstarFormat's web research index](../../Web/README.md) and the
[existing reference audit](../../Web/AUDITORIA-SITIOS-2026-12-03.md) for evidence
and reuse boundaries. Compare [Motion](https://motion.dev/docs/layout-animations)
for shared layout, [GSAP](https://gsap.com/docs/v3/Plugins/ScrollTrigger/)
for authored scroll timelines, and [Rive](https://rive.app/) for authored state
machines. The lab combines native CSS, SVG, JavaScript, GSAP and a lazy WebGL
shader. Motion and Rive are research candidates, not installed integrations.

If a route fails to load while another view is active, the previous address and
view are kept together and an error message is announced. An initial or mounting
failure displays an error instead of presenting an old view as the new route.
Components, Motion, Materials, Cloud and Claw register cleanup for their external
resources during mounting, as do the home field and the creative variants
(Meridian field, Archivo transition/listener and Umbral renderer). The home
scroll narrative is released through the returned dispose rather than an early
registration, so that GSAP context is not covered by the same guarantee.

The material lens caches at most eight generated displacement maps, generated at
half resolution (the SVG filter stretches the smooth normal field to the full
region), and updates its map when the refractive surface is visible. Slider
changes still generate maps on the main thread, so measure responsiveness on
target devices before using this experiment in production.

## Reference cycle: initial evidence

- **2026-12-07, continuation:** [Miranda](https://www.niccolomiranda.com/)
  presents an editorial grid that stacks into illustrated sections on mobile.
  Archivo adapts the idea of an index as three direct, visibly selected phrase
  controls; its text and styling are original. [Pangram Pangram](https://pangrampangram.com/)
  shows typefaces as the principal content. The lab's existing Manrope weight
  specimen now accepts a custom phrase; it does not reuse foundry assets.
  These are viewport observations, not a claim of identical interactions.
  [Miranda's case study](https://www.awwwards.com/niccolo-miranda-paperfolio-wins-sotm-november-2021.html)
  provides the author's account of its editorial grid.
- **2026-12-07, bounded screenshot review:** Dennis Snellenberg's opening at
  1440 and 390 px places a portrait behind very large cropped white lettering;
  the mobile view retains the portrait and shifts the navigation to a menu.
  The lab adapts only the principle of typographic scale: its existing home
  links now form a numbered editorial index, with readable descriptions and
  keyboard-accessible links, rather than borrowing imagery or layout.
  Analogue's captured opening is a dark collage of product photographs, not
  a single isolated object. Resend's desktop opening combines a large serif
  title with restrained controls; Linear's mobile opening puts the product
  preview beneath the message. These are viewport observations, not audits
  of interactions or full sites.
- Lusion returned HTTP 200 in this run, but both screenshots still showed its
  loading screen after 3.5 seconds. Its visual opening was therefore **not**
  independently assessed in this run; an earlier user-described capture and
  the previous observations below must not be conflated with this result.
  [Communication Arts' interview](https://www.commarts.com/project/36283/lusion)
  is secondary context for Lusion's interaction and loading strategy.

- [Stripe](https://stripe.com/mx): visual inspection of the hero and its next
  section showed a focused call to action followed by large product scenes,
  each associated with a concrete capability. The presentation adapts that
  progression into original IstarClaw and IstarCloud scenes. Inspection did
  not cover every interaction, device size or asset in the Stripe site.
- [Lusion, Synthetic Human](https://lusion.co/projects/synthetic_human/):
  the project describes procedural animation as a way to create character and
  depth. The Istar signal and product scenes use generated SVG and CSS, without
  copying the project. This is an interpretation, not proof of its frontend stack.
- [Lusion home](https://lusion.co/): in a desktop browser, the loaded hero
  showed a large framed 3D scene followed by a generous transition into large
  editorial typography. This is a bounded visual observation, not a complete
  motion or technical audit. Istar keeps its own interface and uses an original
  generated conversation scene rather than reproducing the reference's assets.
- [Atlas Motion](https://atlasmotion.com/), a project presented by Lusion:
  desktop inspection of its opening showed a persistent grid and headline
  over changing full-screen imagery while scrolling. This is an observation of
  the opening only; the implementation, full sequence and device behavior
  were not audited. It suggests a useful distinction for Istar: a stable reading
  layer can orient a changing scene, provided readability and motion preferences
  remain under the reader's control. No imagery or code was reused.
- [Lusion, Max Mara](https://lusion.co/projects/maxmara_bearings_gifts/):
  its case study describes choosing non-real-time lighting for consistency.
  Istar therefore keeps its primary product examples usable without WebGL.
- [Linear filters](https://linear.app/docs/filters): the official documentation
  describes combining filters and updating the list as they change. The Cloud
  simulation adapts that principle with a visible summary, a clear action and
  an explanation when the selected service is filtered out. This comparison is
  based on documentation, not direct inspection of the authenticated app;
  shared URLs and advanced filter groups are not implemented in this example.
- [Raycast](https://www.raycast.com/): a desktop inspection of the opening
  showed a restrained dark surface, prominent product message and a focused
  action; the page explicitly presents keyboard-first operation as a product
  principle. Cloud adapts that principle with a visible, modified-key search
  shortcut. This is a limited opening-page observation, not an audit of the
  Raycast application or its implementation. The shortcut uses a modifier in
  light of [WCAG character-key guidance](https://www.w3.org/WAI/WCAG22/Understanding/character-key-shortcuts.html).

These are initial source-based comparisons, not complete visual or technical
audits of either site. Motion timing, responsive states and additional sites
still require direct observation and documented before/after comparisons.
