# OpenCode best practices (learned, verified)

Distilled from the V1→V2 migration guide, the current docs, the installed schema and a 315-session audit. Cross-reference: `mcp-suite.md`, `skills-suite.md`, `opencode-setup.md`, `research-log.md`.

## V2 configuration migrations

| Deprecated V1 | Native V2 |
|---|---|
| `autoupdate` | `update: "notify" \| "disable" \| "auto"` (global only) |
| `snapshot` | `snapshots: true` |
| `provider` | `providers.<id>` |
| `provider.npm` | `package: "aisdk:<pkg>"` |
| `provider.options` | `settings`, `headers` or `body` |
| model `tool_call` | `capabilities.tools` |
| `small_model` | `agents.title.model` |
| `disabled_providers` | `policies: [{ "action": "provider.use", "resource": "<id>", "effect": "deny" }]` |
| `mcp.<name>.enabled` | `mcp.servers.<name>.disabled` |
| numeric MCP `timeout` | `timeout: { startup, catalog, execution }` |
| `compaction.reserved` | `compaction.buffer` |
| `compaction.prune` / `tail_turns` | removed; use `keep.tokens` |
| top-level `subagent_depth` | `experimental.subagent_depth` |
| `skills.paths` / `skills.urls` | `skills: [...]` |
| command `subtask` | `subagent` |
| agent `prompt` / `disable` / `permission` | `system` / `disabled` / `permissions` |

V1 config is normalized in memory, but native V2 is explicit and passes the current schema cleanly. Keep `$schema: https://opencode.ai/config.json` in every config file.

## Models and providers

- Verify before recommending or pinning a model: `tools.opencode.models({ query })`. Sessions routinely outlive model IDs.
- The root `model` does not retain a `#variant`; use `provider/model#variant` on agent or command references.
- A 429 is transient; 400/404 means the model is gone. Retry a quota failure once, then switch model.
- Local or custom providers need `package`, `settings.baseURL` and explicit `capabilities`; keep their models in `providers.<id>.models`.

## Context and cost

- Compaction: `keep.tokens` retains recent context; `buffer` reserves window. The live docs allow `"15%"`, but the installed schema declares an integer; the config uses `15000` to stay valid.
- `tool_output.max_lines` / `max_bytes` truncate large results to disk instead of flooding context.
- `media.image.auto_resize` with sane max dimensions prevents oversized image payloads.
- Hide unused skills with `autoinvoke: false`; disable unused MCP servers globally and re-enable per project.
- Compress conversation at roughly 70% capacity, keeping the objective, constraints and verification state.
- Do not enable `warming` without cost evidence; it issues periodic model requests.

## Permissions, policies and security

- Rules are ordered and the last match wins. Lower-priority config loads first, global next, agent rules last.
- V2 actions: `shell` (not `bash`), `subagent` (not `task`), `edit` (not `write`/`patch`).
- Deny `.env*`, `**/secrets/*` and SSH material explicitly; keep allow-all behind those denies.
- Use `policies` for hard denies and provider enforcement; policies outrank ordinary settings.
- Secrets live in `{env:VAR}` or `{file:path}` substitution, never in config. The config directory is synced and versioned, so `secrets/` must be gitignored.
- Permission denies on skills hide nothing: they block the skill. Use frontmatter to hide from the model list.

## Plugins

- `opencode plugin add|list|check|update|remove` manages global package plugins. `plugin check` reports compatibility status; it said "current" while npm had newer publishes, so use `npm view <pkg> version` for actual release numbers.
- Exact version pins are skipped by `plugin update`; change the pin in `opencode.json` to upgrade.
- TUI-only plugins belong in `cli.json`; server/TUI/GUI/RPC parts are configured in `opencode.json` or auto-discovered under `.opencode/plugins/`.
- Plugin arrays merge across global and project configs; prefix with `-` to disable.
- A V1 plugin cannot be loaded in V2. Reuse its idea through V2 `Plugin.define`, transforms and hooks.

## Agents and delegation

- Keep a small primary set and a deliberately curated subagent catalog; hidden agents remain callable by ID.
- `agents.title.model` handles cheap session titles; do not use a heavyweight model for them.
- Delegate only independent, substantial work; the parent owns integration and final verification.
- Tell subagents the exact scope, constraints and return format; never have two writers on the same file.

## CLI/TUI settings

`cli.json` is client-only: tabs, session, diffs, alerts, terminal title, mini, keybinds. Validate it against `https://opencode.ai/v2/cli.json`. Never guess a keybind command ID — fetch the keybind reference first. Native `attention.notifications` and `attention.sound` make a separate notifier plugin redundant.

## Working discipline that fits OpenCode

1. Web-first for volatile facts; documentation-first before edits; source of truth over memory.
2. Inspect (glob → grep → read) before inventing structure.
3. Plan with one item in progress and a verification criterion per step.
4. Minimal edits; preserve unrelated work; inspect `git status` before committing.
5. Verify at the applicable level: syntax, lint/static analysis, tests, strict types, build/run, manual smoke.
6. Report failures first, cite `path/file:line`, and state what was not verified.

## Anti-patterns observed in this setup

- A default model that no longer exists in the live catalog.
- MCP servers "enabled" with V1 `enabled` fields and numeric timeouts.
- `compaction.reserved` under V2.
- Relying on permission deny lists to hide skills.
- Guessing CLI keybind IDs or custom provider shapes without the schema.
- Storing keys in synced config files.
- Installing a plugin to replace a native CLI/TUI feature.

## Quick checklist for a config change

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File '%USERPROFILE%\.config\opencode\scripts\validate-config.ps1'
opencode mcp list
opencode plugin list
opencode debug config
git -C '%USERPROFILE%\.config\opencode' diff -- <changed files>
```

Sources: `https://opencode.ai/docs/config`, `/migrate-v1`, `/permissions`, `/cli/config`, `/build/plugins/server`, `/compaction`, local schema and session audit.
