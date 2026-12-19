---
name: mcp
description: "Builds, configures, or debugs generic MCP servers and protocol/tool surfaces: discovery, evaluation, health checks, FastMCP or TypeScript implementation, and tool-schema design. Use when adding tools to an agent, debugging an MCP server that does not respond, integrating an external API as MCP, or designing tool schemas. Not for Istar-ecosystem inventory questions — what exists or runs on this machine (→istar-ops)."
---

# MCP servers

Reuse a healthy server before building one; build one only when the API and tool surface are clear.

## Route by need

| Need | Read |
|---|---|
| Discover, evaluate, install, or health-check an MCP server | `references/curator/SKILL.md` |
| Build a new MCP server in Python (FastMCP) or TypeScript | `references/builder/SKILL.md` |

## Workflow

1. Define the capability the agent actually needs.
2. Check for an existing server; verify its health, maintenance, and permissions.
3. Configure with the least privilege and no embedded secrets.
4. If building: design a small, orthogonal tool surface with typed inputs and useful errors.
5. Test each tool with a real call, including the failure path.
6. Document the server, its auth, and its limits.

## Rules

- One capability per server; avoid mega-servers.
- Tool names and descriptions are the API the model sees; make them unambiguous.
- Never log or commit credentials.
- Return structured, bounded output; paginate large results.
- Fail with an actionable error, not a stack trace.
- Pin versions and record how to update.

## References

- `references/curator/` — registry, evaluation, health checks, configuration.
- `references/builder/` — MCP server design and implementation.

