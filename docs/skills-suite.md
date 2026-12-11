# Skills suite

State verified on 2026-11-30; hub curated count (35) re-verified 2026-12-10 against `Skills/` on disk and `validate-skills.ps1`.

## Where skills live

| Root | Count | Role |
|---|---:|---|
| `S:\Proyectos\Istar AI Utils\Skills` | 35 | Curated top-level entries, loaded through `"skills": ["./Skills"]` when the active working directory is the repository root |
| `C:\Users\Isra\.config\opencode\skills` | 48 | Installed global skills |
| `C:\Users\Isra\.agents\skills` | 49 | Installed agent skills (Anthropic, Strix, office, research) |
| `S:\Proyectos\Istar AI Utils\Archive\IstarFormat-Skills-frozen-2026` | 20 | Frozen distribution with its own `Test-RepoDocs.ps1` check; not part of the curated set (moved 2026-12-09) |

OpenCode lists permitted skills with descriptions unless autoinvocation is disabled. Only the Markdown body is loaded on demand. Discovery stops inside a directory containing `SKILL.md`, so nested reference `SKILL.md` files are not separate skills. Other global IDs remain discoverable; this project does not replace or disable them.

A runtime `/api/skill` query for the repository root returned 33 directory skills plus the flat `Skills/README.md` registered as `README` without a description (and therefore not advertised). The query returned no skills from the nested `references/` directories. Discovery outside this working directory can differ.

## What changed

The set groups workflows into 35 entries by job. Source material is copied into owner `references/` directories, but complete preservation, license compliance and functional equivalence have not been verified across all resources. The local `Skills.legacy-20261130` backup remains in place.

| Owner | Sources merged |
|---|---|
| `security` | 9 Strix/OWASP skills |
| `frontend-design` | `impeccable`, `apple-design`, `ui-ux-pro-max` |
| `design-system` | `design-system`, `design`, `brand`, `brand-guidelines`, `ui-styling` |
| `web-motion` | 7 motion skills |
| `ui-components` | `shadcn`, `21st-ui`, `kokonutui-components`, `skiper-ui` |
| `visual-artifacts` | 7 artifact skills |
| `documentation` | `doc-writer`, `doc-coauthoring`, `internal-comms`, `stop-slop` |
| `office` | `docx`, `pdf`, `pptx`, `xlsx` |
| `skill-authoring` | 5 skill-building skills |
| `context-management` | `memory-maintenance`, `token-optimizer`, `handoff` |
| `git` | `git`, `git-workflow`, `git-commit-helper` |
| `autonomous-workflow` | `autonomous-vibe`, `codex-autonomous-workflow` |
| `debug-loop` | `debug-loop`, `quick-fix` |
| `performance` | `performance-audit`, `vercel-react-best-practices` |
| `project-lifecycle` | `project-bootstrap`, `migration` |
| `web-research` | `wide-research`, `firecrawl` |
| `decision-support` | `council`, `grill-me` |
| `mcp` | `mcp-curator`, `mcp-builder` |
| `cli-delegation` | `claude-code`, `opencode-cli` |
| `shell` | `powershell-best-practices`, `shell-helper` |
| `system-admin` | `system-admin`, `windows-maintenance` |
| `computer-use` | `computer-use`, `android-computer-use` |
| `istar-ops` | `istar-ops`, `istar-agent-roles` |
| `istar-code-format` | `istar-code-format`, `istar-code-format-portable` |

The remaining eleven are single-source skills: `tui-testing`, `gda`, `slurm-hpc`, `android-modding`, `webapp-testing`, `latex-academic`, `prompt-engineering`, `code-review`, `claude-api`, `antislop`, `istarformat`.

The full table is in `Skills/README.md`.

## Verification

- `pwsh -File Skills/validate-skills.ps1` requires Python with PyYAML; it parses top-level YAML and checks the suite's single-line frontmatter conventions, folder/name agreement, unique names, description length, and backtick-quoted top-level `references/` paths. These are suite policies, not OpenCode V2 runtime requirements; nested resource links and scripts are not checked.
- `pwsh -File IstarFormat/Test-RepoDocs.ps1` still verifies the frozen 20-skill distribution.
- `node IstarKit/test/manifest.test.js` resolves every curated ID to a `SKILL.md` and checks `format.skill` is curated.

## Policy

- One skill per job. Merge before adding.
- The `description` is the API; it must contain the words a user would say.
- Depth belongs in `references/`; the top-level file is a decision point.
- `Archive/IstarFormat-Skills-frozen-2026` is frozen; do not edit it to match the curated set.
- Do not duplicate a workflow across skills; link to the owner instead.

Sources: `https://opencode.ai/docs/skills/`, `https://opencode.ai/docs/permissions`, local frontmatter, and the 2026-11-30 consolidation.
