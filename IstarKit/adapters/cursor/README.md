# IstarKit — Cursor adapter

## Format emitted
`node generate.js` reads only `IstarKit/MANIFEST.json` and writes
`dist/cursor.json`: a generated, reviewable JSON artifact with an
`mcpServers` map (the shape used by `.cursor/mcp.json`) plus IstarKit's
agents/skills/rules. It never writes live Cursor config. Secrets are
`{env:VAR}` / `{file:path}` strings; dead model IDs are omitted.

## Verified
- Official Cursor docs: `.cursor/mcp.json` uses `mcpServers` with `type: stdio`
  plus `command`/`args`, or `http` plus `url`/`headers`; `${env:NAME}` is the
  supported interpolation form. Rules live in `.cursor/rules/*.mdc` and agents
  in `.cursor/agents/*.md`. `dist/.cursor/` now contains those native artifacts.
- Contract tests pass (`node --test test/cursor.test.js`): JSON parses, native
  transports are declared, no `{env:...}` placeholders remain, rules and all 33
  agent files exist, no dead model IDs, no literal credentials.

## ⚠️ unverified
- Whether the installed Cursor build honours an `enabled`/`disabled` toggle in
  `mcp.json` (omitted from the generated native artifact).
- Which custom model name maps to `opencode/hy4-flash-free` in your Cursor
  settings; the generated agent files intentionally omit `model`.
- The agent files only point to the canonical distribution; they do not embed
  its prompts or reproduce OpenCode's hidden/disabled semantics. Review before use.
