# Memory systems: ChatGPT, Gemini, Claude and MCP memory

Research date 2026-11-20. Sources are official help/docs pages; details may change, so controls should be rechecked before implementing.

## Comparison

| System | Scope | Writing | Retrieval | User control |
|---|---|---|---|---|
| ChatGPT | Account/user; project-only memory in regulated Healthcare/Enterprise | Automatic summaries + saved memories, plus explicit requests; chat history is referenced separately | Relevant context injected with `Sources`, not a search on every reply | Settings › Personalization › Memory: view/edit/delete, "don't mention again" (suppression, not deletion), pause/delete and turn off, purge within ~30 days; temporary/locked chats |
| Gemini | Personal Google account (18+, AI plan, Activity on); not work/school | Explicit "remember X" (expires ~18 months), Instructions for Gemini, plus memory of past chats | Can ask "did you use info from past chats?"; memory summary available | Settings › Personal Intelligence: memory on/off; delete chats in Activity; disconnecting an app does not delete its chats |
| Claude.ai | Account + per-project; shared with Cowork cloud, not local | Automatic by topic + "remember this"; chat search is RAG | RAG shown as a visible tool call; topics injected | Settings › Your Claude: pause/reset, chat-search toggle, "use account memory" off, per-chat off before first message, sensitive topics opt-in |
| Claude Code | Managed, user, project and local; automatic memory per repo | User writes `CLAUDE.md`/`AGENTS.md`; Claude writes auto memory in `user`, `feedback`, `project`, `reference` categories | `MEMORY.md` index (≤200 lines / 25 KB) at start; topic files on demand | `/memory`, `autoMemoryEnabled`, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`, `CLAUDE.local.md` gitignored; transcripts purge, memory does not |
| MCP `server-memory` | One JSON graph file per server process | Only when the model calls a tool | `search_nodes`, `open_nodes`, `read_graph`, `memory://knowledge-graph` resource | `MEMORY_FILE_PATH`, `MEMORY_MAX_*`; no auth, no TTL, no namespaces |

Sources: `help.openai.com/articles/8590148-memory-in-chatgpt`, `support.google.com/gemini/answer/16598625` and `/16598469`, `support.claude.com/en/articles/11817273`, `code.claude.com/docs/en/memory`, `github.com/modelcontextprotocol/servers/tree/main/src/memory`.

⚠️ Unverified: the exact contents of Google's "View and manage your memory summary in Gemini Apps" page were not fetched.

## What the current MCP memory actually is

The connected `memory` server is a local knowledge graph: entities with observations and typed relations, persisted to a file. It has nine tools (`create_entities`, `create_relations`, `add_observations`, `delete_entities`, `delete_observations`, `delete_relations`, `read_graph`, `search_nodes`, `open_nodes`). It is **not** like ChatGPT/Claude memory: nothing is saved unless the model calls a tool, there is no per-project boundary, no automatic relevance selection beyond graph search, no TTL, and no access control. It is useful as a backend, not as a complete memory product.

## Proposal for an Istar memory

1. **Four layers with explicit ownership**: `user` (global, cross-project preferences), `project` (versioned inside the repo), `session` (never persisted), `task` (ephemeral). Precedence: managed rules → user → project → local, following Claude Code.
2. **Write gates**: automatic writes only for stable preferences, corrections and non-derivable context. Secrets, PII, credentials and transient state require explicit confirmation; a "don't mention again" rule should suppress, not delete.
3. **Indexed retrieval**: a small `MEMORY.md`-style index (≤200 lines / 25 KB) plus topic files loaded on demand, with entity/observation search from the MCP graph. Cite the source path for every recalled fact.
4. **TTL and archive**: explicit facts expire around 18 months (Gemini model); disabling memory purges transient data around 30 days (OpenAI model). Archive instead of hard-delete so decisions remain auditable.
5. **Anti-secret rules**: local memory files gitignored, `.env`/token deny-list, path guards outside the workspace, and fingerprints instead of raw values (envsitter). No empty catches.
6. **User controls**: global toggle, pause/reset, per-session no-memory mode, project-only isolation, size caps and atomic writes for concurrent agents.

## Suggested mapping to the existing stack

| Need | Where it lives today | Target |
|---|---|---|
| Stable user preferences | `memory/user_preferences.md` | `user` layer, indexed |
| Project conventions | `memory/conventions.md`, `AGENTS.md` | `project` layer, versioned |
| Decisions and failures | `memory/decisions_log.md`, `failures_log.md` | `project` archive with TTL review |
| Entity graph | MCP `memory` server | retrieval backend for `user`/`project` facts |
| Session state | conversation context and compaction | `session`, never persisted |
| Task progress | `todowrite` | `task`, dropped at completion |

## Implementation status

`IstarMemory` is implemented as a namespace inside the IstarOC plugin (`Plugins/IstarOC/src/memory/`):

- Canonical index: `IstarKit/memory/MEMORY.md` (≤200 lines / 25 KB), with topic files under `IstarKit/memory/`.
- `istarmemory_status` reports layers, file sizes, index integrity, TTL candidates and secret warnings.
- `istarmemory_recall` searches indexed files and returns redacted `path:line` snippets.
- The default indexed `machine_toolchain.md` stores verified toolchain locations (Rust/Node/Java/Android SDK/Python/CLI binaries). Promoted machine/user facts use their topic name in the global memory directory; project facts use `IstarKit/memory/`. Existing files are not migrated.
- `memory_suggest` classifies a candidate as KEEP/REVIEW/DISCARD before capture; `memory_archive` moves stale curated topics out of the index.
- Writes now follow the inbox → promote flow: `istarmemory_capture` (alias `remember`) stores a candidate under `IstarKit/memory/inbox/` with a required `why`; `istarmemory_promote` moves it to the curated topic and `MEMORY.md` after a reason check and token-overlap de-duplication; `istarmemory_discard` moves it to `archive/`. Writes can be disabled with `memoryWritesEnabled: false`.
- `memoryAutoInject: true` injects the curated digest once at prompt admission via `session.instructions.entry`; default false.
- The MCP graph remains an additional retrieval backend; it is not used for writes yet.
- No automatic writes: capture and promote are explicit tool calls. TTL candidates are reported, not archived automatically.
- The Desktop memory manager is designed but blocked: `@opencode/plugin` 2.0.27 does not ship the GUI SDK or Vite preset.

Verification: plugin typecheck clean and 9/9 tests pass (`test/istaroc.test.ts`), plus an end-to-end capture/discard smoke test.

The installed `@opencode/plugin` 2.0.27 does not expose `ctx.permission.assert`, although newer docs show it. The permission control is therefore the explicit tool call plus the disable option; a true permission prompt awaits an SDK upgrade.
