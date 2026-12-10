# AGENTS.md - Istar AI Utils hub

Navigation for agents working in this hub. The global agent rules (scope,
verification V1-V6, git, memory) live in the user's OpenCode configuration;
this file only maps the repository, so a session can find the owning component
without guessing.

## Where things live

| Area | Path | Read first |
|---|---|---|
| House format: code, TUI, web, design | `IstarFormat/` | `IstarFormat/AGENTS.md` |
| Curated skills (35) | `Skills/` | `Skills/README.md` |
| Agent distribution | `Agents/` | `Agents/AGENTS.md` |
| Portable configuration layer | `IstarKit/` | `IstarKit/README.md` and `IstarKit/MANIFEST.json` |
| OpenCode plugins and memory | `Plugins/` | `Plugins/IstarOC/README.md` |
| Istar-Control panel plugin (MCP companion, registered in `opencode.json`) | `Plugins/istar-control-panel/` | `Plugins/istar-control-panel/README.md` |
| MCP servers | `MCPs/Istar-Control/` | its `README.md` |
| Editor setups | `Editors/` | each project's `README.md` |
| Reference tools | `Tools/FreeAI-Reference/` | its `AGENTS.md` |
| Model research: Neuron project (own tests) | `Research/` | `Research/Neuron/README.md` and `Research/Neuron/pyproject.toml` |
| Hub documentation | `docs/` | `docs/README.md` |
| Hub tooling: hub verification, agent sync and generators | `scripts/` | `scripts/verify.ps1` |
| Historical material | `Archive/` | `Archive/README.md` |

## Related repositories

Sibling projects live next to this hub in the projects directory
(`S:\Proyectos` on this machine), for example `../IstarClaw`:

- **IstarClaw** (`../IstarClaw`) - the application product: Tauri client,
  FastAPI server, portal, player and local agent. Read its `AGENTS.md` first;
  it documents a security incident on its VPS, and the standing rule is not to
  reconnect to that VPS or reuse its credentials.
- **Istardroid, Istar11, Istar ColorScreen, Istar Periphrals, IstarSound,
  IstarScripts, Istar Games/Istar-SM63** - sibling apps that consume these
  skills, formats and agents.
- `Claude-Council/`, `UFO/` and `AgentsWorkSpace/` are working copies kept
  inside the hub (ignored or untracked on purpose).

## Before changing anything

1. Read the owning component's `AGENTS.md` or `README.md`.
2. Run its checks: `IstarFormat/Test-RepoDocs.ps1`,
   `Skills/validate-skills.ps1`, `node IstarKit/test/manifest.test.js`,
   typecheck plus tests in `Plugins/IstarOC`, and ruff plus pytest in
   `MCPs/Istar-Control`.
3. Keep documentation and code consistent in the same change.
- Estado vivo, decisiones y roadmap: `docs/ROADMAP.md` — leer antes de cambios estructurales.
