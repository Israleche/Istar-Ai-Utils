---
title: Frontend snapshot provenance
description: Provenance, internal sync scope, and refresh procedure for the vendored IstarCloud snapshot in this directory.
version: 1.0.0
---

# Frontend snapshot provenance

Where the vendored snapshot in this directory came from, and what its internal
synchronization does — and does not — guarantee. See [README.md](README.md).

## Origin

- **Vendored 2026-11-20** from the sibling IstarClaw repository, cited here as
  the conceptual relative path `../IstarClaw` (no machine-absolute path is
  recorded). The anchor document is `docs/WEB-DESIGN-SYSTEM.md` in IstarClaw;
  see [README.md](README.md) for the source line.
- **What was vendored:** Cloud v2.1 guidance and related docs under `docs/`,
  token source `web/shared/tokens.css`, theme runtime `web/shared/theme.js`,
  and generated surfaces under `portal/`, `src/` and `player/` — executable
  references, not application code to copy wholesale.
- **Historical palette note:** the v2.1 document lists a lavender accent that
  is superseded. The live palette is the green tokens (`#bdcea4` dark,
  `#486443` light) in `web/shared/tokens.css`, normative via
  [`../DESIGN.md`](../DESIGN.md) at the `IstarFormat/` root.
- **Anchor fingerprint:** SHA-256 of `web/shared/tokens.css` as of 2026-12-08:
  `C276CFF50B32796903FB1FB97CAB46C920EFCBA9906719C58E4EE825D68087A4`
  (computed with `Get-FileHash -Algorithm SHA256 web/shared/tokens.css`).
- **Last verified:** 2026-12-18. The hash above still matches, and
  `node scripts/sync-web-assets.mjs --check` prints
  `Shared web assets are synchronized.` with exit code 0.

## Internal sync: what it does

`scripts/sync-web-assets.mjs` propagates `web/shared/tokens.css` and
`web/shared/theme.js` into the generated copies (`portal/ds.css`,
`src/web/ds.css`, `player/public/theme.css`, `theme.js`/`logo.svg` copies,
favicon, example [`tokens.css`](../Proyectos-Web-de-Ejemplo/IstarCloud-Design-System/tokens.css)).
From `Frontend/`, `--check` reports drift (`Out of sync: <file>`, exit 1)
without writing. Deliberate exception: the example `theme.js` is a frozen
snapshot and is not synced.

## What sync does NOT do

- `--check` verifies consistency **within this copy only**. It does not compare
  against live IstarClaw, and drift versus IstarClaw is invisible to the check:
  the Player CSS and logo assets already differ from the current product files
  (see [README.md](README.md)).
- It does not fetch, merge, or validate against any external source; there is
  no network access and no live link to the sibling repository.

## Refreshing the snapshot

1. Copy the needed files manually from the sibling repository (`../IstarClaw`,
   conceptual path) and note the copy date.
2. Update the vendoring date in [README.md](README.md) and in this file, and
   recompute the anchor SHA-256 above.
3. Run `node scripts/sync-web-assets.mjs` (write mode) from `Frontend/`, then
   `node scripts/sync-web-assets.mjs --check`.
4. Run `pwsh -NoProfile -File Test-RepoDocs.ps1` from the `IstarFormat/` root;
   its §17 checks require every hex in `DESIGN.md` to appear in
   `web/shared/tokens.css`, and the Lab identity primitives to match the
   shared accent by variable: Lab `--sage-200` equals shared `:root --accent`
   (dark) and Lab `--sage-800` equals shared `html.light --accent` (light),
   with values read from the CSS files themselves.
