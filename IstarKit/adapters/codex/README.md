# IstarKit — Codex adapter

## Files

- `generate.js` — reads only `IstarKit/MANIFEST.json` and writes `dist/codex.json`, a reviewable **install plan**. It never touches a live app config.
- `install.js` — applies that plan to Codex: `~/.codex/AGENTS.md` (only if absent), `~/.codex/agents/*.toml`, `~/.agents/skills/`, and `[mcp_servers.*]` in `~/.codex/config.toml`. Live config is written atomically (`.tmp` + rename) with a `.bak` of the previous version. Secrets stay out of config: Tavily is resolved by `~/.codex/bin/tavily-headers.ps1` at call time; GitHub uses `bearer_token_env_var`.
- `instructions/AGENTS.md` — portable copy of the global Istar rules installed as `~/.codex/AGENTS.md`.
- `test/codex.test.js` — contract tests for the generated plan, the managed-block merge and the installer.

## Usage

```powershell
node generate.js
node --test test/codex.test.js
node install.js --dry-run
node install.js --model gpt-6.1-terra
```

`--model` is optional and must be an ID available to the signed-in Codex account. Manifest model IDs are OpenCode-only and are never emitted.

## Native mapping

| IstarKit / OpenCode | Codex native surface |
|---|---|
| global instructions | `~/.codex/AGENTS.md` (`AGENTS.override.md` wins) |
| manifest agent ids | `~/.codex/agents/<id>.toml` (`name`, `description`, `developer_instructions`) |
| curated skills | `~/.agents/skills/<id>/SKILL.md` |
| MCP servers, always-on and configured-off | `~/.codex/config.toml` → `[mcp_servers.<id>]`, `enabled = true|false` |
| `permissions.deny` | Codex `approval_policy` / `sandbox_mode` (different model; not auto-mapped) |

## Additional surfaces (applied once, outside the installer)

| OpenCode surface | Codex equivalent applied |
|---|---|
| `hooks/post-task-reflection.md` | Section 12 of `instructions/AGENTS.md` (write gates + ad-hoc notes) |
| `memory/*.md` (7 files) | `~/.codex/memories/` v1: `MEMORY.md`, `memory_summary.md`, `raw_memories.md` and 7 distilled notes; originals kept in OpenCode |
| `command/*.md` (18) | Not installed: Codex custom prompts (`~/.codex/prompts/`) were removed in CLI 0.118.0 (March 2026) and replaced by skills |
| MCP presets by project | `<project>/.codex/config.toml` in IstarClaw, FreeAI-Reference, Istardroid, IstarDeploy-ACARUS and Istar-SM63 |
| `istar-ops` skill | Installed copy rewritten for Codex models/MCP/agents; OpenCode original untouched |

`~/.codex/config.toml` also enables `[features] memories = true` and `[memories] version = "v1"` so the seeded store is used.

## Verified

- Official Codex config reference confirms `model`, `model_instructions_file`, `[agents.*]`, `skills.config` and `[mcp_servers.<id>]` keys (`command`, `args`, `env`, `url`, `bearer_token_env_var`, `http_headers_helper`, `enabled`).
- Official subagents docs (developers.openai.com/codex/concepts/subagents, checked 2026-12-18): custom agents are standalone TOML files in `~/.codex/agents/` (personal) or `.codex/agents/` (project), each requiring `name`, `description` and `developer_instructions`.
- Official skills docs: Codex loads user skills from `~/.agents/skills`; `~/.codex/skills` still works but is deprecated.
- Official custom-prompts docs: custom prompts are deprecated, and the Codex CLI removed them in 0.118.0 (March 2026); the installer no longer writes `~/.codex/prompts`.
- `codex-cli 0.166.0-alpha.6`: `codex mcp list` shows all manifest servers with the expected enabled/disabled state; `config.toml` and every agent TOML parse with Python `tomllib`.
- Tavily header helper emits valid JSON with a Bearer token without printing the secret.

## ⚠️ Unverified

- Live MCP tool calls were not smoke-tested. `exa` reports "Not logged in" and needs OAuth from a Codex session.
- Skills are discovered from `~/.agents/skills`; `.skill-lock.json` registration was not verified.
- Agent bodies are OpenCode-phrased in places; they were ported verbatim from the live definitions.
