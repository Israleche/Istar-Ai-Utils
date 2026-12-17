---
title: IstarCloud Design System — Static Example
description: Dependency-free styleguide example derived from the local IstarCloud token source.
---

# IstarCloud Design System — Static Example

Small, offline-first styleguide that demonstrates the current IstarCloud web
tokens without copying the portal, its API calls, or operational configuration.

## Run

Open `index.html` directly in a browser. No build, package manager, server, or
network connection is required.

## Provenance

- `tokens.css` is generated from `Frontend/web/shared/tokens.css` by
  `Frontend/scripts/sync-web-assets.mjs` (paths relative to the `IstarFormat/` repo
  root). Do not edit the copy in this example: the sync script overwrites it.
- `index.html`, `styles.css`, and `theme.js` are a local, static showcase.
- The showcase has no backend, live health checks, external fonts, or production
  URLs. It is not the IstarCloud portal and must not be deployed as one.
- The source project's `docs/WEB-DESIGN-SYSTEM.md` is dated 2026-10-21 and its
  accent-color table differs from the current token file. The copied CSS is the
  source of truth for this example.

## Contents

| File | Purpose |
|---|---|
| `tokens.css` | Dark/light design tokens regenerated from the canonical source; do not edit by hand |
| `styles.css` | Responsive showcase layout and token-backed components |
| `theme.js` | Accessible theme toggle; saves a preference when browser storage is available |
| `index.html` | Buttons, cards, statuses, form controls, and data table |
