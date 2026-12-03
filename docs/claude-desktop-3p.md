# Claude Desktop on 3P (FableAI gateway)

How the Windows Claude Desktop app is configured on this machine: no claude.ai
account, inference through the FableAI gateway, local MCP servers attached.

Verified against Claude Desktop `18.19841.1.0` on 2026-12-02.

## Why 3P

The app normally signs in with a claude.ai subscription. Third-party (3P) mode
replaces that sign-in with an inference provider: a cloud deployment (Bedrock,
Google Cloud, Foundry) or an **LLM gateway** that speaks the Anthropic Messages
API. This machine uses the gateway `https://api.fableaiapi.com`, which bills
model usage to a prepaid balance instead of a subscription.

The gateway is an independent reseller, not Anthropic. Anthropic's terms
prohibit third-party tools that disguise their identity, so a reseller key can
be revoked without notice, and everything sent through it passes through that
operator. Do not send credentials or employer data through it.

## Where the configuration lives

3P profiles are stored per device, not in the claude.ai account:

```
%LOCALAPPDATA%\Claude-3p\configLibrary\
├── _meta.json                              # appliedId + profile names
└── 0c982fdd-5da3-4de6-8627-1808dd483edf.json   # the active profile
```

The API key inside that file is encrypted with Windows DPAPI for the current
user (`inferenceGatewayApiKey`, opaque blob). Never copy the file to another
machine or account: the app then shows "Claude can't read your saved key".

Logs: `%LOCALAPPDATA%\Claude-3p\logs\main.log`, `mcp.log`,
`cli-diagnostics.jsonl`.

## Active configuration

| Key | Value | Why |
|---|---|---|
| `inferenceProvider` | `gateway` | Route inference to FableAI |
| `inferenceCredentialKind` | `static` | One fixed API key |
| `inferenceGatewayBaseUrl` | `https://api.fableaiapi.com/` | Anthropic format on the bare host |
| `inferenceGatewayAuthScheme` | `bearer` | The gateway documents `ANTHROPIC_AUTH_TOKEN` (Bearer) |
| `inferenceModels` | fable-5-2, sonnet-5-5, opus-5-5 (tier `opus`), haiku-5-5 | Pins the picker; first entry is the default |
| `defaultModelEffort` | `high` | Fable 5.2's own default; raise per session, never lower silently |
| `inferenceStreamIdleTimeoutSec` | `600` | Reseller proxies buffer; 300 s cuts long agentic answers |
| `modelDiscoveryEnabled` | `true` | Endpoint returns 16 models; only the 4 pinned ones show |
| `inferenceModelPricingEnabled` | `false` | The estimate uses Anthropic list prices, not the reseller's |
| `inferenceGatewayAutoModeServerChecks` | `false` | Stops sending folder paths and the username to the gateway |
| `chatTabEnabled` / `coworkTabEnabled` / `isClaudeCodeForDesktopEnabled` | `true` | Chat, Cowork and the Code tab stay available |

`anthropicFamilyTier: "opus"` on the Opus entry is required: on a gateway,
Auto mode's safety check calls `claude-sonnet-5` unless an Opus entry carries
its tier. Without the tag the app logs:

```
model list: no Opus is set for Auto mode's check ... set anthropicFamilyTier "opus"
```

and Auto mode can refuse actions it would normally allow.

## Models available on the gateway

`GET https://api.fableaiapi.com/v1/models` returns 16 IDs. The machine pins
four:

| ID | Input / output (Anthropic list) |
|---|---|
| `claude-fable-5-2` | $8 / $40 per MTok |
| `claude-sonnet-5-5` | $2 / $10 per MTok |
| `claude-opus-5-5` | $4 / $20 per MTok |
| `claude-haiku-5-5` | from $0.10 / $0.50 per MTok |

Reseller billing is its own rate card: check the FableAI dashboard, not the
app's cost estimate. Rough guide at list prices: $500 buys ~12.5M output
tokens on Fable 5.2, ~50M on Sonnet 5.5.

## MCP servers

Four local (stdio) servers are declared under `managedMcpServers` in the
profile, so they appear in the connectors list and cannot be removed from the
UI:

| Name | Command | Tools |
|---|---|---|
| `memory` | `cmd /c npx -y @modelcontextprotocol/server-memory` | 9 |
| `sequential-thinking` | `cmd /c npx -y @modelcontextprotocol/server-sequential-thinking` | 1 |
| `context7` | `cmd /c npx -y @upstash/context7-mcp` | 2 |
| `fetch` | `uvx mcp-server-fetch` | 1 |

`memory` writes to `C:\Users\Isra\.claude\mcp-memory.json`.

Confirmed in `main.log`:

```
[custom3p-mcp] connected { name: 'memory', toolCount: 9, auth: 'stdio' }
[custom3p-mcp] connected { name: 'sequential-thinking', toolCount: 1, auth: 'stdio' }
[custom3p-mcp] connected { name: 'context7', toolCount: 2, auth: 'stdio' }
[custom3p-mcp] connected { name: 'fetch', toolCount: 1, auth: 'stdio' }
```

What cannot be added from the app: remote MCP servers by hand (they must come
from `managedMcpServers`, an organization plugin, or a plugin that bundles
them), and `.mcpb` desktop extensions (`isDesktopExtensionEnabled` defaults to
`false`).

## Skills

Claude Code in the Code tab reads `~/.claude/skills`. A directory junction
points it at the curated set, so the 33 skills stay canonical in this repo:

```powershell
New-Item -ItemType Junction -Path "$env:USERPROFILE\.claude\skills" `
  -Target 'S:\Proyectos\Istar AI Utils\Skills'
```

Recreate the junction after moving the repository.

## What does not work in 3P

- The claude.ai connectors directory (Drive, Slack, ...) is absent: there is no
  claude.ai session.
- Artifact previews and MCP Apps widgets are served from `claudeusercontent.com`
  (a non-essential service). They work, but stop if that service is disabled.
- Cowork's VM depends on Anthropic-hosted services. If it errors, turn off
  `coworkTabEnabled` instead of debugging the gateway.

## Cost control

- Each conversation runs on the model in the picker; Fable 5.2 at `high` effort
  is the expensive combination.
- Drop to Sonnet 5.5 for everyday work and keep Fable 5.2 for hard reasoning.
- Keep `inferenceModelPricingEnabled` off; the real number is the gateway
  dashboard's spend counter.
- Auto mode's safety check spends Opus tokens per reviewed action.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Config edits ignored | App rewrites the profile on quit | Quit the app, edit, start it again |
| `Credenciales` fields empty after restart | `inferenceCredentialKind` missing | Set it to `static` and re-enter the key |
| 401 on every request | Wrong auth scheme | Switch `inferenceGatewayAuthScheme` to `x-api-key` |
| "Claude can't read your saved key" | Profile copied from another account | Delete the profile and apply again |
| Config window read-only | MDM profile manages the app | Remove the policy; local files are ignored |
| Auto mode refuses everything | No Opus tier in `inferenceModels` | Add `anthropicFamilyTier: "opus"` to an entry |

Back to a normal claude.ai sign-in: delete the profile JSON and its entry in
`_meta.json`, or open **Help → Troubleshooting → Enable Developer Mode** and set
the provider to `anthropic`.

## Verification

```powershell
# gateway reachable and model IDs
Invoke-RestMethod https://api.fableaiapi.com/v1/models | % data | % id

# 3P state, model discovery and MCP connections
Select-String -Path "$env:LOCALAPPDATA\Claude-3p\logs\main.log" `
  -Pattern '3P mode active','Model discovery','connected'
```

Expected after a clean start: `3P mode active { provider: 'gateway' }`,
`Model discovery: 16 found ... picker = 4`, and four `connected` lines.

## Note on the previous install blocker

This machine could not install the app at all until the Windows sideloading
policy was fixed (`HKLM\SOFTWARE\Policies\Microsoft\Windows\Appx`,
`AllowAllTrustedApps`). See
[`github.com/Israleche/Error-HRESULT-0x80073CFF-Claude-MSIX-Fix`](https://github.com/Israleche/Error-HRESULT-0x80073CFF-Claude-MSIX-Fix).
Without that fix, none of the above applies.
