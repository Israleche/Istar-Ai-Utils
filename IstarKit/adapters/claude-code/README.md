# IstarKit — Claude Code adapter

## Format emitted

`node generate.js` reads only `IstarKit/MANIFEST.json` and writes a review
artifact plus native-shaped files. Nothing is ever applied to a live config.

- `dist/claude-code.json` — IstarKit review artifact (agents, skills, models,
  presets, permission metadata). It is **not** a Claude Code settings file.
- `dist/.claude/settings.json` — documented settings keys only:
  `permissions.deny` rules in `Tool(specifier)` form. No model id (manifest
  model ids are OpenCode-only; Claude Code uses its own aliases).
- `dist/.mcp.json` — project-scope MCP servers from the manifest runtime
  definitions, always-on servers only. Remote entries declare `type: "http"`;
  stdio entries use `command` / `args` / `env`. `{env:VAR}` becomes `${VAR}`,
  Claude Code's interpolation syntax.
- `dist/.claude/agents/<id>.md` — one subagent per manifest agent, YAML
  frontmatter with only the documented required fields (`name`, `description`).
- `dist/.claude/rules/istarkit.md` — rule loaded alongside `AGENTS.md`.

## Verified

- Official Claude Code docs (code.claude.com/docs, checked 2026-12-18):
  - Settings live in `~/.claude/settings.json`, `.claude/settings.json` and
    `.claude/settings.local.json`; `permissions.allow/ask/deny` are arrays of
    rules shaped `Tool` or `Tool(specifier)` (permissions reference).
  - MCP servers are configured in `.mcp.json` (project) and `~/.claude.json`
    (user), not in `settings.json`. A remote entry with a `url` but no `type` is
    a configuration error; `type: "http"` is the documented value. `${VAR}` is
    the interpolation form.
  - Subagents are Markdown files in `.claude/agents/` (project) or
    `~/.claude/agents/` (user), with YAML frontmatter; only `name` and
    `description` are required (subagents reference).
  - `CLAUDE.md` is memory, and `AGENTS.md` is read natively when no `CLAUDE.md`
    is present. The adapter emits a `.claude/rules/` file instead of a
    `CLAUDE.md`, so it never shadows an existing `AGENTS.md`.
  - `commands/*.md` are now the same mechanism as skills, merged.
- Contract tests pass (`node --test test/claude-code.test.js`): 11 checks,
  including native settings rule syntax, `.mcp.json` type/interpolation,
  agent frontmatter, rules file, no live-config writes and atomic output.

## ⚠️ unverified

- `https://json.schemastore.org/claude-code-settings.json` exists (community
  SchemaStore schema, not published by Anthropic); it is not emitted in the
  native settings file.
- The agent files only point to the canonical distribution; they do not embed
  its prompts or reproduce OpenCode's hidden/disabled semantics.
