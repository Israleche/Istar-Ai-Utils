# MCP suite

State verified on 2026-11-20 with OpenCode v2.0.27. This document describes the MCP layer; `opencode-setup.md` is the short inventory of the whole configuration.

## Live state

17 servers are configured globally. Five connect in every session:

| Server | Type | Tools visible | Purpose |
|---|---|---:|---|
| `context7` | local (`npx @upstash/context7-mcp`) | 2 | Library documentation before writing against an API |
| `memory` | local (`npx @modelcontextprotocol/server-memory`) | 9 | Knowledge graph: entities, relations, observations |
| `firecrawl` | remote (`mcp.firecrawl.dev`) | 3 | Web search, scrape and document parsing; hosted keyless |
| `exa` | remote (`mcp.exa.ai`) | 2 | Semantic web search and page reading |
| `tavily` | remote (`mcp.tavily.com`) | 5 | Research with extract/crawl; key from `secrets/tavily.key` |

The browser namespace (45 tools) is native to Code Mode, not an MCP server; it has no configuration switch and its availability follows the desktop client session.

The other 12 are defined with `disabled: true`: `chroma-mcp`, `filesystem`, `sequential-thinking`, `playwright`, `fetch`, `cloudflare`, `oci-jopsis`, `oci-oracle`, `github`, `android`, `godot-mcp`, `godot-mcp-toolkit`.

## Configuration shape (V2)

```jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "timeout": { "startup": 60000, "catalog": 60000 },
    "servers": {
      "example": {
        "type": "local",
        "command": ["npx", "-y", "example-mcp"],
        "environment": {},
        "disabled": false,
        "timeout": { "catalog": 120000, "execution": 120000 }
      }
    }
  }
}
```

Rules learned from the official docs and the installed schema:

- Native V2 is `mcp.servers.<name>`. Top-level `mcp.<name>` and `enabled: true|false` are deprecated V1 forms.
- Use `disabled: true` to keep a server configured but disconnected. `enabled: false` is not the V2 field.
- `timeout` is an object with `startup`, `catalog` and `execution`; a numeric timeout is V1 and fails schema validation. Global `mcp.timeout` supplies defaults; a per-server object overrides them.
- A local server needs `type: "local"` plus `command`; a remote one needs `type: "remote"` plus `url`. OAuth config uses snake_case (`client_id`, `callback_port`, ...).
- `codemode` defaults to true: tools are reached from `execute` as `tools.<server>.<tool>`. A server with `codemode: false` lists its tools directly in the model prompt.
- Secrets go through `{env:VAR}` or `{file:path}` substitution. OAuth credentials are stored outside the configuration; sign in through `/mcps`, not by pasting tokens into config.
- Tools can be hidden with permission rules: `{ "action": "<server>_*", "resource": "*", "effect": "deny" }`.

## Project overrides

A project file `<project>/.opencode/opencode.json` merges over global config. A project definition with the same server name **replaces the entire server object**, so it must repeat `command`, `environment`, `url`, `timeout` and `disabled` as needed. Different names are merged.

Current per-project enablement:

| Project | Added servers |
|---|---|
| `IstarClaw` | `sequential-thinking`, `chroma-mcp` |
| `Istar-Ai-Utils/Tools/FreeAI-Reference` | `sequential-thinking`, `chroma-mcp` |
| `Istar-SondaTools`, `IstarVPN`, `IstarPass`, `Istar-Applet` | none beyond the five global |
| `Istardroid` | `android` |
| `IstarDeploy-ACARUS` | `oci-jopsis`, `oci-oracle` |
| `Istar-SM63` | `godot-mcp`, `godot-mcp-toolkit` |

`yuca` is a provider (local Ollama at `localhost:11434`), not an MCP server, and belongs in `providers`.

## Why this split

The audit measured 28,838 tool calls in 315 sessions: shell and file tools dominate, while research is done mostly with built-in `websearch`/`webfetch`. Keeping 17 servers connected would add tool catalogues at every model step without evidence of use. Five are always on because documentation, memory and web research are recurring needs; the rest are enabled only where the task requires them. `filesystem`, `fetch` and `cloudflare` were deliberately left disabled as redundant or oversized (Cloudflare exposes thousands of tools).

## Troubleshooting

- `opencode mcp list` reads global configuration only. From a project directory it can print "No MCP servers configured" even when a project file exists; use `opencode debug config` to confirm discovery.
- On first boot a probe may report a timeout before `npx`/`uvx` finishes starting a server; that is not proof the server is broken.
- Config changes reload automatically; `opencode plugin` and `/reload` can force a full reload.
- Do not put raw API keys in `opencode.json`; the config file is synced and versioned.

## Verification commands

```powershell
opencode mcp list
opencode debug config
powershell -NoProfile -ExecutionPolicy Bypass -File '%USERPROFILE%\.config\opencode\scripts\validate-config.ps1'
```

Source: `https://opencode.ai/docs/mcp-servers/`, `https://opencode.ai/docs/config/`, local `scripts/schema/opencode-schema.json`.
