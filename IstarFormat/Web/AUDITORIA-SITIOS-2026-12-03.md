---
title: IstarFormat — Public Website Technical Research
description: Bounded HTML, CSS and JavaScript inspection of the indexed design references.
date: 2026-12-03
---

# Website technical research — 2026-12-03

## Scope and evidence

The central index contains 40 references: 20 product/studio sites, 8 gallery or template sources, and 12 component/motion sources. These are different kinds of reference. See [local inventory](LOCAL-RESOURCES.md).

Anonymous HTTP requests fetched each indexed URL after checking its robots.txt. Samples are bounded to initial HTML (1.8 MB maximum) plus up to two same-host stylesheets and two same-host scripts (600 kB per file). Redirected cross-host assets, embedded assets, dynamic requests, other pages, fonts, images, and private/authenticated content were not collected. Queries were removed from asset URLs. A failed or inaccessible resource is recorded, not bypassed. One response can be HTTP 200 without being HTML.

The downloaded samples and machine-readable `results.json` are in the accompanying local `istar-site-samples` directory in the Codex visualization workspace, not distributed as a reusable asset library. The samples may be truncated and are retained for research, not a license to republish or reuse. The report only recognizes literal signatures and CSS syntax. An HTML marker can be part of embedded content, a link, or an unused bundle; absence is not proof that a technology is absent. This does not prove server architecture, visual presentation, executed motion, responsive behavior, performance, accessibility, or full stack.

## Site-by-site observations

| Reference | Response and sample | HTML signals | Downloaded CSS/JS | CSS clues from sampled stylesheets |
|---|---|---|---|---|
| [Linear](https://linear.app/) | 200 / 1,266,793 B | nextjs | 0 CSS / 0 JS | none detected in sample |
| [Lusion](https://lusion.co/) | 200 / 59,758 B | none detected | 1 CSS / 1 JS | media queries 228, custom properties 53, keyframes 2, font-face 6 |
| [Stripe](https://stripe.com/) | 200 / 768,027 B | nextjs | 0 CSS / 0 JS | none detected in sample |
| [Apple](https://www.apple.com/) | 200 / 253,314 B | none detected | 2 CSS / 2 JS | media queries 174, custom properties 296, keyframes 17, font-face 18 |
| [Bruno Simon](https://bruno-simon.com/) | 200 / 58,883 B | threejs | 1 CSS / 1 JS | media queries 46, custom properties 12, keyframes 1, font-face 3 |
| [Active Theory](https://activetheory.net/) | 200 / 11,445 B | none detected | 0 CSS / 0 JS | none detected in sample |
| [Basement](https://basement.studio/) | 200 / 256,453 B | nextjs, gsap | 2 CSS / 2 JS | media queries 21, custom properties 241, keyframes 13, font-face 15, reduced-motion 2 |
| [Vercel](https://vercel.com/) | 200 / 603,348 B | nextjs | 2 CSS / 2 JS | media queries 246, custom properties 2177, keyframes 27, font-face 13, reduced-motion 21 |
| [Raycast](https://www.raycast.com/) | 200 / 351,477 B | nextjs, framer | 2 CSS / 2 JS | media queries 206, custom properties 112, keyframes 23, font-face 14 |
| [Darkroom](https://darkroom.engineering/) | 200 / 162,441 B | framer, gsap | 0 CSS / 2 JS | none detected in sample |
| [Dennis Snellenberg](https://dennissnellenberg.com/) | 200 / 39,394 B | gsap | 2 CSS / 2 JS | none detected in sample |
| [Dogstudio](https://dogstudio.co/) | 200 / 58,237 B | none detected | 2 CSS / 2 JS | media queries 648, custom properties 93, keyframes 28, font-face 11 |
| [Attio](https://attio.com/) | 200 / 1,079,358 B | nextjs | 2 CSS / 2 JS | custom properties 162, font-face 19 |
| [Resend](https://resend.com/) | 200 / 662,419 B | nextjs, astro, react | 2 CSS / 2 JS | media queries 121, custom properties 2553, keyframes 26, font-face 8, reduced-motion 6 |
| [Locomotive](https://locomotive.ca/) | 200 / 71,791 B | none detected | 1 CSS / 2 JS | media queries 339, custom properties 286, keyframes 9, font-face 3, reduced-motion 5 |
| [Figma](https://www.figma.com/) | 200 / 1,800,000 B; truncated | nextjs | 1 CSS / 2 JS | custom properties 2, font-face 4 |
| [Rive](https://rive.app/) | 200 / 817,515 B | framer | 0 CSS / 0 JS | none detected in sample |
| [Instrument](https://www.instrument.com/) | 200 / 1,800,000 B; truncated | nuxt | 2 CSS / 0 JS | media queries 193, custom properties 472, keyframes 2, font-face 5 |
| [Cosmos](https://www.cosmos.so/) | 200 / 401,159 B | nextjs | 2 CSS / 2 JS | media queries 32, custom properties 1249, keyframes 22, font-face 11, reduced-motion 5 |
| [Framer](https://www.framer.com/) | 200 / 1,800,000 B; truncated | framer | 0 CSS / 0 JS | none detected in sample |
| [Awwwards — recent websites](https://www.awwwards.com/websites/) | 200 / 610,676 B | framer, gsap, threejs | 0 CSS / 0 JS | none detected in sample |
| [Recent](https://recent.design/) | 200 / 361,586 B | none detected | 1 CSS / 0 JS | media queries 110, custom properties 31, keyframes 9, font-face 2, reduced-motion 8 |
| [Mobbin](https://mobbin.com/) | 200 / 1,066,576 B | nextjs | 2 CSS / 2 JS | media queries 52, custom properties 736, keyframes 30, font-face 2, reduced-motion 14 |
| [Land-book](https://land-book.com/) | 200 / 346,461 B | webflow | 2 CSS / 2 JS | media queries 162, custom properties 1242, keyframes 62, reduced-motion 39 |
| [Lapa Ninja](https://www.lapa.ninja/) | 200 / 444,196 B | nextjs, webflow | 2 CSS / 2 JS | media queries 27, custom properties 615, keyframes 3, font-face 11, reduced-motion 1 |
| [Vercel Templates](https://vercel.com/templates) | 200 / 0 B | none detected | 0 CSS / 0 JS | none detected in sample |
| [Framer Marketplace](https://www.framer.com/marketplace/) | 200 / 383,280 B | nextjs, framer | 2 CSS / 2 JS | media queries 140, custom properties 349, keyframes 11, font-face 9, reduced-motion 2 |
| [Webflow](https://webflow.com/) | 200 / 553,488 B | webflow, gsap, threejs | 0 CSS / 0 JS | none detected in sample |
| [21st](https://21st.dev/) | 200 / 407,939 B | nextjs | 2 CSS / 2 JS | media queries 101, custom properties 1695, font-face 5, reduced-motion 2 |
| [React Bits](https://www.reactbits.dev/) | 200 / 15,271 B | none detected | 1 CSS / 2 JS | media queries 143, custom properties 531, keyframes 40, font-face 4, reduced-motion 33 |
| [Aceternity UI](https://ui.aceternity.com/) | 200 / 377,579 B | framer, react | 2 CSS / 1 JS | media queries 15, custom properties 2377 |
| [Magic UI](https://magicui.design/) | 200 / 1,105,247 B | nextjs | 0 CSS / 0 JS | none detected in sample |
| [Codrops](https://tympanus.net/codrops/) | 200 / 148,919 B | gsap, threejs | 2 CSS / 2 JS | media queries 16, custom properties 281, keyframes 4, font-face 1 |
| [shadcn/ui](https://ui.shadcn.com/) | 200 / 719,514 B | nextjs | 2 CSS / 2 JS | media queries 86, custom properties 1393, font-face 31, reduced-motion 6 |
| [Motion](https://motion.dev/) | 200 / 246,788 B | react, gsap | 2 CSS / 0 JS | media queries 36, custom properties 357, keyframes 5, font-face 1, reduced-motion 5 |
| [Skiper UI](https://skiper-ui.com/) | 200 / 163,318 B | nextjs | 0 CSS / 0 JS | none detected in sample |
| [Motion Primitives](https://motion-primitives.com/) | 200 / 70,879 B | nextjs | 2 CSS / 2 JS | media queries 16, custom properties 743, keyframes 6, font-face 9 |
| [Animate UI](https://animate-ui.com/) | 200 / 118,939 B | nextjs | 2 CSS / 2 JS | media queries 53, custom properties 944, keyframes 16, font-face 7, reduced-motion 3 |
| [Uiverse](https://uiverse.io/) | 200 / 286,464 B | framer, gsap | 2 CSS / 0 JS | media queries 2, custom properties 43, keyframes 26 |
| [Tailwind Plus](https://tailwindcss.com/plus) | 200 / 21,256 B | none detected | 1 CSS / 1 JS | media queries 263, custom properties 403, keyframes 1, font-face 8 |

## Resource provenance

Each sample records source URL, HTTP status, byte count and SHA-256 in `results.json`; page files and resources have matching names in the per-site folder. CSS counts above count syntax occurrences in the sample, not unique design tokens or actual browser behavior. Files capped at 600 kB can be incomplete. No attempt was made to reconstruct or run downloaded sites.

## Initial rendered desktop observations

Chrome headless captured the first viewport at 1440 × 1000 with a six-second
virtual-time budget. These are single captures, not interaction or mobile audits.

- [Linear](https://linear.app/): the captured landing view used a dark neutral
  background, restrained navigation, large left-aligned headline and a prominent
  product interface preview. This supports a product-led direction with strong
  text hierarchy; it does not establish how the application itself behaves.
- [Raycast](https://www.raycast.com/): the captured view combined a dark base,
  centered headline and download action with a large red graphic. It illustrates
  a more expressive marketing direction with a strong focal point.
- [Lusion](https://lusion.co/): the capture remained on a loading screen; it is
  insufficient evidence to judge the finished visual or its interactions.

The owner selected a project-dependent mixture of the Linear and Raycast
directions, rather than one fixed visual style for every project.

## Rendered sampling — desktop and mobile

On 2026-12-03 an anonymous Chromium/Playwright session visited all 40 indexed URLs at 1440 × 900 and 390 × 844 with `prefers-reduced-motion: reduce`. Navigation waited for DOM content and then 2.2 seconds; each site had its own clean browser context. The browser saved a screenshot and computed styles for visible-positioned headings and controls when possible. HTTP 200 and a DOM match do not establish that a page finished loading or that an element was unobscured. No forms were submitted and no interaction, scroll, ordinary-motion comparison, contrast, accessibility, or performance audit was performed.

Each size below is the first detected H1/H2 in the viewport, not necessarily the hero: menus, dialogs, offscreen overlays and loading screens can affect selection. A dash means unavailable. Font names are computed CSS stacks, not proof the font actually loaded. Blocked 403 pages are explicitly marked and not treated as the target design. Screenshots and raw computed data remain in the local visualization workspace under `render-products/` and `render-audit/`.

| Reference | Desktop / mobile HTTP | First detected heading size desktop / mobile | Desktop font stack, abbreviated | Notes |
|---|---|---|---|---|
| [Linear](https://linear.app/) | 200 / 200 | 64px / 38px | "Inter Variable", "SF Pro Display", -apple-system, BlinkMacSystemFont, "Seg | snapshot only |
| [Lusion](https://lusion.co/) | 200 / 200 | 36px / 23.4px | Aeonik | desktop loading state observed |
| [Stripe](https://stripe.com/) | 200 / 200 | 44px / 34px | sohne-var, "SF Pro Display", sans-serif | snapshot only |
| [Apple](https://www.apple.com/) | 200 / 200 | 34px / 34px | "SF Pro Text", "SF Pro Icons", "Helvetica Neue", Helvetica, Arial, sans-ser | snapshot only |
| [Bruno Simon](https://bruno-simon.com/) | 200 / 200 | — / — | — | desktop loading state observed |
| [Active Theory](https://activetheory.net/) | 200 / 200 | 18px / 18px | nbarchitekt, Helvetica, Arial, sans-serif | snapshot only |
| [Basement](https://basement.studio/) | 200 / 200 | — / 46px | — | snapshot only |
| [Vercel](https://vercel.com/) | 200 / 200 | 64px / 48px | GeistSans, "GeistSans Fallback" | snapshot only |
| [Raycast](https://www.raycast.com/) | 200 / 200 | 64px / 36px | Inter, "Inter Fallback", sans-serif | snapshot only |
| [Darkroom](https://darkroom.engineering/) | 200 / 200 | 200px / 104px | "AS Therma", Arial, sans-serif | snapshot only |
| [Dennis Snellenberg](https://dennissnellenberg.com/) | 200 / 200 | 54px / 39px | "Dennis Sans", sans-serif | snapshot only |
| [Dogstudio](https://dogstudio.co/) | 200 / 200 | — / — | — | snapshot only |
| [Attio](https://attio.com/) | 200 / 200 | 64px / 40px | interDisplay, "interDisplay Fallback" | cookie overlay observed |
| [Resend](https://resend.com/) | 200 / 200 | 96px / 64px | domaine, ui-sans-serif, system-ui, sans-serif, "Apple Color Emoji", "Segoe  | navigation/capture error |
| [Locomotive](https://locomotive.ca/) | 200 / 200 | 70px / 36px | LocomotiveNew, -apple-system, BlinkMacSystemFont, "avenir next", avenir, "s | snapshot only |
| [Figma](https://www.figma.com/) | 200 / 200 | 72px / 44px | figmaSans, "figmaSans Fallback", "SF Pro Display", system-ui, helvetica, sa | navigation/capture error |
| [Rive](https://rive.app/) | 200 / 200 | 48px / 32px | Orbitron, "Orbitron Placeholder", sans-serif | snapshot only |
| [Instrument](https://www.instrument.com/) | 200 / 200 | — / 12px | — | cookie overlay observed |
| [Cosmos](https://www.cosmos.so/) | 200 / 200 | 72px / 32px | cosmosOracle, "cosmosOracle Fallback" | snapshot only |
| [Framer](https://www.framer.com/) | 200 / 200 | 54px / 36px | "GT Walsheim Medium", "GT Walsheim Medium Placeholder", sans-serif | snapshot only |
| [Awwwards — recent websites](https://www.awwwards.com/websites/) | 200 / 200 | 14px / 14px | "Inter Tight" | snapshot only |
| [Recent](https://recent.design/) | 200 / 200 | 13px / 16px | Inter, ui-sans-serif, system-ui, sans-serif | snapshot only |
| [Mobbin](https://mobbin.com/) | 200 / 200 | 80px / 36.8421px | saans, "saans Fallback" | cookie overlay observed |
| [Land-book](https://land-book.com/) | 403 / 403 | 40px / 40px | system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetic | blocked response |
| [Lapa Ninja](https://www.lapa.ninja/) | 403 / 403 | 60px / 36px | -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, "Hel | blocked response |
| [Vercel Templates](https://vercel.com/templates) | 200 / 200 | 48px / 40px | GeistSans, "GeistSans Fallback" | snapshot only |
| [Framer Marketplace](https://www.framer.com/marketplace/) | 200 / 200 | 30px / 30px | walsheim, "walsheim Fallback" | snapshot only |
| [Webflow](https://webflow.com/) | 200 / 200 | 80px / 46.25px | "WF Visual Sans Variable", Arial, sans-serif | snapshot only |
| [21st](https://21st.dev/) | 200 / 200 | 84.96px / 40px | Inter, "Inter Fallback", system-ui, sans-serif | snapshot only |
| [React Bits](https://www.reactbits.dev/) | 200 / 200 | 41.76px / 28.86px | Geist, sans-serif | snapshot only |
| [Aceternity UI](https://ui.aceternity.com/) | 200 / 200 | 48px / 30px | __Local_x2wexs, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", R | snapshot only |
| [Magic UI](https://magicui.design/) | 200 / 200 | 18px / 48px | Geist, sans-serif | snapshot only |
| [Codrops](https://tympanus.net/codrops/) | 403 / 403 | 22px / 22px | InterVariable, Inter, system-ui, -apple-system, "Segoe UI", sans-serif | blocked response |
| [shadcn/ui](https://ui.shadcn.com/) | 200 / 200 | 48px / 30px | Geist, "Geist Fallback" | snapshot only |
| [Motion](https://motion.dev/) | 200 / 200 | 34.56px / 30.03px | "TASA Orbiter", sans-serif | snapshot only |
| [Skiper UI](https://skiper-ui.com/) | 200 / 200 | 18px / 18px | Inter, sans-serif | snapshot only |
| [Motion Primitives](https://motion-primitives.com/) | 200 / 200 | 36px / 36px | Inter, "Inter Fallback" | snapshot only |
| [Animate UI](https://animate-ui.com/) | 200 / 200 | 60px / 36px | Outfit, "Outfit Fallback" | snapshot only |
| [Uiverse](https://uiverse.io/) | 403 / 403 | 60px / 36px | -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, "Hel | blocked response |
| [Tailwind Plus](https://tailwindcss.com/plus) | 200 / 200 | 16px / 16px | InterVariable, system-ui, sans-serif | snapshot only |

### Patterns seen directly in selected captures

| Reference | Observation | Transferable idea, not a copy |
|---|---|---|
| [Attio](https://attio.com/) | Light centered hero, muted supporting copy, product preview; mobile stacks input and action. A cookie notice obscures part of the example. | Pair a single product promise with a real interface preview; adapt the primary action to narrow screens. |
| [Stripe](https://stripe.com/) | Left-aligned text and actions coexist with a large, colorful visual and a customer-logo strip. | Use an expressive visual as a secondary layer while keeping navigation and actions legible. |
| [Vercel](https://vercel.com/) | Light neutral canvas, large empty areas and a three-part hero organized around text, geometric brand mark and supporting copy. | Let spacing, alignment and typography carry visual identity without requiring decorative effects. |
| [Raycast](https://www.raycast.com/) | Dark background and red focal graphic frame a centered call to action. | Reserve a strong visual treatment for a persuasive surface when it serves the brief. |
| [Resend](https://resend.com/) | The mobile capture uses a dark canvas, large serif headline, short explanation and full-width primary action. Desktop capture failed. | Contrast display and body typography while retaining a straightforward mobile action. |
| [Darkroom](https://darkroom.engineering/) | The mobile capture uses a black/red palette, oversized condensed display type and monospaced supporting copy. | An editorial identity can deliberately use extreme type contrast; assess legibility and contrast in context before reuse. |
| [Instrument](https://www.instrument.com/) | Oversized wordmark and photographic case imagery dominate the desktop viewport; a cookie notice covers part of the image. | Portfolio surfaces may let work imagery lead, while functional UI needs a different hierarchy. |
| [Mobbin](https://mobbin.com/) | White page with large centered display copy and a product preview; cookie controls cover part of the viewport. | Use product evidence below a concise headline, avoiding reliance on placeholder visuals. |
| [21st](https://21st.dev/) | Centered display text above a simulated product interface, with a soft blue background and blue primary action. | Combine a simple content hierarchy with a distinctive background only when contrast remains adequate. |
| [shadcn/ui](https://ui.shadcn.com/) | Neutral landing view demonstrates multiple interface components below a centered introduction. | A design-system showcase can demonstrate real component states alongside its principles. |
| [React Bits](https://www.reactbits.dev/) | Mobile view stacks large buttons and a contained visual example below concise copy. | Present motion components with a mobile-friendly description and controls; a still capture does not prove motion behavior. |

### Tools and agent integration

The 20 local skills are indexed in [Archive/IstarFormat-Skills-frozen-2026/README.md](../../Archive/IstarFormat-Skills-frozen-2026/README.md) (archived 2026-12-09; the live curated set is [Skills/README.md](../../Skills/README.md)). For this investigation, the existing frontend design and research skills guided inspection; the bundled local Playwright library was used directly with Chrome, not through a Playwright MCP server. In this session Firecrawl, Context7 and web search tools are discoverable; Figma MCP, shadcn MCP and Playwright MCP were not exposed as session tools. A local library, an installed skill and an MCP connection are separate capabilities.

[Figma MCP](https://developers.figma.com/docs/figma-mcp-server/) can provide structured variables, layout and component context when the host and account support it; [shadcn MCP](https://ui.shadcn.com/docs/mcp) can inspect compatible registries; [Playwright accessibility guidance](https://playwright.dev/docs/accessibility-testing) explains why automated scanning must be supplemented by manual review. These are optional routes, not dependencies introduced by this audit.

### Owner direction

The owner wants equal priority for product interfaces/dashboards and landing or presentation sites. Use separate pattern sets for each purpose, while allowing a project-dependent mix of restrained and expressive styles. Green versus lavender remains undecided pending a side-by-side Istar example.

## Liquid glass and further creative references — research update

Owner direction: the experience and dynamism come first; liquid glass is a
preferred material. The effect, motion, 3D and scale should adapt to the
product, with strong emphasis where it fits the composition. A consistent Istar
identity should be recognizable across applications and websites. Star imagery
is welcome. This is design direction, not an implemented or tested system.

| Study | Technical approach | Evidence and limitations |
|---|---|---|
| [Nordify demo](https://studies.nordify.io/study/001-liquid-glass/) · [source](https://github.com/nordify/css-liquid-glass) | CSS backdrop with SVG displacement on the live page | Chrome screenshot inspected. Repository reports full refraction in Chromium and frosted fallback in Safari/Firefox; code MIT, bundled fonts separately licensed. No cross-browser test was run here. |
| [Liquid Glass playground](https://liquidglass.archisvaze.com/) · [source](https://github.com/archisvaze/liquid-glass) | Adjustable SVG or WebGL implementations | Chrome screenshot inspected. Repository documents different support for the two renderers; code MIT, example background photos have separate terms. No benchmark or cross-browser test was performed. |
| [Liquid Glass UI](https://liquidglass.onemorethink.dev/) · [source](https://github.com/bilalgursen/liquid-glass) | React controls and WebGL2 | Chrome screenshot inspected. Repository describes React/Tailwind integration and includes agent guidance; evaluate dependencies, performance and terms in the actual target before use. |
| [CSS/SVG scene-copy example](https://github.com/dpawlikowski/liquid-glass) | Displaced copy of a matching background plus backdrop blur | Repository documents MIT, reduced-motion handling, and an opaque fallback. The copy needs to match the actual background; the live demo could not be opened in the web research tool. |

The screenshots above capture one static desktop state, not actual gesture
behavior, compatibility, visual quality in dark mode or performance. A browser's
support for blur does not prove support for SVG filters applied to the live
backdrop. Choose and benchmark the effect in the target; keep text and controls
readable over changing backgrounds, and provide reduced-motion and reduced-
transparency alternatives. See [MDN backdrop-filter](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/backdrop-filter),
[MDN reduced transparency](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-transparency)
and [W3C contrast guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html).

Additional owner-selected references: [Igloo](https://igloo.inc/),
[Immersive Garden](https://immersive-g.com/), [Niccolò Miranda](https://www.niccolomiranda.com/),
[Obys](https://obys.agency/), [Studio Dumbar](https://studiodumbar.com/),
[Pangram Pangram](https://pangrampangram.com/), [MANA](https://manayerbamate.com/),
[Mat Voyce](https://matvoyce.tv/) and [Lando Norris](https://landonorris.com/),
alongside the previously indexed references. Site descriptions and owner
preferences motivate further study; they do not establish the implementation,
working interactions, licenses for assets, or accessibility of those sites.
In particular, Igloo returned no readable text in the web extraction; it still
requires visual inspection. Do not copy branding, artwork or source without rights.

## Istar Design Lab follow-up — 2026-12-04

Revisited six public homepages in Chrome at 1280 × 800 in ordinary and
reduced-motion modes. The short probe checked visible heading styles, canvas
elements and browser animations after navigation, pointer movement and a scroll
attempt. Reviewed the screenshots of Attio, Nordify, Lusion and Igloo. Browser
animation counts exclude much of what runs in shaders or application loops.

| Reference | Observed in this pass | Transfer to Istar |
|---|---|---|
| [Attio](https://attio.com/) | The product preview and a floating workflow window occupy distinct planes. At the sampled scroll position, the normal session reported 83 browser animations and the reduced session reported 0. | Keep the product preview legible and give the reduced version the same content and available actions. |
| [Linear](https://linear.app/) | Both probes reported no canvas and an Inter Variable heading stack. The reduced session had browser animations present, and the ordinary scroll sample stayed at zero. | Study hierarchy and density directly. Treat a timed DOM sample as insufficient evidence for reduced-motion behavior. |
| [Raycast](https://www.raycast.com/) | A canvas was present in the normal sample, with none in the reduced sample. Timing and viewport can affect element counts. | Keep the landing treatment separate from the software interaction model. |
| [Nordify](https://studies.nordify.io/study/001-liquid-glass/) | Both sessions reached 520 px of scroll. Through the floating lens, the sampled backdrop lost detail and changed around the rim. | Judge a material against changing contrast and geometry. Separate the refractive layer from text and controls. |
| [Lusion](https://lusion.co/) | The DOM contained three canvases, but the screen remained on a loading counter in the bounded sample. | Use the already collected references as direction only. Do not claim the scene or its shaders were independently verified. |
| [Igloo](https://www.igloo.inc/) | The document responded 200. The screenshot showed a loader and the brief scroll probe stayed at zero. | Keep the visual and interaction assessment open. |

The [Istar Design Lab](../Proyectos-Web-de-Ejemplo/Istar-Design-Lab/README.md)
uses three original experiments and separate surfaces for product work, motion
and materials. The first-load capture in Chrome fetched about 37 kB over
loopback with an empty cache. The product, lab and shader modules were absent
from that capture. This measurement describes the local payload and does not
predict frame rate on a particular device. Further audit work includes
shader-heavy sites that stopped at loaders, longer task runs and physical
devices.

## Application to the Istar identity draft

| Evidence | Decision in the draft |
|---|---|
| IstarClaw desktop uses Tauri, React, Vite and Lucide React. Its chat is a focused workspace. | The assistant keeps the conversation and composer in focus. Motion follows the product selector, keyboard focus and message delivery. |
| The IstarCloud portal and panel consume shared web tokens, with sage accents, floating glass and tabular metrics. | The activity view keeps a quiet surface and uses motion to preserve the relationship between successive series and the selected point. |
| The repository includes dependency-free cloud and presentation examples, Vite and Astro starters, and a React/Motion component reference. | The identity draft follows the dependency-free path. It runs as a local file, with a native keyboard control and reduced-motion support. |
| The external audit found different frameworks and several incomplete canvas captures. | The landing uses a small SVG scene with progressive motion. The choice does not depend on inferring a studio's full stack from its public bundles. |
| [Motion](https://motion.dev/docs/layout-animations), [GSAP](https://gsap.com/docs/v3/Plugins/ScrollTrigger/) and [Rive](https://rive.app/) cover different needs. | The draft uses native CSS, SVG and JavaScript. A product can choose Motion for React layout, GSAP for scroll timelines or Rive for an authored interactive asset if those needs arise. |

See the [running draft](../Proyectos-Web-de-Ejemplo/Istar-Identity-Draft/index.html)
and the [examples index](../Proyectos-Web-de-Ejemplo/README.md).

## Interpretation for IstarFormat

- Separate inspiration for operating interfaces, marketing, editorial sites, immersive experiences, and component catalogs; each has different design goals.

- Strong evidence of implementation requires inspecting loaded resources and computed styles in a real browser, testing interaction and reduced motion, and checking responsive widths. These bounded fetches are an inventory and lead generator.

- Learn transferable patterns such as hierarchy, layout, interaction and state; do not copy branding, assets, text or proprietary source into a product without appropriate rights.

- Review the current product brief and stack first. Existing local source and documented constraints remain more reliable than guessing a stack from minified frontend output.

## Frontend design for AI agents — current primary sources

| Capability | Evidence and applicable decision |
|---|---|
| Design context | [Figma MCP](https://developers.figma.com/docs/figma-mcp-server/mcp-vs-agent/) supplies selected frames, layout, variables, and component context; the agent still adapts and writes code. Optional integration: verify host access and permissions before relying on it. |
| Component discovery | [shadcn/ui MCP](https://ui.shadcn.com/docs/mcp) exposes registry discovery to compatible agents. Registry content is external input: inspect source, dependencies, licensing, and the target project's actual stack before adoption. |
| Browser feedback | [Playwright snapshots](https://playwright.dev/mcp/snapshots) expose an accessibility tree and ephemeral element references; use fresh snapshots after page changes and screenshots when assessing visual design. Host availability is not assumed. |
| Accessibility | [Playwright accessibility testing](https://playwright.dev/docs/accessibility-testing) supports automated checks; combine them with keyboard, human, and assistive-technology review. A successful scan is not a conformance certification. |
| Motion | [Motion AI Kit](https://motion.dev/docs/ai-kit) offers an official skill and MCP; documentation search and premium features have different access terms. Verify availability, runtime cost, reduced-motion support, and actual need before adding any dependency. |

Suggested agent workflow: identify the surface and intended user; read the project's
identity and constraints; gather visual or structured design context; inspect
the local component system and primary API documentation; implement in the
existing stack; inspect rendered desktop and mobile states; test keyboard,
reduced motion, and important workflows; report evidence and remaining gaps.
This is a recommendation for discussion, not a new mandatory project contract.

## Limits and next work

- Individual browser-based visual inspection, computed styles and interaction testing for all references remain outstanding.

- Client-side bundles do not reveal backend services, source architecture, build configuration or deployment with certainty. Some sites use external CDNs or JavaScript rendering that this sample omits.

- The index contains 40 entries rather than a distinct 50-item list. Further reference URLs appear in the four research notes, but their links include subpages and sources; they must not be silently counted as ten more sites.

- Compare the IstarCloud green and documented lavender as rendered alternatives before deciding on identity; this task does not decide the palette.
