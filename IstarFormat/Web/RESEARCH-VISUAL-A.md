---
title: Visual Research A — Ten Web References
description: Evidence-limited observations and transferable interface patterns from ten websites.
---

# Visual Research A — Ten Web References

Use these notes to choose patterns to investigate, not as implementation recipes
or a technology inventory. This is one set of ten references in a larger
40-site study.

## Method and evidence

Another agent inspected the sites in Chromium at a 1000 × 700 viewport on
2026-11-26 and supplied the DOM and interaction observations below. This
document records that report; the author did not independently repeat the
inspection. Site content and implementation can change.

| Evidence | What it supports | What it does not establish |
|---|---|---|
| DOM element or resource observed | The element or resource appeared in the inspected page | Its purpose, visibility in every state, or use on other pages |
| Framework-specific resource path or data | An indication of that framework in the observed page | The complete stack or the implementation of a particular effect |
| Interaction tested | The reported result in that state and viewport | Keyboard, touch, assistive-technology, or cross-browser behavior |
| Text mentioning a technology | The page mentions it | That the page uses it |

Only Vercel had a screenshot in the supplied evidence. Responsive layouts and
motion were not tested in depth. Other interactions were inconclusive except
where explicitly reported. Canvas and video counts are DOM counts, not proof
that every element was visible or animated.

### Additional viewport checks

The supplied follow-up report describes Playwright/Chrome checks on 2026-11-26
at mobile 390 × 844 and desktop 1440 × 900. Temporary desktop screenshot
evidence was recorded under
`C:/Users/Isra/AppData/Local/Temp/opencode/visual-evidence/`; the report does
not identify a screenshot for each site or establish that pages fully loaded.
The mobile results below are isolated observations, not a responsive or motion
audit. The author did not independently repeat these checks.

| Reference | Mobile observation at 390 × 844 |
|---|---|
| Apple iPhone | The mobile menu was opened; a region notice appeared; reported scroll position was 717 px. |
| Lusion | A 3D-looking landing scene was observed after 30 seconds. The menu attempt timed out and reported `scrollY=0`. |
| Bruno Simon | A 3D-looking scene was observed after 30 seconds. A central click did not confirm that the experience started; reported `scrollY=0`. |

The appearance of depth does not identify a rendering engine or prove that
loading completed. The original screenshot limitation above refers to the
initial 1000 × 700 evidence, not these additional temporary captures.

## Observations

### Linear

| Aspect | Observation |
|---|---|
| Reference | [Linear](https://linear.app/) |
| Design and semantics | A demo exposed an accessible “New issue” control. Its detailed appearance and activation result were not established in the supplied evidence. |
| Technology | Static Next.js chunks were observed; this indicates Next.js resources, not the implementation of the demo. |
| Transferable pattern | Give a product demonstration a clearly named, task-specific control. Design an original issue-creation example rather than reproducing Linear's interface. |
| Limit | No conclusive demo interaction or responsive behavior is reported. |

### Lusion

| Aspect | Observation |
|---|---|
| Reference | [Lusion](https://lusion.co/) |
| Design and semantics | Three canvas elements were present. Their visual roles and accessible alternatives were not established. |
| Technology | An `_astro/hoisted` resource is an indication of Astro. Canvas presence alone does not identify a rendering library or a 3D scene. |
| Transferable pattern | Consider separating experimental visual layers from readable content; specify a static fallback before choosing an effect. |
| Limit | No canvas behavior, motion, or interaction was conclusively tested. |

### Stripe

| Aspect | Observation |
|---|---|
| Reference | [Stripe Mexico](https://stripe.com/mx) |
| Design and semantics | Two canvas elements were present. The supplied evidence does not describe their content or semantic role. |
| Technology | `__NEXT_DATA__` and `_next` resources indicate Next.js on the inspected page. They do not identify the canvas implementation. |
| Transferable pattern | Treat decorative rendering as supplementary to a readable product explanation, and keep the explanation usable without the effect. |
| Limit | The canvas elements' visibility and behavior were not established. |

### Apple iPhone

| Aspect | Observation |
|---|---|
| Reference | [Apple iPhone](https://www.apple.com/iphone/) |
| Design and semantics | A gallery exposed tablist semantics and play/replay buttons. Their complete interaction and accessibility behavior was not established. |
| Technology | Scripts named `main.built` and `autofilms` were observed; the framework is unknown. |
| Transferable pattern | For an original media gallery, use clearly labeled navigation and explicit playback controls; verify actual tab and playback behavior during implementation. |
| Limit | Script names do not prove a framework or animation technique. |

### Bruno Simon

| Aspect | Observation |
|---|---|
| Reference | [Bruno Simon](https://bruno-simon.com/) |
| Design and semantics | A canvas element was present; its visual content and interaction were not established by the supplied notes. |
| Technology | Three.js appeared in text. That mention is not proof that the inspected page uses Three.js. |
| Transferable pattern | If an experience uses a canvas as its main surface, provide a separate, navigable route to essential portfolio information. |
| Limit | No rendering engine or interaction is verified. |

### Active Theory

| Aspect | Observation |
|---|---|
| Reference | [Active Theory](https://activetheory.net/) |
| Design and semantics | A canvas, two video elements, and audio controls were present. Their playback behavior and accessibility were not established. |
| Technology | Canvas and video elements identify browser media surfaces, not a particular framework or rendering engine. |
| Transferable pattern | When combining media and sound in an original experience, expose understandable audio controls and keep essential information available without audio. |
| Limit | Media playback and audio-control operation were not conclusively tested. |

### Basement

| Aspect | Observation |
|---|---|
| Reference | [Basement](https://basement.studio/) |
| Design and semantics | The page presented a portfolio and contained two canvas elements. Their specific roles were not established. |
| Technology | Next.js chunks and Turbopack-related resources were observed. These do not identify the canvas rendering library. |
| Transferable pattern | Organize original work as a portfolio that remains understandable independently of decorative surfaces. |
| Limit | No canvas interaction or responsive behavior is verified. |

### Vercel

| Aspect | Observation |
|---|---|
| Reference | [Vercel](https://vercel.com/) |
| Design and semantics | The Products menu was tested and reported `expanded=true`; one canvas element was present. A screenshot was captured, but its visual details were not supplied here. |
| Technology | `_next` and Turbopack-related resources indicate Next.js-related tooling on the inspected page. |
| Transferable pattern | Use an explicit expanded state for a product-navigation control and test both its state and the content it reveals. |
| Limit | The reported state alone does not prove keyboard support, focus management, or behavior at other widths. |

### Raycast

| Aspect | Observation |
|---|---|
| Reference | [Raycast](https://www.raycast.com/) |
| Design and semantics | A platform-oriented call to action and one canvas element were present. Their detailed layout and the canvas role were not supplied. |
| Technology | Next.js chunks were observed; the rendering technology behind the canvas is unknown. |
| Transferable pattern | Make the intended platform clear in an original call to action, and provide an appropriate alternative for visitors on other platforms. |
| Limit | CTA navigation and platform detection were not conclusively tested. |

### Darkroom

| Aspect | Observation |
|---|---|
| Reference | [Darkroom](https://darkroom.engineering/) |
| Design and semantics | Seven video elements were present. Their visibility, playback, and individual purposes were not established. |
| Technology | A script path containing `/_v/` was observed. A mention of Lenis is not evidence that the inspected page uses Lenis. |
| Transferable pattern | For a media-led portfolio, provide concise text for each original project and manage media so the page remains usable when video is unavailable. |
| Limit | Neither video behavior nor a scrolling library was verified. |

## Applying the research

1. Select a content or interaction problem before selecting a visual effect.
2. Prototype an original composition, copy, and assets; do not copy these
   sites' branding, assets, or screenshots.
3. Verify semantic controls, keyboard operation, reduced-motion behavior,
   media fallbacks, and responsive layouts in the target implementation.
4. Choose frameworks and rendering libraries from the target project's needs
   and current documentation, not from visual resemblance or resource names.
