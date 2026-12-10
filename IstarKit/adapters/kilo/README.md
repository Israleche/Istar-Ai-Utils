# IstarKit — Kilo Code adapter

## Format emitted
`node generate.js` reads only `IstarKit/MANIFEST.json` and writes
`dist/kilo.json`: a generated, reviewable JSON artifact shaped like a Kilo
per-project config (`$schema`, `mcp`, `permission`, `instructions`). It never
writes `.kilo/kilo.json`. Secrets are `{env:VAR}` / `{file:path}` strings;
dead model IDs are omitted.

## Verified
- Local config `Editors/Istar-VSCode-Setup/configs/project-kilo.json`
  documents that Kilo accepts `$schema`, `mcp`, `permission` and `instructions`
  as `string[]` (same schema family as OpenCode).
- Contract tests pass (`node --test test/kilo.test.js`): JSON parses, no dead
  model IDs, all 33 agent IDs, curated skills, no literal credentials.

## ⚠️ unverified
- No current official Kilo docs were consulted; exact schema keys/value types,
  the `https://app.kilo.ai/config.json` schema URL and whether the
  `opencode/...` model IDs are accepted are ⚠️ unverified. Corroborated only by
  the local config template above.
