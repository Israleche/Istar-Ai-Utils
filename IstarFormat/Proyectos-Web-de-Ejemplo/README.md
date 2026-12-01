---
title: Web Project Examples — Index
description: Curated local web examples, isolated references, and provenance notes.
---

# Web Project Examples — Index

The hand-authored examples are safe to open locally without installation. The
upstream project snapshots have their own dependencies and runtime requirements;
isolated component references are not standalone applications. Review their local notes.

| Example | Stack | What it demonstrates | Run |
|---|---|---|---|
| [`IstarCloud-Design-System/`](IstarCloud-Design-System/README.md) | Static HTML + CSS + JS | Current IstarCloud tokens, semantic status, responsive cards/forms/table, best-effort saved theme preference | Open `index.html` |
| [`HTML-Presentation-Starter/`](HTML-Presentation-Starter/README.md) | Static HTML + CSS + JS | Accessible slide navigation, keyboard controls, reduced motion, live slide announcement | Open `index.html` |
| [`Vite-Vanilla-TypeScript/ISTAR-README.md`](Vite-Vanilla-TypeScript/ISTAR-README.md) | Vite + TypeScript | Minimal typed app baseline without a UI framework | `npm install` → `npm run dev` |
| [`Astro-Blog-Starter/ISTAR-README.md`](Astro-Blog-Starter/ISTAR-README.md) | Astro + Markdown/MDX | Official content-focused blog starter with collections and sample content | `npm install` → `npm run dev` |
| [`Agent-Blog-Generator/ISTAR-README.md`](Agent-Blog-Generator/ISTAR-README.md) | Bun + TypeScript | Static blog generator whose content/core/presentation boundaries are designed for agent edits | Requires Bun 1.x; see local notes |
| [`Motion-Primitives-Animated-Number/ISTAR-README.md`](Motion-Primitives-Animated-Number/ISTAR-README.md) | React + Motion | Isolated Animated Number component from Motion Primitives, MIT, commit `120f64f6ca60348e251f929e9c81f11ccbe45eda`; license and source notes included | Not runnable or tested; React, Motion, and the consuming project's helper are not included |

Third-party projects retain their upstream `LICENSE` and README. The local notes
record the pinned source commit, setup, and any reuse caveats. Review bundled
assets and dependencies before publishing derivatives.

Source projects that were inspected but intentionally not copied wholesale,
including IstarClaw, Istar-A2DP, CrossFiles, and the HTML ticket manager, are
listed with reuse boundaries in [`../Web/LOCAL-RESOURCES.md`](../Web/LOCAL-RESOURCES.md).

These examples are references, not a universal product theme. Start from the
target project's product identity and actual stack.
