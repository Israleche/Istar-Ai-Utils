# Istar IA ecosystem — version 1 (IstarKit)

Status: M0 and M1 implemented and tested on 2026-11-20. This document defines the scope of the *first* ecosystem and deliberately excludes IstarClaw.

The configuration layer is called **IstarKit**. The name separates it from `IstarOC`, the OpenCode utilities plugin, and from IstarClaw, the application product.

## Two versions, two scopes

| Version | What it is | Where it lives | Goal |
|---|---|---|---|
| **V1 — portable setup** | Configs, agents, skills, commands, MCP catalog, instructions and rules that can be applied to any AI coding app | This repository (`Istar-Ai-Utils`) | One perfect, versioned personal configuration usable from OpenCode, Codex, Kilo, Claude Code, Cursor and Aider |
| **V2 — IstarClaw** | A product/application with server, local agent, registry, desktop and web surfaces | `S:\Proyectos\IstarClaw` | A running system, not a config layer |

Work from now on targets V1. IstarClaw stays as-is; only generic documentation was copied from it into `docs/istarclaw/`.

## Principle

`IstarKit/MANIFEST.json` records desired portable state; `Agents/` and `Skills/` own their respective repository content. Adapter inputs can include other sources: the OpenCode generator copies MCP definitions from a configured global file. Edit the owning source rather than generated artifacts, then inspect the output and effective host configuration for drift. Regeneration alone does not guarantee consistency.

## Layers

```text
Istar-Ai-Utils/
├── IstarKit/                # canonical, app-agnostic configuration layer
│   ├── MANIFEST.json        # agents, skills, MCP presets, models, rules, plugins
│   ├── adapters/opencode/   # first adapter
│   ├── adapters/codex/ kilo/ claude-code/ cursor/ aider/
│   │   ├── generate.js
│   │   └── dist/            # generated fragment for review
│   ├── test/                # contract tests: manifest vs live config
│   └── README.md
├── Agents/                  # canonical agent distribution (v6.1.0)
├── Skills/                  # curated portable skills
├── Plugins/IstarOC/         # OpenCode-only utilities plugin (V2 API)
├── docs/                    # architecture and research
└── other component dirs     # MCPs, Editors, Tools, Research, Archive
```

Generator files exist for all six adapters. Their inputs and outputs differ: in particular, the OpenCode generator reads a machine-specific live configuration as well as the manifest. Inspect each generator and its README before use; a generated artifact does not establish live deployment or compatibility. Cursor/Aider conversions remain marked ⚠️ unverified in their READMEs.

## What already exists and maps to IstarKit

| Canonical content | Current location | State |
|---|---|---|
| Agents v6.1.0 | `Agents/` | good base; duplicates in editor setups and archive |
| Portable skills | `Skills/` (6) plus 48 global in `%USERPROFILE%\.config\opencode\skills\` | split across repo and machine; needs one canonical home |
| MCP catalog | `docs/mcp-suite.md` + 17 definitions in global `opencode.json` + 9 project configs | documented but not structured as data |
| Instructions and rules | global `AGENTS.md`, `hooks/post-task-reflection.md`, best-practices doc | prose; needs a canonical machine-readable subset |
| Editor/app configs | `Editors/Istar-VSCode-Setup/`, `Tools/FreeAI-Reference/config/`, global `opencode.json` | app-specific; become adapter outputs |
| Model catalog | `docs/research-log.md` | evidence, not data; needs a maintained allow/deny list |
| Verification ladder | `docs/opencode-best-practices.md` | prose; can feed all adapters |

## Adapter matrix (to be verified against each app's current docs before coding)

| Adapter | Outputs | Existing material |
|---|---|---|
| OpenCode | `opencode.json(c)`, `.opencode/agents/`, `.opencode/skills/`, `cli.json`, per-project overrides | current global config and 9 project configs |
| Codex | `AGENTS.md`, `.codex/` config and marketplace entries | `IstarKit/adapters/codex/` has a generator, installer and README; inspect their actual scope before use |
| Kilo | `.kilo/`, `configs/cli-kilo.jsonc`, editor settings | `Editors/Istar-VSCode-Setup/configs/` and `Archive/Kilocode-Setup/` |
| Claude Code | `CLAUDE.md`, `.claude/settings*.json`, skills | references inside IstarClaw and FreeAI configs |
| Cursor | rules/config files | `Tools/FreeAI-Reference/config/cursor.json` |
| Aider | configuration script/TUI | `Editors/Istar-Aider-Installer/` |

Formats and file names must be confirmed from each tool's live documentation before an adapter is written. Nothing in this document should be treated as verified syntax for Codex, Kilo, Cursor or Aider.

## Role of IstarOC

`IstarOC` is **not** the ecosystem. It is the OpenCode adapter's utility plugin: tools that read the canonical core, report drift, and inject verified runtime context inside OpenCode sessions. Its design is in `istaroc-design.md`. Codex and Kilo will not load it; they consume generated config files instead.

The IstarKit manifest gives IstarOC one stable input instead of scraping several app configs.

## Drift and contract tests

Each adapter should have a test that asserts:

1. Every canonical agent ID appears in the adapter output.
2. Every canonical skill ID is either emitted or explicitly marked hidden for that app.
3. MCP presets map to the correct per-task server set.
4. No secret value or absolute machine path is written into a generated file (except explicit per-user paths that are templated).
5. Dead model IDs from the IstarKit manifest are absent.

A `tools/istar-doctor` script can run the same checks across all installed app configs and report drift.

## Milestones

| Milestone | Deliverable | Exit criterion |
|---|---|---|
| M0 | IstarKit manifest with agents, curated skills, MCP catalog, model allow/deny list and rules | **Done** — 33 agent IDs, 11 curated skills, 17 MCP servers, 11 contract checks |
| M1 | OpenCode adapter + generator script | **Done** — generated fragment validates against the installed schema; it is review-only and never overwrites live config |
| M2 | IstarOC P0 server tools (`config_doctor`, `runtime_context`, `setup_inventory`, `secret_guard`) | **Done** — plugin active, typecheck + 5 tests pass; TUI/RPC deferred |
| M3 | Codex and Kilo adapters + contract tests | **Done** — generators + 10 passing assertions; JSON shims (Codex needs TOML conversion) |
| M4 | Claude Code, Cursor and Aider adapters | **Done** — generators + 15 passing assertions; Cursor/Aider file-format conversion ⚠️ unverified |

## Non-goals

- Porting or merging IstarClaw into this repo.
- Automatic secret synchronization across apps.
- Replacing each app's native config UI; adapters generate files, users can inspect them.
- Publishing packages to npm until the local setup is stable.

## Decisions taken

1. Name: **IstarKit** for the configuration layer; the repository stays `Istar-Ai-Utils`, and `IstarOC` remains the OpenCode plugin.
2. Skills: curated subset in the manifest (11 visible), the rest hidden locally or left as machine config. No bulk copy of all 48 global skills.
3. Generation: copies written to a reviewable `dist/` directory; no symlinks and no automatic overwrite of live config.
4. Adapters: generator files exist for six hosts; implementation and verification differ by host.
5. Model preferences: centralized in `IstarKit/MANIFEST.json` with explicit alive/dead lists.

See `istaroc-design.md`, `opencode-setup.md`, `mcp-suite.md`, `skills-suite.md` and `research-log.md` for the underlying evidence.

## Deployed state — the three Istar hosts (snapshot 2026-12-02)

All three apps now carry the Istar ecosystem. The MANIFEST lists **35 agents**
(the two web specialists `IstarWebCode` + `IstarSubWebCode` were added 2026-12-02);
the OpenCode global source directory is the body-of-truth for agent prompts, and
every other host is kept in lockstep by the tools below.

| Host | Agent location | Skills | MCP posture | Notes |
|---|---|---|---|---|
| **OpenCode** (primary) | `C:\Users\Isra\.config\opencode\agents\` (35 `.md`, `default_agent: IstarCode`, `IstarSub*`/Fast/Heavy hidden) | 48 global in `.config/opencode/skills` + 33 curated in repo `Skills/` | 5 of 17 live servers ON (`firecrawl`, `context7`, `memory`, `tavily`, `exa`); 12 carry `"disabled": true`; `browse` is native to Code Mode, not an MCP server. Providers: NIM + local Yuca/ACARUS — **not** FableAI yet | IstarOC plugin loaded from this repo (`Plugins/IstarOC`, path fixed 2026-12-02). Sync mirror `S:\Sync\opencode\config\` auto-follows the live config |
| **Codex** | `C:\Users\Isra\.codex\agents\` (35 `.toml`, hidden ones as comment lines) via `node IstarKit/adapters/codex/install.js` | `~/.agents/skills` (33 curated copied; dir holds 76 total) | 5 of 19 ON: `context7`, `exa`, `firecrawl`, `memory`, `tavily` (MANIFEST `always_on`). `config.toml` truncated at the `# ---- Istar setup` marker — idempotent | Model `gpt-6.1-terra`, approval never, sandbox danger-full-access. 18 prompts in `~/.codex/prompts` |
| **Claude** (app 3P + CLI, FableAI gateway) | `C:\Users\Isra\.claude\agents\` (35 `.md`, `model:` pinned: haiku for IstarFast/IstarRead/doc-writer/explore/general, opus for Istar/IstarHeavy/IstarSub/IstarThink, rest inherit) | same 33 curated via the junction below | 4 gateway MCPs + project MCPs from this repo | Inference through the FableAI 3P profile; `$500` budget guarded in `statusline.js` |

### Load-path discovery: istar-pack is a junction

`~/.claude/local-marketplace/plugins/istar-pack/agents` is a **directory
junction to `~/.claude/agents`** (same for `commands`/`skills` where applicable).
Both load paths (top-level `~/.claude` and the istar-pack plugin) therefore
resolve to the *same physical files*: there is one canonical copy, no
per-file lockstep needed on the Claude side. Editing `~/.claude/agents/*.md`
updates the plugin copy automatically.

### Lockstep and drift tooling

| Tool | Where | What it does |
|---|---|---|
| `IstarKit/adapters/codex/install.js` | repo | Idempotent Codex deploy from MANIFEST: agents `.toml`, skills, prompts, MCP block in `config.toml`; `--dry-run` supported |
| `scripts/sync-istar-agent.js` | repo | Replaces the *Istar* operating-prompt body in all 6 copies (claude top-level, istar-pack junction, repo canonical, OpenCode, sync mirror, Codex toml), preserving each file's frontmatter; `--check` mode |
| `scripts/gen-claude-web-agents.js` | repo (new 2026-12-02) | Generates the two Claude-side web agents from the OpenCode source with Claude frontmatter (`name`/`description`/`model: inherit`); body kept byte-identical; `--check` mode |
| `C:\Users\Isra\.claude\scripts\drift-check.js` | machine | Read-only: OpenCode-source agents not in MANIFEST; Codex `.toml` bodies vs source `.md`; Claude `.md` bodies vs source. Last run: 35/35 in sync both, 0 extra |
| `C:\Users\Isra\.claude\scripts\list-codex-mcp.js` / `dedup-codex-banners.js` | machine | Inspect/repair the Codex `config.toml` MCP block and banner accumulation |
| `C:\Users\Isra\.claude\statusline.js` | machine | Renders `💰 $used/$500` from `istar-budget.json` + per-session ledger; yellow ≥50 %, red ≥80 % |

Verification contract: `node IstarKit/test/manifest.test.js` (12 checks) +
`drift-check.js` must pass before committing any MANIFEST/agent change.

### Still open

- **OpenCode → FableAI** and **`claude` CLI → FableAI** need a new, visible
  FableAI API key (the existing one is DPAPI-locked and not extractable).
- Nested repo `Agents/` (`github.com/Israleche/Istar-Agents`, public): commit
  `3c81e77` (Istar prompt unification) is local-only; push is the owner's call.
- An external `sync.ps1` (IsraPC+IsraLT union, not in any repo) may re-accumulate
  Codex config banners on its next run; `dedup-codex-banners.js` repairs it.
- End-to-end billed request through the FableAI gateway remains unverified.
