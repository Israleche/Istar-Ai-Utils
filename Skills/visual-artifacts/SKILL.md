---
name: visual-artifacts
description: "Produce visual artifacts: posters and PDFs, generative p5.js art, banners, slide decks, themes, Slack GIFs, and complex HTML artifacts. Use when the deliverable is a designed visual file rather than an application."
---

# Visual artifacts

When following a nested reference, resolve its script and resource paths from the directory containing that reference's `SKILL.md`, not from the active workspace. Pass absolute paths to scripts and keep generated output in the intended workspace.

Match the artifact to its destination and export format before choosing a tool.

## Route by artifact

| Artifact | Read |
|---|---|
| Poster, print piece, or PDF | `references/canvas/SKILL.md` |
| Generative or algorithmic art with p5.js | `references/algorithmic/SKILL.md` |
| Social, ad, hero, or print banner | `references/banner/SKILL.md` |
| HTML slide deck | `references/slides/SKILL.md` |
| Consistent theme for slides, docs, or HTML | `references/themes/SKILL.md` |
| Animated GIF for Slack | `references/slack-gif/SKILL.md` |
| Multi-component React/Tailwind/shadcn HTML artifact | `references/web-artifact/SKILL.md` |

## Workflow

1. Define audience, destination, dimensions, and file format.
2. Choose one art direction; write it down before producing.
3. Build with real content and the correct aspect ratio.
4. Export at the required resolution and color space.
5. Verify the file opens, the text is legible, and the size is within the destination's limit.
6. Check contrast and accessibility where the artifact is interactive.

## Rules

- Original work only; never copy a living artist's style or a copyrighted asset.
- Use the destination's exact dimensions; do not scale a wrong ratio.
- Keep text at readable sizes; avoid text baked into a low-resolution image.
- A GIF must loop cleanly and stay under the platform's size limit.
- Do not ship an artifact you have not opened and inspected.

## References

- `references/canvas/` — poster and PDF design philosophy, fonts.
- `references/algorithmic/` — p5.js generative art with seeded randomness.
- `references/banner/` — banner formats and art direction.
- `references/slides/` — strategic HTML presentations.
- `references/themes/` — preset and generated themes.
- `references/slack-gif/` — Slack GIF constraints and tooling.
- `references/web-artifact/` — complex HTML artifact builder.
