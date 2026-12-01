---
title: Visual Research B
description: Evidence-limited visual references and original design prompts for ten websites.
---

# Visual Research B

Use these references to identify patterns worth exploring, not as specifications
to reproduce. Observations below are supplied research notes, not a fresh
independent inspection for this document. Sites and their resources can change.

## Method and limits

The supplied research used headless Microsoft Edge at 1440 × 900, inspected
page DOM and resources, and made a limited mobile-width check at 390 pixels.
Several screenshots did not show the main content; Figma's screenshot was
white. DOM and resource observations are therefore not proof of what a visitor
saw or of runtime behavior. Mobile coverage was limited, not a responsive
audit. Interactions were not verified in that first analysis: do not infer
that they are broken.
Counts describe only the sampled DOM, not the full site or every session.
No inspection date, screenshot archive, resource URLs, or exact mobile height
was provided for that first analysis.

### Additional Playwright check

Supplied follow-up notes report a Playwright/Chrome check on 2026-11-26 at
1440 × 900 desktop and 390 × 844 mobile. The `networkidle` wait timed out;
these observations do not establish that any page fully loaded. Temporary
evidence was saved under
`C:/Users/Isra/AppData/Local/Temp/opencode/visual-evidence/`; it is local and
may not persist. The notes do not provide individual screenshot filenames.

- **Figma:** the page loaded in Spanish. Desktop and mobile screenshots were
  captured before and after scrolling; a cookie notice covered part of the
  mobile view. This is separate from the white screenshot in the first analysis.
- **Attio and Rive:** the mobile pages were scrolled 717 pixels and their
  mobile menus opened. The notes do not establish that menu links or other
  interactions were tested.

The follow-up does not remove the limits of the first analysis or verify the
other sites' interactions, canvas execution, or video playback.

## References

| Site and source | Evidence and analysis | Original direction to explore |
|---|---|---|
| [Dennis Snellenberg](https://dennissnellenberg.com/) | Resources included GSAP 3.9.1 and ScrollTrigger. Their presence does not establish which effects ran or how they were configured. | Build a typographic project index with restrained, optional scroll-linked transitions and an equally usable static state. |
| [Dogstudio](https://dogstudio.co/) | The inspected structure included cases and a sound toggle. The toggle's behavior and audio playback were not tested. | Organize a portfolio around editorial case summaries; if sound is appropriate, offer an explicit, clearly labeled opt-in. |
| [Attio](https://attio.com/) | Resources indicated Next.js and Turbopack; the DOM sample contained two canvas elements. This does not identify what the canvases render. The follow-up recorded a 717-pixel mobile scroll and an opened mobile menu. | Pair a concise product narrative with an original data-relationship diagram that has a text alternative. |
| [Resend](https://resend.com/) | Resources indicated Next.js; language tabs were present. Switching tabs was not verified. | Present an original integration example with accessible language selectors and independently readable code samples. |
| [Locomotive](https://locomotive.ca/) | The sample contained two canvas elements and text linking to Locomotive Scroll. A link is not evidence that the site uses that library. | Explore an editorial project grid with a separate, optional visual layer; keep navigation and content available without canvas. |
| [Figma](https://www.figma.com/) | Resource paths included `_netlify` and `_next`; carousel structures were noted. The first screenshot was white. In the follow-up the page loaded in Spanish, with a cookie notice obscuring part of the mobile view. Resource paths alone do not establish hosting or a complete stack. | Prototype a manually navigable collection of original feature stories with clear position labels; do not assume autoplay. |
| [Rive](https://rive.app/) | The generator metadata identified Framer. The sampled DOM contained 32 canvas elements and 10 videos; execution and playback were not checked. The follow-up recorded a 717-pixel mobile scroll and an opened mobile menu. | Create an original interactive illustration with a static fallback and a user-controlled motion option. |
| [Instrument](https://www.instrument.com/) | The research noted a filter and pause controls. Their operation and the media they affect were not verified. | Design a case-study index with explicit filter state and a pause control for any motion introduced in the new design. |
| [Cosmos](https://www.cosmos.so/) | Resources indicated Next.js; Show, Blur, and Hide modes were present. The effects and persistence of these controls were not tested. | Explore a visual collection with explicit content-visibility preferences, understandable labels, and a usable text view. |
| [Framer](https://www.framer.com/) | Generator metadata identified Framer. This alone does not establish the implementation of individual animations or components. | Explain a creative workflow through an original sequence of small, annotated examples rather than reproducing the site's composition. |

## Reuse and verification

- These links are references, not grants of rights. Do not copy logos,
  trademarks, screenshots, illustrations, text, code, or other assets into a
  new project without permission or an applicable license.
- Check each asset's provenance and current license or terms before reuse;
  a public page or downloadable resource is not automatically reusable.
- Before implementation, inspect the current site and verify the particular
  interaction, responsive behavior, accessibility, and library versions that
  matter. Resource or metadata evidence is not a substitute for runtime tests.
