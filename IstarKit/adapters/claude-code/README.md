# IstarKit — Claude Code adapter

## Format emitted
`node generate.js` reads only `IstarKit/MANIFEST.json` and writes
`dist/claude-code.json`: a generated, reviewable JSON artifact shaped like
Claude Code's `settings.json` (`model`, `permissions.allow/deny`, `$schema`,
`mcpServers`). It never writes `.claude/settings.json`. Secrets are
`{env:VAR}` / `{file:path}` strings; dead model IDs are omitted.

## Verified
- Official Claude Code settings docs (code.claude.com/docs/en/settings)
  confirm `$schema`, `model`, `permissions.allow` / `permissions.deny` and
  `mcpServers`, and that settings files are strict JSON.
- Contract tests pass (`node --test test/claude-code.test.js`): JSON parses,
  no dead model IDs, all 33 agent IDs, curated skills, no literal credentials.

## ⚠️ unverified
- `default_agent`, `agents`, `skills`, `instructions`, `presets` and `models`
  are IstarKit-specific extension fields ⚠️ unverified as Claude Code keys —
  they are carried for cross-app review only. Whether the `opencode/...` model
  IDs are accepted is also ⚠️ unverified.
