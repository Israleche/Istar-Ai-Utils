---
name: istar-ops
description: "Route questions and work across the Istar ecosystem: IstarKit, IstarOC, agents, skills, MCP tools, models, memory, and IstarClaw. Use when inspecting the setup, choosing a model or agent, debugging an MCP, or changing agent runtime behavior."
---

# Istar operations

Entry point for the hub and its related components. Consult the actual host and workspace before treating an inventory as current.

## Route by question

| Question | Read |
|---|---|
| Which model or provider should I use? | `references/istar-ops/SKILL.md` |
| Which MCP server exposes this capability? | `references/istar-ops/SKILL.md` |
| Which agent should I delegate to? | `references/istar-ops/SKILL.md` |
| Where is the canonical config, memory, or skills root? | `references/istar-ops/SKILL.md` |
| Which component owns an Istar ecosystem task? | `references/istar-ops/SKILL.md` |
| How is IstarClaw's agent runtime structured? | `references/agent-roles/SKILL.md` |

## Rules

- Inspect the live runtime before trusting a saved model list. Model IDs and providers change.
- Prefer the session model. Override only for a capability gap or a live failure.
- For transient 429/5xx, retry at most once when appropriate, then inspect available compatible options or report the blocker.
- Never send secrets or proprietary material to a new provider without explicit approval.
- Distinguish desired manifest state, dated documentation and live runtime state. Verify paths; never expose credentials while inspecting configuration.

## References

- `references/istar-ops/` — environment map: models, MCP servers, agents, commands, memory.
- `references/agent-roles/` — IstarClaw agent architecture: planner, tools, memory, security, runtime.
