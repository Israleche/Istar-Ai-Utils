# Documentation index

Start here when returning to the repository after time away.

| Document | What it answers |
|---|---|
| [`ROADMAP.md`](ROADMAP.md) | Live register of ecosystem status, decisions and pending work; read before structural changes |
| [`agent-compass.md`](agent-compass.md) | Compact ecosystem compass loaded as a global instruction in every session: where the hub's skills, agents, house format and docs live, and the working rules that apply everywhere |
| [`claude-desktop-3p.md`](claude-desktop-3p.md) | How the Windows Claude Desktop app runs without a claude.ai account: FableAI gateway, pinned models, managed MCP servers, skills junction, ported agents and commands, plugins and troubleshooting |
| [`opencode-setup.md`](opencode-setup.md) | What is actually configured right now: models, MCP servers, plugins, skills, agents, permissions and verification commands |
| [`opencode-root.md`](opencode-root.md) | Block-by-block explanation of the tracked root `opencode.json` (`$schema`, `skills`, `plugins`, `mcp`) with a top-level key checklist (R11) |
| [`skills-global-inventory.md`](skills-global-inventory.md) | Drift inventory of the global OpenCode skills (`~/.config/opencode/skills`, 48) vs the hub set (39): hashes, per-skill classification stay/migrate-candidate (R15) |
| [`istar-opencode-plugin.md`](istar-opencode-plugin.md) | What an OpenCode v2 plugin can do, what was built before (V1 runtime context and the V2 control panel), and the proposed unified manager |
| [`reorganization.md`](reorganization.md) | Which folders were moved here, which versions are canonical, where the duplicates went and how to reverse a move |
| [`mcp-suite.md`](mcp-suite.md) | All 17 MCP servers, V2 configuration shape, per-project overrides and troubleshooting |
| [`skills-suite.md`](skills-suite.md) | Skill inventory, visibility controls, overlaps and candidates under evaluation |
| [`istar-format.md`](istar-format.md) | Canonical IstarFormat component: contract, PS1/TUI/web rules and integration with IstarKit |
| [`opencode-best-practices.md`](opencode-best-practices.md) | V2 migration table and the working rules distilled from this setup |
| [`research-log.md`](research-log.md) | Measurements, catalog findings, plugin comparisons, conflicts and sources |
| [`istaroc-design.md`](istaroc-design.md) | Analysis and feature catalog for the IstarOC utilities plugin (V1 runtime-context + new utilities), with a first-slice recommendation |
| [`../Plugins/IstarOC/README.md`](../Plugins/IstarOC/README.md) | Tool reference and develop commands for the implemented plugin |
| [`istar-ai-ecosystem.md`](istar-ai-ecosystem.md) | Architecture for the portable V1 ecosystem: canonical IstarKit plus per-app adapters; IstarClaw is explicitly out of scope |
| [`memory-systems.md`](memory-systems.md) | How ChatGPT, Gemini, Claude and the MCP memory server handle memory, and the proposed Istar memory layers |
| [`istar-memory-architecture.md`](istar-memory-architecture.md) | Session injection, agent responsibilities, inbox/curated/archive flow and the Desktop memory manager proposal |
| [`istarclaw/`](istarclaw/) | 49 reusable IstarClaw documentation files (42 Markdown + 7 JSON) and tool cards, copied verbatim; start at [`index-istarclaw.md`](istarclaw/index-istarclaw.md) |

## Reading order

1. Root [`README.md`](../README.md) for the layout and working conventions.
2. This index to pick a topic.
3. `reorganization.md` if a path looks unfamiliar — most old `S:\Proyectos\<name>` locations are listed there with their new destination.

`docs/istarclaw/` is a historical snapshot. Its benchmark notes describe older OpenCode MCP syntax; use `opencode-setup.md` for the current setup.
