---
name: istar-ops
description: "Routes live Istar-ecosystem inventory questions on this machine: what exists or runs, and which agent, skill, or tool to use for Istar things (IstarKit, IstarOC, agents, skills, MCP tools, models, memory, IstarClaw). Use when inspecting the current setup, choosing a model or agent, or finding the owning component. Not for building or debugging an MCP server (→mcp), Anthropic API usage (→claude-api), creating or editing a SKILL.md (→skill-authoring), or house-format/code-format work (→istarformat, →istar-code-format)."
---

# Istar operations

Router for the hub and its related components. Consult the actual host and
workspace before treating any inventory as current; the full map lives in
`references/istar-ops/SKILL.md`.

## Route by question

| Question | Start with |
|---|---|
| Which model or provider should I use? | `docs/opencode-setup.md` (§ Models and providers), then the live session catalog |
| Which MCP server exposes this capability? | `docs/mcp-suite.md`, `MCPs/` and root `opencode.json`, then the session tool catalog |
| Which agent should I delegate to? | `Agents/README.md` and `Agents/agents/`, then the agents invocable in this session |
| Where is the canonical config, memory or skills root? | `IstarKit/MANIFEST.json` (config), `docs/istar-memory-architecture.md` (memory), `Skills/README.md` (skills) |
| Which component owns an Istar ecosystem task? | `references/istar-ops/SKILL.md` § Sources and boundaries |
| How is IstarClaw's agent runtime structured? | `references/agent-roles/SKILL.md` |

## Rules

- Inspect the live runtime before trusting a saved model list; model IDs and providers change.
- Prefer the session model; override only for a capability gap or a live failure. For transient 429/5xx, retry at most once, then inspect available compatible options or report the blocker.
- Never send secrets or proprietary material to a new provider without explicit approval, and never expose credentials while inspecting configuration.
- Verify every path you quote; prefer `path:line` evidence over prose.

## Gotchas

- Manifest ≠ live availability: `IstarKit/MANIFEST.json` can list an adapter, agent or MCP server this host never loaded.
- Dated inventories lag: re-check counts and model names in the session before quoting `docs/mcp-suite.md` or `docs/opencode-setup.md`.
- Distribution role names in `Agents/` need not match a host's runtime agent IDs.
- Memory is layered: indexed files, the optional MCP graph and host-specific stores are not interchangeable.
- House-format work splits: `istarformat` covers the framework, `istar-code-format` covers code format, TUIs and banners.

## References

- `references/istar-ops/SKILL.md` - ecosystem map: sources and boundaries, host routing, live inspection.
- `references/agent-roles/SKILL.md` - IstarClaw agent runtime: planner, tools, memory, security.
