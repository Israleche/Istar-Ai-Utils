# OpenCode setup inventory (verified 2026-11-20)

This document records the live OpenCode setup. Paths are authoritative; `%USERPROFILE%` stands for the current Windows profile (for example `C:\Users\Isra` on this PC). The duplicated tree at `S:\Sync\opencode\config` mirrors the real config and has been observed to pick up changes automatically. Runtime: OpenCode **v2.0.27**, shell `pwsh`.

## Repository hub

This repository is the single home for AI tooling. `Agents/` holds the canonical v6.1 agent distribution, `Editors/` the canonical VS Code setup plus the Aider installer, `Tools/FreeAI-Reference/` the free-agent reference, `Research/Neuron/` the model foundation, `Archive/Plugins/` the V1 runtime-context experiment, and the rest of `Archive/` the superseded clones and duplicates. See `reorganization.md` for the move log and reversal commands.

## Configuration surfaces

| Surface | Path | Notes |
|---|---|---|
| Global server config | `%USERPROFILE%\.config\opencode\opencode.json` | Validated against the published schema by `scripts/validate-config.ps1` |
| Global CLI config | `%USERPROFILE%\.config\opencode\cli.json` | Tabs, session, diffs, alerts, terminal title; validated against `https://opencode.ai/v2/cli.json` |
| Global instructions | `%USERPROFILE%\.config\opencode\AGENTS.md` | House rules, verification levels, scope, memory rules |
| Reflection hook | `%USERPROFILE%\.config\opencode\hooks\post-task-reflection.md` | Now wired through `instructions` |
| Commands | `%USERPROFILE%\.config\opencode\command\` | 18 Markdown commands; V1 directory, still discovered |
| Agents | `%USERPROFILE%\.config\opencode\agents\` | 33 Markdown agents; 6 hidden via global config |
| Skills | `%USERPROFILE%\.config\opencode\skills\` | 48 local skills plus runtime-packaged skills |
| Memory | `%USERPROFILE%\.config\opencode\memory\` | 6 top-level files, 14 including subdirectories |
| Local dev deps | `%USERPROFILE%\.config\opencode\package.json` | Only `@opencode-ai/plugin`, `ajv`, `ajv-formats`; plugin versions live in `opencode.json` |
| Project configs | `S:\Proyectos\<project>\.opencode\opencode.json` | MCP overrides; see below |

## Models and providers

- Default: `opencode/hy4-flash-free` (free, active in the live catalog, variants `none`/`high`).
- Session titles: `agents.title.model = opencode/mimo-v2.6-flash-free`.
- Verified dead in the live catalog: `opencode/nemotron-3-ultra-free`, `opencode/glm-5.3-flash-free`, `opencode/muse-spark-1.3-contributor-free`, `opencode/deepseek-v4-flash-free`, provider `zai-coding-plan`.
- Custom providers use native V2 shape: `package: "aisdk:@ai-sdk/openai-compatible"`, `settings`, `capabilities.tools`, `limit`. `nim` is blocked by a `provider.use` policy; `yuca` is local Ollama at `localhost:11434`.

## Permissions, policies and experimental settings

- Allow-all rule first, then denies for `*.env*` (read/edit), `**/secrets/*` (read/edit) and SSH keys.
- Policies deny destructive disk cmdlets (`Format-Volume`, `Clear-Disk`, `Initialize-Disk`, `Remove-Partition`) and provider `nim`.
- `experimental`: `todo`, `subagent_depth: 2`, `background_compaction`, `location_idle_timeout: 10 minutes`. `background_compaction` is accepted by the schema but does not appear in resolved config; treat as no-op until verified.
- Compaction: `keep.tokens: 15000`, `buffer: 15000` (integer, matching the installed schema).
- `tool_output`: 2000 lines / 51200 bytes. `media.image`: auto-resize to 2000x2000. Worktrees go under `%TEMP%\opencode\worktrees`.

## MCP servers

17 servers are defined globally. Five are connected in every session: `context7` (2 tools), `memory` (9), `firecrawl` (3), `exa` (2), `tavily` (5). The browser namespace (45 tools) is native to Code Mode and has no configuration switch. The other 12 servers stay configured with `disabled: true`: `chroma-mcp`, `filesystem`, `sequential-thinking`, `playwright`, `fetch`, `cloudflare`, `oci-jopsis`, `oci-oracle`, `github`, `android`, `godot-mcp`, `godot-mcp-toolkit`.

Project-local files re-enable only task-specific servers. A project definition with the same name replaces the whole server object, so it repeats `command`/`url`/`environment`/`timeout`.

| Project | Extra servers |
|---|---|
| `IstarClaw` | `sequential-thinking`, `chroma-mcp` |
| `Istar-Ai-Utils/Tools/FreeAI-Reference` | `sequential-thinking`, `chroma-mcp` |
| `Istar-SondaTools`, `IstarVPN`, `IstarPass`, `Istar-Applet` | none (five global servers only) |
| `Istardroid` | `android` |
| `IstarDeploy-ACARUS` | `oci-jopsis`, `oci-oracle` |
| `Istar-SM63` | `godot-mcp`, `godot-mcp-toolkit` |

`opencode mcp list` reads global configuration only. From a project directory it prints "No MCP servers configured" even when a project config exists; use `opencode debug config` to confirm discovery.

## Plugins

Installed through `opencode plugin list` (verified with the CLI; `plugin check` reported them current even though npm had newer publishes):

| Plugin | Version | Role |
|---|---|---|
| `opencode-token-tracker` | 2.0.0 | Token/cost tracking; partially overlaps native stats and `debug.turn_tokens` |
| `@langfuse/opencode-observability-plugin` | 0.7.0 | Traces of turns, tools, retries and compaction |
| `opencode-skill-creator` | 0.3.7 | Skill validation/evaluation |
| `envsitter-guard` | 0.1.0 | `.env` guard; 0.1.1 requires OpenCode >= 2.0.32, so not installed |
| `@tarquinen/opencode-dcp` | 3.2.1 | Dynamic context pruning; native v2 ignores `compaction.prune`, so not redundant |
| `opencode-queue` | 2.1.0 | Persistent prompt/command/shell queues; peer range matches 2.0.27 exactly |

Rejected candidates: `@mohak34/opencode-notifier` (native `attention.*` settings already cover it), `@slkiser/opencode-quota` (requires >= 2.0.28), `@plannotator/opencode` (dev peer 2.0.32), `@upstash/context7-opencode` (redundant with the MCP).

## Skills

Skills are listed to the model at every step by ID, name and description. `metadata.opencode/autoinvoke: false` hides a skill from that list while keeping it callable by explicit ID. Permissions with effect `deny` and project-local skills under `<project>/.opencode/skills/` are the other documented controls.

Eleven local skills were marked with `metadata.opencode/autoinvoke: false` and the runtime immediately removed those IDs from the available-skills list: `opencode-cli`, `opencode-skill-creator`, `gsap-integration`, `animejs-integration`, `lenis-smooth-scroll`, `motion-react-animations`, `rive-integration`, `spline-integration`, `skiper-ui`, `kokonutui-components`, `21st-ui`. They remain callable by explicit ID.

Fourteen intended targets are runtime-packaged, not local, so there is no `SKILL.md` to edit: the six Strix entries, `design`, `design-system`, `ui-styling`, `banner-design`, `theme-factory`, `brand`, `brand-guidelines`, `report`. A `permissions` rule with effect `deny` for action `skill` would block the skill entirely rather than just hide it, so it was not used for this purpose. Core transversal skills (git, `istar-code-format`, `istar-ops`, `powershell-best-practices`, `quick-fix`, `doc-writer`, `ui-ux-pro-max`, `impeccable`, `opencode`) remain visible.

No official skill registry exists. `npx skills` (CLI 1.9.0) can install from community repositories; candidates under evaluation are `handoff` and `skill-optimizer`.

## Agents

`IstarCode` is the default primary agent; `build` and `plan` are disabled. Six duplicated or sub-variant agents are `hidden: true` globally but callable by ID: `IsraSubTeach`, `IstarFast`, `IstarHeavy`, `IstarSub`, `IstarSubAcarus`, `IstarSubCode`. The `IstarDark*` family and `IstarAcaCode`/`IstarSubAcaCode` are visible again. Domain specialists (search, context, vision, automation, pilot, memory, reasoning, read, ACARUS) remain visible so delegation stays possible.

## Memory and documentation

- `memory/user_preferences.md` was updated from the retired NVIDIA/GLM setup to the current provider and model pair.
- `memory/skill_usage_stats.md` is a historical log frozen in August 2026; `decisions_log.md` and `failures_log.md` are historical and were left untouched.
- `memory/conventions.md` still records stable style rules.
- `READY-FOR-REBOOT.md` contains retired model names and is kept as history.
- The local `skills/istar-ops/SKILL.md` was updated with current models, the MCP map and hidden agents.

## Verification commands that were run

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File '%USERPROFILE%\.config\opencode\scripts\validate-config.ps1'
opencode plugin list
opencode plugin check
opencode mcp list
opencode debug config
opencode debug agents
git -C '%USERPROFILE%\.config\opencode' check-ignore -v 'secrets/tavily.key'
```

All passed. Schema validation of the nine project MCP files and `cli.json` was done with the repository's local AJV setup. Backup of the pre-migration global config: `%USERPROFILE%\AppData\Local\Temp\opencode\opencode.json.before-native-v2-20261120.json`.

## Known limitations

- No end-to-end connection smoke test for project-only MCP servers (OCI, Godot, Android, Chroma, sequential-thinking).
- `background_compaction` may be a no-op in 2.0.27.
- Command files still use the V1 `command/` directory; functionally fine.
- Skills were hidden, not deleted; the domain-to-project mapping was not considered unambiguous enough to move files.

See `istar-opencode-plugin.md` for plugin capabilities and a proposed unified manager.
