# IstarKit — Cursor adapter

## Format emitted

`node generate.js` reads only `IstarKit/MANIFEST.json` and writes a review
artifact plus native-shaped files. Nothing is applied to a live project.

- `dist/cursor.json` — IstarKit review artifact (agents, skills, models,
  presets, permission metadata). It is not a Cursor config file.
- `dist/.cursor/mcp.json` — `mcpServers` for the manifest's always-on servers.
  stdio entries declare `type: "stdio"`; remote entries are `url` + `headers`
  (the official docs show no `type` for remote). `{env:VAR}` becomes
  `${env:VAR}`, Cursor's interpolation form.
- `dist/.cursor/rules/istarkit.mdc` — a project rule with `alwaysApply: true`.
- `dist/.cursor/agents/<id>.md` — one subagent per manifest agent, frontmatter
  limited to documented fields (`name`, `description`, `model: inherit`).
- `dist/AGENTS.md` — plain-markdown instructions, the documented alternative
  to `.cursor/rules`.

## Verified

- Official Cursor rules docs (cursor.com/docs, checked 2026-12-18; now also
  published as Grok Build docs): project rules are `.cursor/rules/*.mdc` with
  `description`, `globs`, `alwaysApply`; plain `.md` files are ignored; the
  three fields select always-apply, file-scoped, agent-requested or manual.
  `AGENTS.md` is supported at the project root and in subdirectories.
- Official subagents docs: `.cursor/agents/*.md` (also `.claude/agents/` and
  `.codex/agents/` for compatibility), Markdown with YAML frontmatter. Exactly
  five fields are documented: `name`, `description`, `model`, `readonly`,
  `is_background`; there is no `tools` field.
- Official MCP docs: `.cursor/mcp.json` uses `mcpServers`; stdio entries
  require `type`, `command` and optional `args`/`env`; remote entries use
  `url` and `headers`; `${env:NAME}`, `${workspaceFolder}` and `${userHome}`
  interpolation are supported.
- Contract tests pass (`node --test test/cursor.test.js`): 8 checks, including
  native transport rules, agent frontmatter, rule frontmatter, AGENTS.md, live
  config preservation, interpolation and atomic writes.

## ⚠️ unverified

- Whether an `enabled`/`disabled` toggle is honoured in `mcp.json`; it is
  omitted from the native artifact (only always-on servers are emitted).
- Which custom model name maps to the manifest default model in Cursor
  settings; agent files intentionally use `model: inherit`.
- Agent files only point to the canonical distribution; they do not embed its
  prompts or reproduce OpenCode's hidden/disabled semantics.
