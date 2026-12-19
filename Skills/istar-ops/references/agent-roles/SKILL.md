---
name: istarclaw-agent-runtime
description: "IstarClaw agent runtime orientation: locate the application workspace, preserve plan, risk, tool and response boundaries, and discover the host's agents and permissions instead of assuming OpenCode parity."
---

# IstarClaw agent runtime

IstarClaw is a separate application. Locate its actual workspace before acting;
the hub's `docs/istarclaw/` is a historical snapshot, not its live source.
Read that workspace's applicable `AGENTS.md`, `docs/PROJECT_CONTEXT.md`, and
relevant current code and documentation. If the workspace is unavailable, say so
rather than inferring its current architecture from the snapshot.

For work on the local agent, start with `manager/agent/` and
`docs/agente-local/arquitectura-agente-local.md`; consult
`docs/agente-local/seguridad-agente-local.md` for permissions and risk, and
`docs/agente-local/api-rest.md` for API contracts. Verify that paths and
implementation still match before relying on them.

Preserve the plan, risk classification, tool execution and response boundaries.
Do not weaken permission, audit or authentication checks to make a demo pass.
Keep secrets out of logs, prompts and commits. Use the smallest change in the
owning module and update existing docs when behavior or contracts change.

For role-based work, discover the host's current agents and permissions first.
An agent distribution's role names are not evidence of runtime availability.
OpenCode-only provider assumptions, commands or tools do not automatically
apply to another host.
