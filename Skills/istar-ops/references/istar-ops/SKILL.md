---
name: istar-ecosystem-map
description: "Index of the Istar ecosystem: where each hub component lives and which source is authoritative for boundaries, host routing and live inspection."
---

# Istar ecosystem map

Paths below are relative to the hub root, not to this reference. Find the hub
from the current workspace; do not assume a machine-specific absolute path.
This map is an index, not proof that a component is installed or connected.
When sources disagree, rank them: live host state > manifest > dated docs >
archive. The hub's own `README.md` tree and `docs/ROADMAP.md` register are the
slow-moving picture; verify any path before quoting it.

## Sources and boundaries

| Need | Start here | Boundary |
|---|---|---|
| Hub layout, docs index and live register | `README.md`, `docs/README.md`, `docs/ROADMAP.md` | Hub inventory; historical documents can lag current files. |
| Desired portable configuration | `IstarKit/MANIFEST.json`, `IstarKit/README.md` | Manifest describes desired state, not live availability. Inspect actual adapters under `IstarKit/adapters/`; generated artifacts need review and do not prove deployment. |
| Agents | `Agents/README.md`, `Agents/agents/`, manifest `agents` | Distribution roles and host runtime IDs need not match. Use only agents exposed in the current session. |
| Skills and house format | `Skills/README.md`, `Skills/`, `IstarFormat/` | Use the active skill catalog. House-format work splits: `istarformat` for the framework, `istar-code-format` for code format, TUIs and banners. |
| MCP and browser capabilities | `docs/mcp-suite.md`, `MCPs/`, root `opencode.json` | The dated inventory and manifest are not connection status. Discover available tools in the current session. |
| OpenCode utilities | `Plugins/IstarOC/README.md`, `docs/istaroc-design.md` | IstarOC is a plugin, not the entire ecosystem; tool availability depends on the running host. |
| Memory | `docs/istar-memory-architecture.md`, `IstarKit/memory/MEMORY.md`, `Plugins/IstarOC/README.md` | Indexed files, the optional MCP graph and host-specific memory are distinct; inspect the active configuration and write gates before mutation. |
| Other components | `Editors/`, `Tools/`, `Research/`, `Archive/` | Inspect each component's README; archive material is historical. |
| IstarClaw | `Skills/istar-ops/references/agent-roles/SKILL.md` | Separate application, not an IstarKit adapter. Hub `docs/istarclaw/` is a historical copy. |

## Route by host

Adapters live under `IstarKit/adapters/`, one directory per host; an adapter is
configuration input, not proof of installed integration.

| Host | Starting point | Live check |
|---|---|---|
| OpenCode | Root `opencode.json`, `docs/opencode-root.md`, `IstarKit/adapters/opencode/`, `docs/opencode-setup.md` | Inspect the effective host configuration, project overrides and current session tools. |
| Codex | `IstarKit/adapters/codex/` and that adapter's README | Inspect the current session and effective Codex configuration; do not infer OpenCode parity. |
| Other supported adapters | The matching directory in `IstarKit/adapters/` | Read its README and verify the host's current documentation and effective configuration. |
| IstarClaw | `Skills/istar-ops/references/agent-roles/SKILL.md` | Inspect the application's own workspace and runtime separately. |

## Live inspection workflow

1. Identify the active host, workspace and applicable instructions. Read its
   effective configuration and project overrides without revealing credentials.
   Configuration paths and merge behavior vary by host.
2. For models, inspect the current runtime catalog and capability requirements.
   Keep the session model unless a capability gap or live failure warrants a
   change; do not treat manifest allow/deny lists or historical inventories as
   current health. A status code alone does not establish permanent model death.
3. For MCP or native tools, discover the actual session catalog and inspect
   connection status before diagnosing. Distinguish configured, enabled,
   connected and usable. Consult the host's current documentation for syntax.
4. For delegation, inspect the host's available agents, descriptions and
   permissions. Select by task and ownership; a role in a distribution is not
   necessarily invocable here. Do not delegate trivial work or overlapping edits.
5. For memory, first identify the store and current write policy. Never persist
   credentials, personal data or transient task state. Do not assume that
   the graph, indexed files and host-specific memory are interchangeable.
6. For hub configuration changes, edit the owning canonical source, inspect
   generated output rather than hand-editing it, and use component-specific
   tests. Do not apply generated configuration to a live host implicitly.

Close every inspection by separating what you verified live (session tools,
host configuration, running process) from what you only read (manifest, docs,
archive), citing `path:line` for each claim. For transient 429 or 5xx failures,
retry at most once when appropriate, then inspect available compatible options
or report the blocker. Never send secrets or private project material to
another provider without authorization.
