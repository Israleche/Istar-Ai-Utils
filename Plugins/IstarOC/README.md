# IstarOC

OpenCode V2 utilities plugin backed by the IstarKit manifest. Plugin id: `istaroc`. It is registered as a local package in this repository's `opencode.json`.

## Tools

Namespace `istaroc`:

| Tool | Purpose |
|---|---|
| `config_doctor` | Deprecated fields, numeric MCP timeouts, dead model references, missing denies and literal credentials, with `file:line` |
| `setup_inventory` | Where each canonical setting lives: agents, skills, MCP, models, plugins, instructions or rules |
| `runtime_context` | Compact verified block: runtime, laptop CPU/RAM/disk, network, git, agent/model and connected MCP servers |
| `secret_guard` | Literal credentials in versioned config and `secrets/` ignore status; never prints values |
| `context_budget` | Visible skill/MCP/agent/tool counts and a rough per-step token estimate |
| `mcp_preset_status` | Which per-project MCP servers are connected right now |
| `verify` | V1–V6 verification checklist from the manifest |
| `handoff` | Compact continuation summary with the memory digest |
| `delegate_advisor` | Recommends a subagent from a task description without launching it |
| `worktree_helper` | Prints safe git worktree commands without executing them |

Namespace `istarmemory`:

| Tool | Purpose |
|---|---|
| `status` | Layers, index integrity, TTL candidates, inbox size and secret warnings |
| `memory_lint` | Index/inbox sizes plus stale-entry and TTL guidance |
| `graph_tools` | Lists the tools of the configured `memory` MCP graph server |
| `graph_search` | Searches entities and relations in that graph |
| `graph_remember` | Creates/extends a graph entity, gated by the same write rules |
| `recall` | Redacted keyword hits with `path:line` |
| `capture` | Writes a candidate to `IstarKit/memory/inbox/` with a required `why`; not injected |
| `list_inbox` | Lists candidates awaiting promotion |
| `promote` | Moves a candidate into the curated index after reason, duplicate and safety checks |
| `discard` | Moves a candidate to `IstarKit/memory/archive/` without indexing it |
| `suggest` | Classifies a candidate as KEEP/REVIEW/DISCARD before capture |
| `archive` | Moves a stale curated topic out of `MEMORY.md` into `archive/` |
| `remember` | Backwards-compatible alias of `capture` |

The graph bridge only accepts the enabled local `memory` server configured as
`npx -y @modelcontextprotocol/server-memory` with an explicit **absolute**
`environment.MEMORY_FILE_PATH`. Without it the bridge fails closed: the upstream
default lives in an npm-managed directory and is not a reliable shared graph.
Configure the same path on the MCP server before using the bridge; no graph is
migrated automatically. The bridge starts a separate server process, so sharing
the file requires a server version and filesystem that support concurrent writes.
The graph is optional: IstarMemory's indexed files and inbox do not require it.

Investigation on 2026-11-23: both active `server-memory` processes had no
`MEMORY_FILE_PATH` in their process environments and ran cached version 2.2.1.
The global memory server now explicitly points to that version's same default
`dist/memory.jsonl` inside npm's cache; no graph was migrated. The connected graph
was empty when inspected. npm cache cleanup or replacement can delete the graph,
so this is not a durable storage location. Version 2.2.1 uses file locks and
atomic saves, but documents a narrow stale-lock replacement race; correctness
also depends on all writers honoring the lock and on the filesystem.
To include the isolated two-process graph test, set
`ISTAROC_MEMORY_SERVER_ENTRY` to the absolute `dist/index.js` of the installed
memory server before running `npm test`. Without it, that test is skipped.

Layers are `user`, `machine` and `project`. The existing global `machine_toolchain.md` is a default indexed source; newly promoted machine and user topics use their own `<topic>.md` in the global memory directory, while project topics use the project directory. No existing topic is migrated.
An inbox topic cannot mix layers, and `memory` is reserved for the index. Global user and machine topics sharing a name also cannot be mixed: promotion rejects an existing target with a different or unknown layer. Memory mutations from cooperating IstarOC processes acquire the same directory lock; a busy lock times out after five seconds and is never stolen. After a crash a lock may require manual removal only after confirming its owner is no longer active. Capture retains an exclusive backup of an existing inbox item; promotion, archive and append retain backups of existing targets and index before modifying them. On failure the error identifies the recovery backups even if rollback fails. Promotion also retains an inbox copy. Backups accumulate in the archive and require deliberate retention management. This is not crash-atomic and does not protect against external writers that ignore the lock.

In Code Mode: `tools.istaroc.config_doctor()`, `tools.istarmemory.status()`, etc. Namespaces keep the tools out of the model's direct tool list by default.

## Session injection

The hub config enables `memoryAutoInject`, `memoryAutoTtl` and `semanticSuggest`. `memoryAutoInject` writes the curated digest at prompt admission via `session.instructions.entry`; the digest is capped and never contains raw logs or secrets. `memoryAutoTtl` archives project topics older than 90 days. `semanticSuggest` uses `opencode/mimo-v2.6-flash-free` to classify candidates and falls back to the rule-based classifier on error.

Other options:

- `injectContext: true` — adds a short runtime block through the `context` hook on every model call (off by default).
- `memoryWritesEnabled: false` — disables memory mutations, including RPC promotion/discard and graph writes.

The installed SDK (`@opencode/plugin` 2.3.2) exposes `ctx.permission.list/get/reply/assert`; memory writes stay gated by tool options and validation by design, without a runtime permission prompt.

## RPC

The `./rpc` export defines `istaroc.status`, `digest`, `recall`, `inbox`, `promote` and `discard` for clients. `./tui` adds `/memory`, displaying the digest in a dialog. `./gui-experimental` is built with `npm run build:gui` and contributes `/memory` and a memory panel. Desktop loads GUIs from plugins registered in its server configuration. See `../../docs/istar-memory-architecture.md`.

## Develop

```powershell
npm install
npm run typecheck
npm test
```

Tests cover the pure modules, RPC write guards, memory rollback and cross-process locking, and the GUI bundle (37 tests: 36 run plus the opt-in two-process graph test). GUI build: `npm run build:gui`.
