---
name: istar-ops
description: "Routes live Istar-ecosystem inventory questions on this machine: what exists or runs, and which agent, skill, or tool to use for Istar things (IstarKit, IstarOC, agents, skills, MCP tools, models, memory, IstarClaw). Use when inspecting the current setup, choosing a model or agent, or finding the owning component. Not for building or debugging an MCP server (→mcp), Anthropic API usage (→claude-api), or creating or editing a SKILL.md (→skill-authoring)."
---

# Istar operations

Entry point for the hub and its related components. Consult the actual host and workspace before treating an inventory as current.

## Route by question

| Question | Read |
|---|---|
| Which model or provider should I use? | `references/istar-ops/SKILL.md` § Live inspection workflow, step 2 (models) |
| Which MCP server exposes this capability? | `references/istar-ops/SKILL.md` § Sources and boundaries, "MCP and browser capabilities" (`docs/mcp-suite.md`, `MCPs/`, root `opencode.json`) |
| Which agent should I delegate to? | `references/istar-ops/SKILL.md` § Live inspection workflow, step 4 (delegation; `Agents/README.md`, `Agents/agents/`) |
| Where is the canonical config, memory, or skills root? | `references/istar-ops/SKILL.md` § Sources and boundaries ("Desired portable configuration", Memory, Skills and house format rows) |
| Which component owns an Istar ecosystem task? | `references/istar-ops/SKILL.md` § Sources and boundaries (component index table) |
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
