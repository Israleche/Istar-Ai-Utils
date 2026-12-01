# Vite Vanilla TypeScript — Local Notes

- Upstream: [Vite `template-vanilla-ts`](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-vanilla-ts)
- Pinned source commit: `86bf3067e8fcaea2ad6226bb77adc72fbb2ab95a` (2026-11-26)
- License: MIT; see the included `LICENSE`.
- Purpose: the smallest runnable TypeScript/Vite baseline in this collection.

## Run

Requires Node.js 20.19+ or 22.12+ (or a newer supported major), per the
[current Vite guide](https://vite.dev/guide/).

```sh
npm install
npm run dev
```

`npm run build` runs TypeScript checking and creates the production bundle;
`npm run preview` serves that bundle locally.

This is the upstream vanilla TypeScript template, with its `_gitignore` scaffold
file normalized to `.gitignore` so the checked-in example works directly.
Dependencies are not vendored.
