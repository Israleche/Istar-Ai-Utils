# Istar skill set

Curated, deduplicated skill set for this hub. It is the canonical source registered by the root `opencode.json` through `"skills": ["./Skills"]`.

The machine also has installed skills under `~/.config/opencode/skills` (and `~/.agents/skills` where present); those remain discoverable independently. This directory groups workflows into 39 top-level entries. Source material is copied under `references/`, but completeness, licensing, and runtime equivalence have not been established for every resource. `Skills.legacy-20261130` is retained as a local backup, not a replacement for source licenses.

OpenCode stops discovery below each directory containing `SKILL.md`, so nested reference files are not additional skills. Explicit paths are resolved from the active working directory; `./Skills` is therefore valid when the working directory is this repository root. Global skills with different IDs remain available, and matching IDs are overridden by this explicit source.
The root `README.md` is also registered as the flat ID `README` but has no description and is not advertised to the model.

## Design rules

- One skill per job. If two skills answer the same question, merge them.
- The `description` is the API: it must contain the words a user would actually say.
- Depth lives in `references/`; the top-level `SKILL.md` is the decision point.
- No duplicated primitives, no secrets, no transient task state.
- Every skill must pass `pwsh -File Skills/validate-skills.ps1` from the repository root; this requires Python and PyYAML.

## Set

| Skill | Covers | Consolidated from |
|---|---|---|
| `security` | Pentest, AppSec, OWASP, CI gate, remediation | 9 Strix/OWASP skills |
| `frontend-design` | UI design, review, Apple motion, UX data | `impeccable`, `apple-design`, `ui-ux-pro-max` |
| `design-system` | Tokens, brand, components, Tailwind/shadcn | `design-system`, `design`, `brand`, `brand-guidelines`, `ui-styling` |
| `web-motion` | GSAP, Motion, Anime.js, Lenis, Rive, Spline | 7 motion/animation skills |
| `ui-components` | shadcn, 21st.dev, KokonutUI, Skiper UI | 4 component catalogs |
| `visual-artifacts` | Posters, generative art, banners, slides, themes, GIFs, HTML artifacts | 7 artifact skills |
| `documentation` | README, ADR, specs, internal comms, prose cleanup | `doc-writer`, `doc-coauthoring`, `internal-comms`, `stop-slop` |
| `office` | Word, PDF, PowerPoint, Excel | `docx`, `pdf`, `pptx`, `xlsx` |
| `skill-authoring` | Create, validate, evaluate, optimize skills | 5 skill-building skills |
| `context-management` | Memory gates, token budget, handoff | `memory-maintenance`, `token-optimizer`, `handoff` |
| `git` | Branches, rebase, conflicts, bisect, commits | `git`, `git-workflow`, `git-commit-helper` |
| `autonomous-workflow` | Plan, implement, verify, correct, confirm | `autonomous-vibe`, `codex-autonomous-workflow` |
| `debug-loop` | Reproduce, isolate, fix, regress; fast lint lane | `debug-loop`, `quick-fix` |
| `performance` | Profiling, bundles, queries, React/Next | `performance-audit`, `vercel-react-best-practices` |
| `project-lifecycle` | Bootstrap and migration | `project-bootstrap`, `migration` |
| `web-research` | Parallel research, scraping, cited synthesis | `wide-research`, `firecrawl` |
| `decision-support` | Multi-model council, plan interrogation | `council`, `grill-me` |
| `mcp` | Discover, configure, build MCP servers | `mcp-curator`, `mcp-builder` |
| `cli-delegation` | Delegate to Claude Code or OpenCode CLI | `claude-code`, `opencode-cli` |
| `shell` | PowerShell and bash scripts | `powershell-best-practices`, `shell-helper` |
| `system-admin` | Services, registry, firewall, backups, disk | `system-admin`, `windows-maintenance` |
| `computer-use` | Windows desktop and Android control | `computer-use`, `android-computer-use` |
| `istar-ops` | Models, MCP map, agents, runtime | `istar-ops`, `istar-agent-roles` |
| `istar-code-format` | House format and portable project format | `istar-code-format`, `istar-code-format-portable` |
| `istarformat` | IstarFormat meta-skill router (`/istarformat`): web, design, tokens, PS1/TUI, agents, checker | `IstarFormat/AGENTS.md` + distilled references |
| `antislop` | Anti-slop rules for UI generation/review and user-facing copy: purpose test, during/after modes, Delivery Gate | `antislop` (canonical copy tracked in hub) |
| `antislop-human` | Accessibility companion to `antislop`: contrast checker (CLI+MCP), keyboard/focus/states, WCAG 2.2 refs | `antislop-human` (miqdadbadjuber/anti-slop @823aa67) |
| `antislop-pixel` | 1:1 pixel reproduction and measured `design.md` extraction from screenshots, links, recordings; Python measure/freeze/gate pipeline | `antislop-pixel` (miqdadbadjuber/anti-slop @823aa67) |
| `tui-testing` | Headless PowerShell TUI assertions | `tui-testing` |
| `gda` | Godot CLI and live runtime | `gda` |
| `slurm-hpc` | ACARUS SLURM jobs | `slurm-hpc` |
| `android-modding` | Root, flash, Play Integrity, APK reversing | `android-modding` |
| `webapp-testing` | Playwright UI testing | `webapp-testing` |
| `latex-academic` | Academic LaTeX and BibTeX | `latex-academic` |
| `prompt-engineering` | Prompts for agents, tools, and skills | `prompt-engineering` |
| `code-review` | Pre-merge review checklist | `code-review-checklist` |
| `claude-api` | Claude/Anthropic API reference | `claude-api` |
| `api-design` | REST contracts, naming, status codes, pagination, errors, versioning, idempotency | hub-authored |
| `database` | Schema modeling, migrations, indexes, pooling, Postgres vs SQLite, RLS | hub-authored |

## Provenance and licensing (audit 2026-12-16)

Every skill here is either authored for this hub, consolidates upstream material that keeps its license under `references/`, or is vendored from an upstream whose terms must be checked before redistribution. Audit of the 39 skills: 20 declare a license somewhere (10 only partially, at reference level), 16 are hub-authored (9 identified locally with no third-party material; 5 declared hub-authored by the owner on 2026-12-16; 2 hub-authored on 2026-12-18: `api-design`, `database`), and 3 have a known origin without a vendored license.

- Known origin, license not vendored: `antislop`, `antislop-pixel` (upstream `miqdadbadjuber/anti-slop` is MIT, verified 2026-12-16) and `skill-authoring` (`references/optimizer` cites SkillOpt / Microsoft Research).
- Hub-authored (declared by the owner 2026-12-16; no third-party license applies): `cli-delegation`, `decision-support`, `gda`, `latex-academic`, `web-research`. Do not add a third-party license claim to them without new evidence.
- Apache-2.0 LICENSE texts (e.g. `claude-api/LICENSE.txt`, `mcp/references/builder/LICENSE.txt`, `documentation/references/internal-comms/LICENSE.txt`, `visual-artifacts/references/canvas/LICENSE.txt`) include the holder line `Copyright 2026 Anthropic, PBC.` Verified 2026-12-16 against the upstream `anthropics/skills` repo: identical in substance to the upstream per-skill texts (only indentation differs) and the upstream declares no separate per-skill NOTICE, so nothing is missing. Exception attributed: `design-system/references/styling/` vendors `mrgoonie/claudekit-skills` (declared MIT) including `references/canvas-design-system.md`, adapted from Anthropic's `canvas-design` (Apache-2.0); its inherited `LICENSE.txt` keeps the Apache placeholder line, and the adaptation is now attributed in `styling/NOTICE`.

Rules: keep upstream LICENSE files next to the vendored material; never add a license claim you cannot trace to a source; treat "no license found" as all-rights-reserved until the origin is recovered.

## Adding or changing a skill

1. Check whether an existing skill already owns the job. Merge instead of adding.
2. Put the new workflow in the owning skill's `references/` and add one row to its decision table.
3. If a new top-level skill is unavoidable, add it here, update `IstarKit/MANIFEST.json`, and run `./validate-skills.ps1`.
4. Update `docs/skills-suite.md` if the set or the source roots change.

`Archive/IstarFormat-Skills-frozen-2026/` is a frozen distribution with its own 20-skill test; it is not this set and must not be edited to match it; consumed by verify/checker as test fixtures (see Archive/README.md).
