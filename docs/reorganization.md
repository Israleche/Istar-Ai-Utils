# Reorganization log (2026-11-20)

Goal: one repository for all AI configuration work. No files were deleted; superseded material was moved to `Archive/` or copied into a canonical location before the source was archived.

## Moves

| Source | Destination | Files |
|---|---|---:|
| `S:\Proyectos\Istar-FreeAI` | `Tools/FreeAI-Reference/` | 52 |
| `S:\Proyectos\Istar-AI\Neuron` | `Research/Neuron/` | 153 |
| `S:\Proyectos\Istar-Agents` | `Agents/` | 36 |
| `S:\Proyectos\istar-code-agent` | `Archive/istar-code-agent/` | 57 |
| `S:\Proyectos\Istar-VSCode-Setup` | `Editors/Istar-VSCode-Setup/` | 125 |
| `S:\Proyectos\Istar-Aider-Installer` | `Editors/Istar-Aider-Installer/` | 7 |
| `S:\Proyectos\VSCode-Copilot-BYOK` | `Archive/Copilot-BYOK/` | 63 |
| `S:\Proyectos\Istar-Kilocode-Setup` | `Archive/Kilocode-Setup/` | 202 |
| `S:\Proyectos\OpenCode-Runtime-Context` | `Archive/Plugins/OpenCode-Runtime-Context/` | 7 |

The two remaining files in `S:\Proyectos\Istar-AI` were `.ruff_cache` metadata; they were moved to `Archive/Istar-AI-ruff-cache/` and the empty parent directory was removed.

Git metadata travelled with each repository, including dirty working trees. Before the move: FreeAI 5 modified files, `istar-code-agent` 12, VSCode-Setup 6, runtime-context 2. `Istar-AI` was not a Git repository.

## Splits and duplicate handling

- `Tools/FreeAI-Reference/scripts/docs/` was an exact copy of `docs/references/`; it was moved to `Archive/FreeAI-duplicate-docs/`.
- `Istar-VSCode-Setup` was chosen as the canonical editor setup: it has the real remote, the newest kernel and health files. `Archive/Kilocode-Setup` is a near-identical clone. Its unique material (`TODO.md`, `docs/report-newinfo.md`, `memory/project_SpicetifyManager.md`, `docs/archive/workspace-2026-07-05/`) was copied into `Editors/Istar-VSCode-Setup/docs/archive/kilocode-legacy/`.
- `Archive/Copilot-BYOK` is the single-purpose ancestor of the BYOK scripts. Its `docs/` and `references/` were copied into `Editors/Istar-VSCode-Setup/docs/archive/byok-legacy/`.
- `istar-code.md` v6.1.0 under `Agents/` is canonical. Older v5.0.0 and 8-layer copies remain inside the editor setup and the archive.
- `istar-code-agent` has an empty working tree; only `.gitignore` is checked out. Its Git history (v5.0.0 distro) was preserved in `Archive/istar-code-agent/`.
- `Skills/` was empty. Portable skills were assembled from setup-project Markdown files as proper `<id>/SKILL.md` directories: `token-optimizer`, `powershell-best-practices`, `memory-maintenance`, `git-commit-helper`, `skill-creation`, `istar-code-format-portable` (the last one renamed to avoid colliding with the global house-style skill of the same ID). The setup projects' `skills/README.md` index was copied to `Skills/README.md`.
- 49 reusable Markdown/JSON files were copied from `S:\Proyectos\IstarClaw` into `docs/istarclaw/` (subfolders `opencode/`, `benchmark/`, `herramientas/`, `models/`, `configs/`), with `index-istarclaw.md` as the original index. IstarClaw-local skills and agent-local docs were deliberately not copied. These files are snapshots: the benchmark documents historical config syntax and should not be used as the current V2 reference.

## References corrected

- `docs/istar-opencode-plugin.md` — V1 plugin path now points into `Archive/Plugins/`.
- `Research/Neuron/docs/neuron/PROJECT_STATE.md` — repository path now points into `Research/Neuron/`.
- `C:\Users\isral\.config\opencode\skills\istar-ops\SKILL.md` — project MCP map now uses `Istar-Ai-Utils/Tools/FreeAI-Reference`.

## Remaining historical references (left as-is)

These are historical documents, not active configuration:

- Linux-style paths under `Research/Neuron/docs/neuron/` (`/mnt/s/Proyectos/...`, `/home/isra/neuron-venv`).
- `Editors/Istar-VSCode-Setup/memory/project_profile.md` and `skills/istar-code-format.md` pointing at `C:\Users\Isra\Documents\GitHub\...`.
- External indexes in `S:\Proyectos\IstarClaw` and `S:\Proyectos\Istar-Format` that still list the old `S:/Proyectos/...` paths.
- `docs/istarclaw/**`, kept verbatim as a snapshot.

## Follow-up structure cleanup

After the moves, the repository was tightened further:

- The V1 plugin moved again from `Plugins/Legacy/` to `Archive/Plugins/`, so `Plugins/` now contains active plugins only.
- `.gitignore` gained `.ruff_cache/`; generated caches are no longer candidates for version control.
- `Skills/README.md` was rewritten: it still described flat Kilo Code example files, while the directory now contains six proper `<id>/SKILL.md` skills.
- The portable code-format skill's frontmatter `name` was aligned with its directory ID (`istar-code-format-portable`).
- Added `docs/README.md` as a navigation index and `Archive/README.md` as the policy for historical material.

## Reversing a move

For any row in the move table:

```powershell
Move-Item -LiteralPath 'S:\Proyectos\Istar-Ai-Utils\<destination>' -Destination 'S:\Proyectos\<source>'
```

Copied files under `Skills/`, `docs/istarclaw/` and `docs/archive/kilocode-legacy|byok-legacy/` can be removed independently without affecting the moved repositories.

## 2026-12-05 cleanup

- `opencode.json.bak-20261202-istar` moved from the hub root to `Archive/config-backups/` (it was the only loose file at the root; nothing referenced it).
- `UFO/` and `Claude-Council/` added to `.gitignore`: they are local upstream checkouts with their own Git history, not hub content.
- Hub `README.md` and this index corrected: `docs/istarclaw/` holds 49 files (42 Markdown + 7 JSON), and the layout now documents `AgentsWorkSpace/`, `Claude-Council/` and `UFO/`.
- Reversal: move the backup back with `Move-Item Archive\config-backups\opencode.json.bak-20261202-istar .`; remove the two `.gitignore` lines if those checkouts should be tracked.
