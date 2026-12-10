# IstarOC — design analysis

Status: first slice implemented in `Plugins/IstarOC/` on 2026-11-20. This document is the design record; the implementation covers the four P0 read-only tools, not the TUI or RPC parts. The name `IstarOC` replaces the abandoned `istar-opencode` idea (a stale Codex marketplace entry, not OpenCode code).

## Goal

A V2 OpenCode utilities plugin that covers recurring gaps in this environment: verifying configuration, injecting verified runtime context, budgeting model-visible context, and keeping working discipline. It must not duplicate features OpenCode already provides.

## Source material

| Source | What it contributes |
|---|---|
| `Archive/Plugins/OpenCode-Runtime-Context/` (V1) | Hook `experimental.chat.system.transform` injecting runtime context and a `get_runtime_context` tool. Idea is valid; API is incompatible with v2.0.27. |
| `Plugins/istar-control-panel/` (V2) | Local plugin template: `Plugin.define`, `Rpc.define`, TUI keymap and slots, status-file parsing, six tests and CI. |
| `docs/opencode-setup.md` | Live inventory: 17 MCP servers, 6 plugins, 48 local + 6 hub skills, 33 agents, model/provider state, memory and instructions. |
| `docs/research-log.md` | Measured gaps: delegation 0.08%, low skill usage, dead models still referenced, stale memory, config drift. |
| `docs/mcp-suite.md`, `docs/skills-suite.md` | Visibility and context-tax mechanisms that a utility can report on, but should not replace. |
| `docs/opencode-best-practices.md` | Verification ladder and anti-patterns the plugin could enforce as advice. |

## What is actually missing

1. **Config drift**: the default model was dead, deprecated config fields accumulated, and stale docs/logs contradicted live config. Nothing warns at session start.
2. **Runtime context**: the V1 plugin existed because the model needs verified environment facts (version, location, active agent/model, connected MCPs, canonical project). No V2 equivalent exists.
3. **Context budget visibility**: 48 local + packaged skills and 17 MCP servers are announced at every step; there is no single read-only report of what is visible and why.
4. **Delegation discipline**: almost no `task` calls; agents are hidden or underused and there is no lightweight advisor.
5. **Memory hygiene**: memory files have 50-line caps and write gates, but nothing checks staleness or overflow.
6. **Handoff continuity**: long sessions lose state at compaction; the `handoff` skill candidate is not installed.

## Feature catalog

Priority P0 = first slice, P1 = useful next, P2 = optional later. All mutating features must call `ctx.permission.assert`.

| Feature | Priority | Mechanism | What it does | Risk / overlap |
|---|---|---|---|---|
| `config_doctor` tool | P0 | namespaced read-only tool | Checks schema-relevant fields, dead model references, deprecated keys, hook wiring, secrets exposure and MCP state; returns a short findings table with file:line | none; complements `validate-config.ps1` |
| `runtime_context` tool + `context` hook | P0 | tool + session hook | Injects a compact verified block: runtime version, location, canonical project, active agent/model, connected MCPs, git branch/dirty flag. Configurable budget, default under 200 tokens | V1 idea ported; do not dump full config |
| `setup_inventory` tool | P0 | read-only tool + bundled manifest | Answers "where is X configured" with paths from `opencode-setup.md` instead of model guesses | must keep manifest in sync |
| `secret_guard` tool | P0 | read-only tool | Reports `.env`/secret references in versioned config and confirms `secrets/` ignore rules; never prints values | overlaps existing permissions as enforcement, not as reporting |
| `context_budget` tool | P1 | read-only tool | Lists visible skills (ID/description length), connected MCP tools and hidden IDs; estimates per-step catalog cost | does not mutate; `skill_budget` transform stays out of scope |
| `mcp_preset_status` | P1 | `ctx.mcp.list()` + manifest | Reports which servers are enabled for the current location and why | actual enablement stays in project config, not plugin-controlled |
| `memory_lint` tool | P1 | read-only tool | Checks `memory/*.md` line counts, last-updated dates and write-gate markers | read-only; no auto-archive |
| `handoff` command | P1 | command transform + `ctx.session.generate` | Produces a compact continuation summary with decisions, pending checks and exact paths | native compaction exists; this adds a user-triggered explicit handoff |
| `verify` command | P1 | command transform | Prints the applicable V1–V6 verification checklist for the current stack | advice only; no fake green results |
| `delegate_advisor` tool | P2 | agent list + rules | Suggests a visible or hidden specialist by task type and reminds how to invoke hidden IDs | low value until delegation habit changes |
| `worktree_helper` tool | P2 | `ctx.worktree.*` with permission assert | Create/list/remove worktrees using the configured directory | native CLI and config already cover most cases |
| TUI status panel + keymap | P2 | `./tui`, `./rpc` | Shows active preset, model, MCP count and doctor status; `Ctrl+Alt+O` toggles | duplication with `istar-control-panel` patterns; add only after server tools prove useful |
| GUI part | P2 | `./gui-experimental` | Desktop panels/settings | no current need |

## Explicitly out of scope

- Notifications: native `attention.notifications` / `attention.sound` already configured.
- Token accounting: native `opencode stats` and `debug.turn_tokens`, plus `opencode-token-tracker`.
- Plugin or MCP management: `opencode plugin` CLI and project `opencode.json` are the source of truth.
- Secret storage or key rotation: outside a plugin's trust boundary.
- Replacing compaction: native `compaction` handles it; IstarOC only reports on it.
- Writing memory automatically: keep the existing human/agent write gates.

## Proposed package shape

```text
Plugins/IstarOC/
├── package.json          # name: opencode-istar-oc, @opencode/plugin pinned to 2.0.27
├── src/
│   ├── index.ts          # Plugin.define, registers tools/commands/hooks
│   ├── config-doctor.ts  # pure checks, testable
│   ├── runtime-context.ts
│   ├── inventory.ts      # manifest access
│   ├── secret-guard.ts
│   └── rpc.ts            # only if a TUI part is added
├── test/                 # bun test, mirroring istar-control-panel
├── README.md
└── tsconfig.json
```

Registration: add `{ "package": "./Plugins/IstarOC" }` to the hub's `opencode.json`. To make the utilities available to the `Istar` and `IstarCode` agents outside this repository, also register it in the global `~/.config/opencode/opencode.json` — that decision needs explicit confirmation because it changes every session.

## First slice recommendation

Server-only, read-only, no TUI:

1. `config_doctor`
2. `runtime_context` tool + optional `context` hook
3. `setup_inventory`
4. `secret_guard`

Acceptance criteria: `bun run typecheck`, `bun test` with at least one test per utility, no secret values in any tool output or event, no writes to config or memory, and a README documenting how to enable and disable each tool. Once that is green, add P1 commands.

## Open decisions

- Should the plugin be global (all agents) or hub-local first?
- Does `runtime_context` inject on every model call or only the first turn of a session?
- Should `config_doctor` be advisory in the `context` hook, or only an explicit tool the model calls when asked?
- Which of P1 (`handoff`, `verify`, `memory_lint`, `context_budget`) is most valuable in practice?
