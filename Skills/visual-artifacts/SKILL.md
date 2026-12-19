---
name: visual-artifacts
description: "Produce designed visual artifacts: posters and print PDFs, generative p5.js art, banners, HTML slide decks, reusable themes, Slack GIFs, and multi-component HTML artifacts. Use when the deliverable is a visual file (PDF, PNG, GIF, deck, poster, banner, artifact) rather than an application or a text document. Not for Office documents (→office), technical documentation (→documentation), UI design or critique of an app (→frontend-design), or design tokens and brand systems (→design-system)."
---

# Visual artifacts

When following a nested reference, resolve its script and resource paths from the directory containing that reference's `SKILL.md`, not from the active workspace. Pass absolute paths to scripts and keep generated output in the intended workspace.

Match the artifact to its destination and export format before choosing a tool.

## Choose the output format

| Deliverable | Format | Read |
|---|---|---|
| Poster, print piece, zine, any PDF | PDF (or PNG at print size) | `references/canvas/SKILL.md` |
| Generative or algorithmic art | Interactive HTML (p5.js), PNG on request | `references/algorithmic/SKILL.md` |
| Social, ad, hero, or print banner | PNG/JPG at the platform size | `references/banner/SKILL.md` |
| Presentation | HTML slide deck, PDF on request | `references/slides/SKILL.md` |
| Consistent look across artifacts | Theme applied to any format above | `references/themes/SKILL.md` |
| Animated reaction or emoji | GIF | `references/slack-gif/SKILL.md` |
| Multi-component React/Tailwind/shadcn artifact | Single bundled HTML | `references/web-artifact/SKILL.md` |

Build layout-driven artifacts as HTML/CSS and convert to the final format only at the end.

## HTML to PDF, PNG, or GIF

- Playwright `page.pdf()` first when the page uses JavaScript, flex/grid, web fonts or charts: `printBackground: true`, an explicit `@page` size, one page per slide.
- WeasyPrint for static, text-heavy paged documents with no JavaScript (it does not execute scripts).
- Typst when the piece is natively paged (reports, books, long documents) and HTML is not required.
- PNG: screenshot the same page at the exact pixel size (`deviceScaleFactor: 2` or higher for print density).
- GIF: see `references/slack-gif/SKILL.md`; decide the frame budget and size limit before drawing.

## Workflow

1. Define audience, destination, dimensions, file format and the platform's size limit.
2. Choose one art direction; write it down before producing.
3. Build with real content at the exact aspect ratio.
4. Pin every external dependency (CDN, npm) to an exact version; never `@latest`.
5. Export at the required resolution and color space.
6. Open the exported file and verify it (table below).
7. Check contrast and accessibility where the artifact is interactive.

## Verify before delivering

| Format | Check |
|---|---|
| PDF | Opens; page count and page size match; fonts embedded; text selectable |
| PNG | Opens; exact pixel dimensions; not blank or clipped |
| GIF | Opens; loops cleanly; frames and file size within the platform limit |
| HTML | Opens in a browser; no console errors; works offline after bundling |

## Rules

- Original work only; never copy a living artist's style or a copyrighted asset.
- Use the destination's exact dimensions; do not scale a wrong ratio.
- Keep text at readable sizes; avoid text baked into a low-resolution image.
- A GIF must loop cleanly and stay under the platform's size limit.
- Do not ship an artifact you have not opened and inspected.
- Deterministic rendering: the same prompt, seed and pinned versions produce the same file.
- Asset hygiene: write deliverables to the workspace; keep build files, caches and `node_modules` out of the skill directory and out of the delivered artifact.

For Istar house web surfaces, load the `istarformat` skill (`Skills/istarformat/SKILL.md`) for tokens, layout and format rules before styling an HTML artifact.

## References

- `references/canvas/` — poster and PDF design philosophy, fonts.
- `references/algorithmic/` — p5.js generative art with seeded randomness.
- `references/banner/` — banner formats and art direction.
- `references/slides/` — strategic HTML presentations.
- `references/themes/` — preset and generated themes.
- `references/slack-gif/` — Slack GIF constraints and tooling.
- `references/web-artifact/` — complex HTML artifact builder.
