# Skills suite

State verified on 2026-11-20. OpenCode lists the ID, name and description of every permitted skill at every model step; only the Markdown body is loaded on demand. With 48 local skills plus a runtime-packaged set, this is a measurable context cost even when no skill is used.

## Sources and counts

- Local: 48 skill directories under `C:\Users\isral\.config\opencode\skills\`, each with `SKILL.md`.
- Packaged by the runtime: roughly 26, visible in the model's skill catalog but not editable from the config directory. The exact count comes from the local `istar-ops` reference and was not auditable directly.
- Hub-local: 6 portable skills under `Istar-Ai-Utils/Skills/`, registered by the root `opencode.json` with `"skills": ["./Skills"]`.

## Visibility controls

| Mechanism | Effect |
|---|---|
| `metadata.opencode/autoinvoke: false` in frontmatter | Skill is omitted from the model list but remains callable by explicit ID |
| `permissions: [{ "action": "skill", "resource": "<id>", "effect": "deny" }]` | Blocks the skill entirely; not a visibility-only switch, so it was not used for decluttering |
| `<project>/.opencode/skills/<id>/SKILL.md` | Project-local skill with higher precedence than global |
| `skills: ["./dir", "https://..."]` in config | Adds discovery paths or versioned catalogues |
| Directory name | Determines the skill ID; frontmatter `name` should match it |

Empirically verified: after adding `autoinvoke: false`, the runtime removed those IDs from the available-skills list immediately.

## Local skills hidden on 2026-11-20

`opencode-cli`, `opencode-skill-creator`, `gsap-integration`, `animejs-integration`, `lenis-smooth-scroll`, `motion-react-animations`, `rive-integration`, `spline-integration`, `skiper-ui`, `kokonutui-components`, `21st-ui`.

These were chosen because they are framework-specific or duplicate broader tooling. All remain callable by ID.

Fourteen intended targets are packaged, not local, so they have no editable `SKILL.md`: the six Strix entries, `design`, `design-system`, `ui-styling`, `banner-design`, `theme-factory`, `brand`, `brand-guidelines`, `report`.

## Hub skills

| ID | Origin |
|---|---|
| `git-commit-helper` | VS Code setup |
| `istar-code-format` | `IstarFormat/AGENTS.md` — vendored house format for TUIs, banners and ECO themes |
| `istar-code-format-portable` | `Agents/skills/istar-code-format`, project-neutral template |
| `memory-maintenance` | VS Code setup |
| `powershell-best-practices` | VS Code setup |
| `skill-creation` | VS Code setup |
| `token-optimizer` | VS Code setup |

The original flat Markdown files still exist in `Editors/Istar-VSCode-Setup/skills/`; the hub versions are proper `<id>/SKILL.md` directories.

## Overlaps and canonical choices

- Nine Strix security skills overlap; keep `api-security-testing`, `web-app-penetration-testing` and `fix-security-vulnerabilities-with-strix`.
- `design`, `design-system`, `ui-styling`, `ui-ux-pro-max`, `impeccable`: `ui-ux-pro-max` as router, `impeccable` for audit.
- `opencode`, `opencode-cli`, `istar-ops`, `report`: keep `opencode` and `istar-ops`.
- `skill-creator`, `opencode-skill-creator` and the hub `skill-creation`: one creator is enough; the plugin and the skill serve different entry points.
- The hub now carries both: `istar-code-format` encodes the house style from the canonical `IstarFormat/` copy (353 files, 29.9 MB, verified with `Test-RepoDocs.ps1`: 330 pass), while `istar-code-format-portable` stays project-neutral. `IstarFormat/` absorbed the external `S:/Proyectos/Istar-Format` tree and its git history on 2026-11-30, so there is no external runtime dependency.

## Candidates under evaluation

| Skill | Source | Rationale |
|---|---|---|
| `handoff` | `mattpocock/skills` (via Firecrawl skill roundup) | Compress a session to continue in another model/session |
| `skill-optimizer` | `github.com/hqhq1025/skill-optimizer` | Audit triggers and descriptions across a large skill set |
| `stop-slop` | `hardikpandya/stop-slop` | Prose rubric for docs and changelogs; optional |
| Vercel composition / React Native skills | `vercel.com/docs/agent-resources/skills` | Only if those stacks are in use |
| `caveman` | community roundup | ⚠️ Output-token claim not verified in this OpenCode runtime |

Nothing from this table has been installed. There is no official OpenCode skill registry and no `opencode skills` subcommand; the practical installer is `npx skills add <owner/repo>` (CLI 1.9.0), which supports OpenCode as a target.

## Decision log

- Prefer frontmatter `autoinvoke` over permission deny for decluttering.
- Do not delete skills: hide or archive, so a need can be reversed with one line.
- Do not physically move domain skills into projects unless the domain-to-project mapping is unambiguous.
- Install new skills only after consolidating the existing set.

Sources: `https://opencode.ai/docs/skills/`, `https://opencode.ai/docs/permissions`, local frontmatter and runtime catalog observations.
