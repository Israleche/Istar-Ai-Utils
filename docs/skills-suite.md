# Skills suite

State verified on 2026-11-30; hub curated count re-verified 2026-12-18 against `Skills/` on disk and `validate-skills.ps1` (canonical count: `Skills/README.md`).

## Where skills live

| Root | Count | Role |
|---|---:|---|
| `S:\Proyectos\Istar AI Utils\Skills` | 39 | Curated top-level entries, loaded through `"skills": ["./Skills"]` when the active working directory is the repository root; also registered as an explicit source in the global OpenCode config (`~/.config/opencode/opencode.json`, 2026-12-18), so the set is available from any working directory and its IDs override same-ID global skills |
| `C:\Users\Isra\.config\opencode\skills` | 37 | Installed global skills (11 same-ID copies archived 2026-12-18 to `_archive-skills-20261218/` because the hub set now takes precedence) |
| `C:\Users\Isra\.agents\skills` | n/a | Listed by earlier inventories (49) but not present on this machine as of 2026-12-18 (`Test-Path` false) |
| `S:\Proyectos\Istar AI Utils\Archive\IstarFormat-Skills-frozen-2026` | 20 | Frozen distribution with its own `Test-RepoDocs.ps1` check; not part of the curated set (moved 2026-12-09) |

OpenCode lists permitted skills with descriptions unless autoinvocation is disabled. Only the Markdown body is loaded on demand. Discovery stops inside a directory containing `SKILL.md`, so nested reference `SKILL.md` files are not separate skills. Other global IDs remain discoverable; this project does not replace or disable them.

Runtime observation 2026-12-18: the running session exposes all 39 curated hub skills by ID (verified through this session's skill catalog; no live configuration was read). Historical observation (2026-12-10, kept as history): a runtime `/api/skill` query for the repository root returned 33 directory skills plus the flat `Skills/README.md` registered as `README` without a description (and therefore not advertised), and no skills from the nested `references/` directories. Discovery outside this working directory can differ.

## What changed

The set groups workflows into curated top-level entries by job (canonical list: `Skills/README.md`). Source material is copied into owner `references/` directories, but complete preservation, license compliance and functional equivalence have not been verified across all resources. The local `Skills.legacy-20261130` backup remains in place.

Per-owner source merges and the single-source entries are tracked in the canonical table at `Skills/README.md` (Set), which is the source of truth for which upstream skills each owner consolidated.

## Verification

- `pwsh -File Skills/validate-skills.ps1` requires Python with PyYAML; it parses top-level YAML and checks the suite's single-line frontmatter conventions, folder/name agreement, unique names, description length, and backtick-quoted top-level `references/` paths. These are suite policies, not OpenCode V2 runtime requirements; nested `SKILL.md` files and relative Markdown links in all `SKILL.md` files now emit `WARN` warnings without failing validation (nested frontmatter/name/description/body-length checks, broken relative links), while nested scripts are not checked.
- `pwsh -File IstarFormat/Test-RepoDocs.ps1` still verifies the frozen 20-skill distribution.
- `node IstarKit/test/manifest.test.js` resolves every curated ID to a `SKILL.md` and checks `format.skill` is curated.

## Policy

- One skill per job. Merge before adding.
- The `description` is the API; it must contain the words a user would say.
- Depth belongs in `references/`; the top-level file is a decision point.
- `Archive/IstarFormat-Skills-frozen-2026` is frozen; do not edit it to match the curated set.
- Do not duplicate a workflow across skills; link to the owner instead.

Sources: `https://opencode.ai/docs/skills/`, `https://opencode.ai/docs/permissions`, local frontmatter, and the 2026-11-30 consolidation.
