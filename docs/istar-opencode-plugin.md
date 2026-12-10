# Istar-Opencode: capabilities and design notes

Status: design only. Nothing in this document has been implemented.

## What an OpenCode v2 plugin can do

A plugin is one npm (or local directory) package with up to four parts, each an export:

| Part | Export | Runs in | Purpose |
|---|---|---|---|
| Server | `.` or `./server` | OpenCode server | Tools, hooks, integrations, commands, agents, transforms |
| TUI | `./tui` | Terminal client | Commands, keymap layers, status slots, toasts |
| GUI | `./gui-experimental` | Desktop app | Panels, commands, settings pages |
| RPC | `./rpc` | Typed contract shared by the parts and clients | Typed methods and events |

A minimal server part looks like this (from the official docs):

```ts
import { Plugin } from "@opencode/plugin"

export default Plugin.define({
  id: "example",
  async setup(ctx) {
    await ctx.storage.set("loaded", true)
  },
})
```

### Server capabilities (verified against `https://opencode.ai/docs/build/plugins/server`)

- **Transforms** for providers, models, agents, commands, integrations, MCP servers, references, skills, tools, VCS providers, worktrees and websearch. Each transform gets an editor that can list/get/add/update/remove definitions; call `reload()` after external inputs change.
- **Hooks** on session operations: `fork`, `prompt` (rewrite incoming text, files, skills, metadata, delivery), `context`, `compaction`, `generate` and `title` (modify system instructions, messages, tools and request options for that model call).
- **Events**: subscribe to the server event stream with optional type filters and an `AbortSignal`.
- **Tools**: register namespaced tools with JSON Schema input, `codemode` option, progress reporting and cancellation via `context.signal`. Existing tools can be updated or removed by effective name.
- **Sessions**: create/read/list sessions, switch agent or model, send prompts, generate text without creating a session, compact, rename, interrupt, and attach keyed instruction entries.
- **Permissions**: `ctx.permission.assert(...)` evaluates session rules and prompts when a rule is `ask`; pending requests can be listed and answered.
- **Storage**: durable JSON scoped to the plugin (`get`, `set`, `remove`, `scan`).
- **Integrations and credentials**: list integrations, resolve active connections, connect API keys or run OAuth/command flows, activate a saved credential.
- **Generation**: experimental text, image and decision generation without a session.
- **Context**: `ctx.location` gives the directory, workspace ID and canonical project; `ctx.options` carries options from the config object form.

### Loading and control

- Configured in `opencode.json(c)` under `plugins`; entries may be package names, pinned versions, git specs, local directories or `{ package, options }` objects.
- `.opencode/plugins/` is auto-discovered (`.ts`/`.js` files and immediate package directories). Global equivalents live under `~/.config/opencode/plugins/`.
- TUI-only plugins go in `cli.json`, not `opencode.json`.
- Plugin arrays merge from global to project precedence. Prefix an ID or wildcard with `-` to disable it; a later ID re-enables it.
- `opencode plugin add|list|check|update|remove` manages global package plugins. There is no official plugin registry or `plugin search`.

## Prior work in this environment

### 1. `OpenCode-Runtime-Context` (V1, incomplete)

Path: `S:\Proyectos\Istar-Ai-Utils\Archive\Plugins\OpenCode-Runtime-Context` (moved into the hub on 2026-11-20)

- `package.json` pins `@opencode-ai/plugin` and `@opencode-ai/sdk` at `^1.18.0`; `src/plugin.ts` exports `Plugin: PluginType` in the V1 style.
- It registers `experimental.chat.system.transform` to inject runtime context and a `get_runtime_context` tool.
- No `dist/`, no tests, three commits. The README says it is local and needs no npm publish.
- **V1 APIs do not run in V2**, so this cannot simply be loaded into the current setup. Its useful idea (inject verified runtime facts into the model) maps cleanly onto the V2 `context` hook.

### 2. `istar-control-panel` (V2, complete)

Path: `S:\Proyectos\Istar-Ai-Utils\Plugins\istar-control-panel`

- `opencode-istar-control-panel` 0.1.0, `@opencode/plugin` pinned to 2.0.27.
- Server part registers RPC `istar-control.status` and emits `updated` events; TUI part renders a footer slot and a session panel, with a `Ctrl+Alt+I` keymap layer and a command palette entry.
- Observer only: it reads a status file written by the `MCPs/Istar-Control` server and never injects input or approves actions.
- Six tests, CI workflow, typecheck script. Registered in `S:\Proyectos\Istar-Ai-Utils\opencode.json`.
- This is the best local template for a V2 plugin: `Plugin.define`, `Rpc.define`, TUI keymap/slots and tests.

### 3. `istar-opencode` (abandoned name, not OpenCode code)

`S:\Sync\opencode\agents\plugins\marketplace.json` has an entry named `istar-opencode` pointing at `./.codex/plugins/istar-opencode`, which does not exist. It is a stale Codex marketplace record, not an OpenCode plugin.

## Proposed shape for `Istar-Opencode`

A V2 unifier/manager built on the `istar-control-panel` template, with the runtime-context idea from the V1 plugin:

1. **Server part** exposes a namespaced `istar` tool set, read-only by default:
   - `config_inspect` — resolved agents, skills, MCP server states, plugins, commands, instructions (never secret values).
   - `preset_apply` — opt-in transforms for MCP enablement by project, using the same full-object definitions already documented in `opencode-setup.md`.
   - `runtime_context` — inject a short verified block into the `context` hook (runtime version, active agent/model, location, connected MCPs).
2. **RPC contract** (`./rpc`) so a TUI part and clients can read status without re-implementing file parsing.
3. **TUI part** shows active preset, connected MCP count and plugin health; no destructive commands.
4. **Safety**: every mutating tool calls `ctx.permission.assert`; no secret values in tools, events, storage or logs; all paths stay inside the documented config directory.
5. **Tests**: mirror `istar-control-panel` (`bun run typecheck`, `bun test`, CI).

Open decisions before implementation:

- Should the V1 plugin be migrated into a subcommand of the new plugin, or left as an archived reference?
- Should presets live in plugin storage, in per-project `opencode.json`, or in a dedicated manifest under this repository?
- Which parts are needed first: server-only tools, or server + TUI from day one?

## Sources

- `https://opencode.ai/docs/plugins/`
- `https://opencode.ai/docs/build/plugins`
- `https://opencode.ai/docs/build/plugins/server`
- Local files cited above.
