# Istar-Ai-Utils

Single hub for everything built around AI tooling: MCP servers, OpenCode plugins and skills, agent distributions, editor setups, model research, and reference material.

```text
Istar-Ai-Utils/
├── Agents/                     # Canonical Istar agent distribution (v6.1.0)
├── AgentsWorkSpace/            # Multi-agent coordination workspace for IstarFormat work
├── Archive/                    # Historical copies, superseded projects and V1 plugin
├── Claude-Council/             # Local checkout of the council skill's project
├── docs/                       # Setup inventory, plugin design, reorganization log
├── Editors/                    # VS Code / Kilo / Copilot setup and Aider installer
├── IstarFormat/                # Canonical house format: TUIs, web, Frontend, ECO theme
├── IstarKit/                   # Canonical, app-agnostic configuration layer
├── MCPs/                       # Model Context Protocol servers
│   └── Istar-Control/
├── Plugins/                    # Active OpenCode plugins
│   ├── istar-control-panel/    # V2 observer plugin
│   └── IstarOC/                # V2 utilities + IstarMemory plugin
├── Research/                   # Model research
│   └── Neuron/
├── scripts/                    # Hub tooling: agent sync, Claude web agents, verify.ps1
├── Skills/                     # Curated skill set (37 skills)
├── Tools/                      # Reference tools
│   └── FreeAI-Reference/
├── UFO/                        # Local Microsoft UFO checkout (computer-use MCP)
└── opencode.json               # Project-scoped OpenCode configuration
```

## Layout

| Path | Content | Origin |
|---|---|---|
| `MCPs/Istar-Control/` | Windows desktop + browser control MCP server | original hub component |
| `Plugins/istar-control-panel/` | Read-only V2 activity surface for that MCP | original hub component |
| `Archive/Plugins/OpenCode-Runtime-Context/` | V1 runtime-context plugin, kept as a design reference | `S:\Proyectos\OpenCode-Runtime-Context` |
| `IstarKit/` | Canonical manifest, OpenCode adapter and contract tests for the portable configuration layer | created here |
| `IstarFormat/` | Canonical house format (AGENTS.md, encyclopedias, PS1/Web examples, Frontend design system); verified with its own `Test-RepoDocs.ps1` | merged 2026-11-30 from `S:\Proyectos\Istar-Format` (git subtree) |
| `Agents/` | Deterministic Markdown agents, canonical v6.1.0 | flattened 2026-12-09 from `S:\Proyectos\Istar-Agents` (git subtree in hub) |
| `Editors/Istar-VSCode-Setup/` | Canonical VS Code + Kilo + Copilot BYOK setup | `S:\Proyectos\Istar-VSCode-Setup` |
| `Editors/Istar-Aider-Installer/` | PowerShell TUI installer for Aider | `S:\Proyectos\Istar-Aider-Installer` |
| `Tools/FreeAI-Reference/` | Free coding-agent reference, validation scripts and data | `S:\Proyectos\Istar-FreeAI` |
| `Research/Neuron/` | Istar Neuron open-weight LLM foundation | `S:\Proyectos\Istar-AI\Neuron` |
| `scripts/` | Hub tooling: Istar agent sync, Claude web agent generation, and `verify.ps1` (one command for the hub checks) | maintained here |
| `Skills/` | Curated skill set: 37 skills | curated |
| `AgentsWorkSpace/` | Coordination notes, agent logs and reservations for IstarFormat work | local folder ignored by git (unversioned coordination drafts) |
| `Claude-Council/` | Local checkout of the multi-model council project used by the `council` skill | local clone |
| `UFO/` | Local Microsoft UFO checkout backing the computer-use MCP and SM63 presets | `github.com/microsoft/UFO` (local clone) |
| `docs/istarclaw/` | Reusable IstarClaw documentation and tool cards (copies) | `S:\Proyectos\IstarClaw` |
| `Archive/` | `istar-code-agent` Git history, Kilocode and BYOK clones, duplicate docs, caches | consolidated |
| `docs/` | Setup inventory, plugin design notes and move log | maintained here |

## Documentation

- [`docs/README.md`](docs/README.md) — documentation index and reading order.
- [`docs/opencode-setup.md`](docs/opencode-setup.md) — live global/project configuration, models, MCP servers, plugins, skills, agents, memory and verification.
- [`docs/claude-desktop-3p.md`](docs/claude-desktop-3p.md) — Claude Desktop on 3P: FableAI gateway, pinned models, managed MCP servers, skills junction and troubleshooting.
- [`docs/istar-opencode-plugin.md`](docs/istar-opencode-plugin.md) — plugin capabilities, prior V1/V2 work and the proposed `Istar-Opencode` manager.
- [`docs/reorganization.md`](docs/reorganization.md) — what was moved, what was split, duplicate decisions and how to reverse a move.
- [`docs/mcp-suite.md`](docs/mcp-suite.md), [`docs/skills-suite.md`](docs/skills-suite.md), [`docs/opencode-best-practices.md`](docs/opencode-best-practices.md) and [`docs/research-log.md`](docs/research-log.md) — the full MCP/skill suite, the distilled best practices and all research evidence.
- [`docs/istar-ai-ecosystem.md`](docs/istar-ai-ecosystem.md) — the portable V1 ecosystem: canonical `core/` sources and one adapter per AI app.
- [`docs/istaroc-design.md`](docs/istaroc-design.md) — the proposed `IstarOC` utilities plugin, the OpenCode adapter's helper, absorbing the V1 runtime-context idea.
- [`docs/istarclaw/`](docs/istarclaw/) — 49 reusable IstarClaw documentation files copied from IstarClaw (42 Markdown + 7 JSON), with `index-istarclaw.md` as its original index.
- [`scripts/verify.ps1`](scripts/verify.ps1) — one command for the hub checks (7 checks by default; `-Full` runs 21). The header of `scripts/verify.ps1:9-104` is the single source for what each level (`-Only`/`-Full`) runs; do not re-enumerate the levels here.

## OpenCode configuration

`opencode.json` is project-scoped and reversible. It registers the `istar-control` MCP server (using the repository's virtual environment), the `istar-control-panel` plugin, and `Skills/` as an additional skill source. The MCP command uses absolute paths, so it must be updated if the repository moves. Remove an entry to disable that component.

## Working conventions

- Every component keeps its own tests and documentation.
- Public surfaces are English: tool descriptions, plugin copy, and READMEs.
- Security-sensitive behaviour (physical input, capture, subprocess execution) is implemented in the component itself rather than delegated to shell commands.
- CI runs five jobs on pushes to `main`/`master` and on pull requests, each closing on `scripts/verify.ps1 -Only <level>`: `istarkit` (pinned IstarKit synthetic generator regressions on Ubuntu), `istar-control` (compileall, ruff + pytest on Windows), `istar-control-panel` and `istaroc` (tsc + `node --test` on Ubuntu), and `istarformat` (repo-docs self-check, skill validation, web assets sync, Design Lab check, Python lint and skill tests on Windows, deliberately without the IstarKit contract tests, which run only in the local default/`hub`/`-Full` levels); see `.github/workflows/ci.yml`.
- Deduplicate by copying the canonical version and archiving the older one; do not delete history.
- `istar-code.md` v6.1.0 under `Agents/` is the canonical kernel. Older v5/8-layer copies remain in `Editors/` and `Archive/` for reference.
