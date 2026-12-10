# Istar memory across agents and sessions

Status: IstarOC has server, RPC, TUI and experimental Desktop GUI parts. The GUI builds, but availability in a particular Desktop window requires separate runtime verification. Inbox, promotion, de-duplication and gated session injection are implemented.

## Goal

Facts learned in one session should be available to later sessions and to subagents, but only after passing quality gates. Raw captures must never pollute the injected context.

## How to inject memory into every session

Use a session hook, not a per-step `context` hook:

```ts
await ctx.session.hook("prompt", (event) => {
  await ctx.session.instructions.entry.put({
    sessionID: event.sessionID,
    key: "istarmemory",
    value: digest(),
  })
})
```

`instructions.entry` renders as a `<context key="istarmemory">` block in the session instructions. It is written once at prompt admission and stays stable across turns; the docs say updates are announced at the next step boundary without queuing a message turn. A `context` hook would re-add the block on every model call and waste tokens.

The digest must be small and curated: the `MEMORY.md` index plus at most a few one-line summaries, capped around 600 tokens. Never inject raw logs, transient state or secret values.

Availability to subagents: tools registered by a server plugin through `ctx.tool.transform` belong to the location, so agents and subagents working there can call `istarmemory_*`. Agent-level permissions can restrict who may write. The parent still owns final integration.

## Three-tier flow to avoid clutter

| Tier | Location | Injected? | Rules |
|---|---|---|---|
| Inbox | `IstarKit/memory/inbox/<topic>.md` | No | Fast capture, low bar, explicitly temporary; agent calls `memory_capture` |
| Curated | `IstarKit/memory/<topic>.md` + `MEMORY.md` index | Yes, as digest | Promoted only after gates and de-duplication |
| Archive | `IstarKit/memory/archive/` | No | TTL candidates (>18 months) moved manually, never deleted |

Proposed tools:

1. `memory_capture({layer, topic, content, why})` — writes to inbox; requires a short reason.
2. `memory_promote({topic, reason})` — checks stability, usefulness, non-derivability and similarity against curated lines; appends to the curated topic and updates `MEMORY.md`.
3. `memory_discard({topic})` — removes an inbox entry after review.
4. `memory_suggest` — read-only classification of a candidate fact into keep / archive / discard.

Quality gates for promotion:

- Stable: observed twice or an explicit decision, not a one-off task state.
- Useful across sessions: not derivable from the repository, code or current config.
- Concise: one fact per line, ≤200 characters, ≤5 lines.
- No secrets, PII, credentials or raw environment values.
- De-duplicated: reject when a similar line already exists in the curated index.

`istarmemory_remember` currently writes straight to curated. It should be refactored to write to inbox first, with promotion as a separate explicit step, so the injected digest cannot be polluted by a careless capture.

## Agent responsibilities

- `IstarCode` and the generalist `Istar`: after a non-trivial task, capture durable decisions/preferences; do not capture task progress.
- Subagents: may read memory freely; writes go to inbox only and need parent promotion.
- `IstarMemory` agent: owns the promote/discard/archive decision and the digest composition.
- `hooks/post-task-reflection.md` should call `memory_capture` instead of asking the model to edit `memory/*.md` directly.

This keeps the existing write gates and adds a human/agent-reviewed promotion step without automatic writes to the injected set.

## Desktop GUI: yes, plugins can extend it

A plugin may export `./gui-experimental` from the same package, using `@opencode/plugin/gui`. It runs `setup` in every Desktop window and `main` in the Electron main process. It can contribute:

- `Panel` — tabs in the session side region (a full memory manager view).
- `Command` — palette, shortcuts and `/` menu entries ("Open IstarMemory").
- `SettingsPage` — toggles for auto-injection, write enablement and retention.
- `Slot` — `window.bottom`, `session.header`, `session.location.menu`, `session.panel.end`.
- `MenuItem`, `TitlebarItem`, `ComposerPill` — launchers and a small memory status pill.
- `Store`, `icons`, `i18n`, and typed `Contract`/`Ipc` tokens.

The GUI reads server data through RPC (`ctx.client.rpc(...)`). IstarOC now exposes `./rpc` with `status`, `digest`, `recall`, `inbox`, `promote` and `discard`, so the contract is ready.

Important constraints from the docs:

- The GUI export must be a single prebuilt CommonJS file, built with the Vite preset `gui()`; the API is experimental and may change between releases.
- Desktop loads GUI plugins from `opencode.json(c)`, not `cli.json`. A TUI-only package listed in `cli.json` must also be listed in `opencode.json(c)` once it has a GUI part.
- A plugin id in the `opencode` namespace (or nesting under a reserved app id) will not load its GUI. Our server id `opencode-istaroc` should be changed to `istaroc` before adding the GUI part.
- Settings > Extensions > Plugins can switch the GUI off without removing the server plugin.
- A plugin whose server part fails to load has no GUI.

## Proposed memory manager UI

A side panel with three tabs: **Curated**, **Inbox**, **Archive**. Curated shows indexed facts with source and age, inbox shows candidates with their `why` and promote/discard actions, archive shows TTL candidates. A command opens the panel; a settings page controls auto-injection and writes.

## Implementation status

1. **Done** — plugin id renamed to `istaroc`.
2. **Done** — `inbox/` and `archive/` tiers plus `capture`, `promote`, `discard` and de-duplication by token overlap.
3. **Done and verified** — after upgrading the runtime and Desktop app to 2.3.2, the `prompt` hook writes the digest through `session.instructions.entry`. Verified by creating a session at the hub location, prompting it, and reading `/api/experimental/session/{id}/instructions/entries`: the `istarmemory` entry is present. `memoryAutoTtl` archives curated project topics older than 90 days in the same hook.
4. **Done** — `./rpc` contract for clients, plus `./tui` (command `istaroc.memory` → toast with the digest).
5. **Done, registered globally** — `./gui-experimental` builds with `npm run build:gui` (Vite preset from `@opencode/plugin/gui/vite`) into `dist/gui-experimental.cjs`. It contributes an `Open IstarMemory` command with slash `/memory` and a narrow side panel that renders the RPC digest and inbox. Desktop only loads GUI entries from plugins in the **global** `opencode.json`, so the plugin path is registered there in addition to the hub project config. `/api/plugin` confirms `features.gui: true`. A Desktop window reload may be needed to pick up the global entry.

Also added: `context_budget`, `mcp_preset_status`, `verify`, `handoff`, `delegate_advisor`, `worktree_helper`, `memory_lint`, `memory_suggest` (LLM classification with rule fallback) and `memory_archive`, plus a `machine` memory layer with a default indexed `machine_toolchain.md`. New machine and user promotions use their own topic filenames in the global directory; existing files are not migrated.

The MCP graph limitation was worked around with `src/mcp-graph.ts`: the plugin starts the configured `@modelcontextprotocol/server-memory` over stdio using `@modelcontextprotocol/sdk` and exposes `graph_tools`, `graph_search` and `graph_remember`. Live smoke returned the server tool list (`create_entities`, …) and `entities: 0` for a search. Outputs are capped at 6000 chars and writes follow the inbox capture gates.

Verification: `npm run typecheck` clean, 9/9 tests, plugin `active` via `/api/plugin`, and an end-to-end `status → capture → discard → status` smoke returned 5 index entries and an empty inbox.

Sources: `https://opencode.ai/docs/build/plugins/server` (session instruction entries and hooks), `https://opencode.ai/docs/build/plugins/gui` (GUI parts and registries), `memory-systems.md` for the memory model.

⚠️ The exact `prompt` event field for `sessionID` and the permission rules for plugin tools should be confirmed by a small smoke test before relying on them in code.
