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

## Claude Code global config (`~/.claude`)

The CLI and the Desktop **Code** tab share this directory, so everything below
applies to both. The profile JSON above only configures inference; the rest of
the agent setup lives here.

| Surface | Path | Content |
|---|---|---|
| Instructions | `~/.claude/CLAUDE.md` | Scope, verification levels V1-V6, git rules, tool-name mapping (read→Read, bash→Bash, task→Task), paths, model routing, memory |
| Agents | `~/.claude/agents/*.md` | 33 subagents ported from `~/.codex/agents/*.toml` |
| Commands | `~/.claude/commands/*.md` | 18 slash commands ported from `S:\Sync\opencode\config\command` |
| Skills | `~/.claude/skills` | Junction → `S:\Proyectos\Istar AI Utils\Skills` (33 skills) |
| Settings | `~/.claude/settings.json` | Status line, `includeCoAuthoredBy: false`, permission allow/deny, plugins, marketplaces |
| Status line | `~/.claude/statusline.js` | `dir │ branch │ model │ cost` from the JSON Claude Code pipes on stdin |
| MCP | `~/.claude.json` (`mcpServers`) | context7, sequential-thinking, memory, fetch + `plugin:playwright:playwright` |

Regenerate the ports (idempotent, sources stay in `~/.codex` and the opencode
config):

```powershell
python "S:\Proyectos\Istar AI Utils\scripts\port-codex-to-claude.py"
```

### Agents

Same names as the OpenCode/Codex roster. OpenCode `permissions` decide the tool
set here: deny `edit` + `shell` → `Read, Grep, Glob, WebSearch, WebFetch`; deny
`edit` only → adds `Bash`; otherwise the agent gets every tool. Models:
`IstarFast` → haiku, `Istar`, `IstarSub`, `IstarHeavy`, `IstarThink` → opus, the
rest `inherit`.

### Plugins

Three marketplaces are registered: `claude-plugins-official`,
`claude-community`, `superpowers-marketplace`. Fourteen plugins are enabled at
user scope, chosen for coding work rather than breadth:

| Plugin | Adds | Always-on tokens |
|---|---|---|
| superpowers | 15 skills (TDD, plans, systematic debugging) + SessionStart hook | ~706 |
| feature-dev | 1 skill, 3 agents | ~194 |
| hookify | 5 skills, 1 agent, 4 hooks | ~218 |
| claude-md-management | 2 skills to keep CLAUDE.md current | ~116 |
| claude-code-setup | 1 skill that recommends automations | ~101 |
| skill-creator | 1 skill for authoring/evaluating skills | ~87 |
| commit-commands | 3 commands (`/commit`, `/push`, `/pr`) | ~71 |
| frontend-design | 1 design skill | ~59 |
| code-review | 1 skill + `/code-review` | ~13 |
| pr-review-toolkit | 1 skill, 6 review agents | ~1 |
| security-guidance | 4 hooks on risky edits | 0 |
| typescript-lsp, pyright-lsp | Real LSP (typescript-language-server, pyright-langserver) | 0 |
| playwright | Browser MCP tools | MCP tool schemas |

Total always-on cost of the plugin skills is roughly 1.6k tokens plus the
Playwright tool schemas. Disable any of them with
`claude plugin disable <name>`; remove with `claude plugin uninstall <name>`.

### Deliberately not installed

`context7` as a plugin (the MCP server already exists), `ralph-loop` (runaway
token loops on a metered gateway), `caveman`/`ponytail` (change the voice
globally, conflicts with CLAUDE.md), LSPs for languages not used here, and the
2,280-plugin community list beyond discovery.

### Verification

```powershell
claude plugin list                      # 14 enabled, scope user
claude mcp list                         # 5 connected
(Get-ChildItem ~/.claude/agents).Count  # 33
(Get-ChildItem ~/.claude/commands).Count # 18
'{"cwd":"S:\\Proyectos\\Istar AI Utils","model":{"display_name":"Claude Fable 5.2"}}' |
  node ~/.claude/statusline.js
```

Not verified here: a billed end-to-end turn from the CLI, because the API key is
sealed inside the Claude app profile. The first interactive `claude` run should
be checked with `/status` (base URL) and one cheap Sonnet turn.

### What Personalización can and cannot hold (verified 2026-12-02)

The **Personalización** panel and the **Code** tab do not share a skill store.

| Surface | Where it reads from | What it shows here |
|---|---|---|
| Personalización → Skills | account-synced plugin at `%LOCALAPPDATA%\Claude-3p\local-agent-mode-sessions\skills-plugin\<org>\<account>\skills` | the 10 bundled skills (docx, pdf, pdf-reading, pptx, xlsx, frontend-design, consolidate-memory, explain-usage, setup-claude, setup-cowork); 6 enabled in the sync log |
| Personalización → Conectores | `managedMcpServers` in the 3P profile | context7, fetch, memory, sequential-thinking, all `Local admin` |
| Personalización → Plugins | local plugin reader | `[LocalPluginsReader] Found 0 local plugins` |
| Code tab | `~/.claude` | 33 skills, 33 agents, 18 commands, 14 plugins, 5 MCP servers |

Adding a skill folder plus a `manifest.json` entry to the synced plugin does not
work: the sync deletes it (`Delta: 0 to download, 1 to remove`, then
`1 removed`) and rewrites the manifest. Copying a plugin to
`C:\Users\Isra\Claude\plugins` or `%LOCALAPPDATA%\Claude-3p\plugins` also stays
invisible. Personal skills and the plugin catalog are account-level, and a 3P
gateway deployment has no Anthropic account behind them.

Practical consequence: use the **Code** tab for anything that needs the Istar
skills, agents or slash commands. Chat keeps the four connectors and the ten
bundled skills.
