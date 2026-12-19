# IstarKit — Kilo Code adapter

## Format emitted

`node generate.js` reads only `IstarKit/MANIFEST.json` and writes a review
artifact plus native-shaped files. Nothing is applied to a live project.

- `dist/kilo.json` — review copy of the native config plus a `$comment`.
- `dist/.kilo/kilo.json` — Kilo config with documented keys only:
  `$schema`, `instructions`, `permission`, `mcp`, `skills.paths` and
  `agent.<id>` (`hidden` / `disable`). No model id is written: manifest model
  ids are OpenCode-only and Kilo resolves its own provider/model ids per machine.
- `dist/.kilo/rules/istarkit.md` — rule file referenced from `instructions`.

`permission` is a tool → action map. The catch-all (`"*": "allow"`, the
manifest base) comes first and each deny pattern after it, because Kilo
evaluates rules in order with the last match winning. `mcp` uses the
OpenCode-family server shapes (`type: "local"` + `command`, or
`type: "remote"` + `url`) with `enabled` reflecting the manifest's
always-on / configured-off lists.

## Verified

- Official Kilo docs (kilo.ai/docs, checked 2026-12-18):
  - CLI config is `kilo.json[c]` (project) and `~/.config/kilo/kilo.json[c]`
    (global); `$schema` is `https://app.kilo.ai/config.json`.
  - `instructions` is a `string[]` of file paths or globs (`.kilo/rules/*.md`
    recommended, `.kilocode/rules/` kept for backward compatibility).
  - `permission` maps tools to `allow` / `ask` / `deny` or to pattern objects;
    the last matching rule wins.
  - Workflows / slash commands live in `.kilo/commands/` (legacy
    `.kilocode/workflows/`); subagents in `.kilo/agents/` or the `agent` config
    key; skills in `.kilo/skills/`, `~/.kilo/skills/`, `.agents/skills/` or
    `skills.paths`.
- The published Kilo config schema (`https://app.kilo.ai/config.json`) has the
  same `mcp`, `skills`, `instructions`, `permission`, `agent` and `agents`
  shapes as the OpenCode schema.
- Contract tests pass (`node --test test/kilo.test.js`): 9 checks, including
  schema URL, instruction paths, permission ordering, MCP shapes and
  enablement, skills paths, agent flags, no live-config writes and atomic
  output.

## ⚠️ unverified

- Whether Kilo honours every OpenCode-family MCP field the manifest carries
  (`cwd`, `oauth`, per-server `timeout`); the adapter emits only `type`,
  `command`/`url`, `environment`, `cwd`, `headers`, `oauth` and `enabled`.
- Rules referenced from `instructions` were not smoke-tested in a running
  Kilo session.
