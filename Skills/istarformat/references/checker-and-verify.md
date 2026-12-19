# Checker and verify — what guarantees what, and the exact green-tree commands

Distillate only. Canonical sources (repo-relative to hub root):
`IstarFormat/Test-RepoDocs.ps1`, `scripts/verify.ps1` (header documents every
level), `.github/workflows/ci.yml`, `Skills/validate-skills.ps1`.

## `IstarFormat/Test-RepoDocs.ps1` by section

Exit 0 = all green, 1 = any failure. Runs under PS 5.1+ (`#Requires -Version
5.1`). One line per section — what it guarantees:

| § | Guarantee |
|---|---|
| 1 | Required files exist (entry docs, examples, Frontend set, frozen-skills index, PS1 examples). |
| 2 | Entry docs start with frontmatter (`---` on line 1). |
| 3 | Strict docs carry no legacy example-folder/template names. |
| 4 | Every `.ps1` under `IstarFormat/` parses with zero errors. |
| 5 | Every `.ps1` carries UTF-8 BOM (PS 5.1 would otherwise corrupt box glyphs). |
| 6 | `ABECEDARIO_ASCII.txt` carries its UPPERCASE / NUMBERS / SYMBOLS anchors. |
| 7 | `ENCYCLOPEDIA_TUI.md` sections are contiguous 1..N (≥13). |
| 8 | `ENCYCLOPEDIA_WEB.md` sections are contiguous 1..N (≥14). |
| 9 | No legacy paths in code (`.py/.ps1/.cjs/.js/.html/.css`, incl. frozen-archive sweep). |
| 10 | Docs (`.md/.txt/.csv/.json/.html/.css/.js`) carry **no** BOM — BOM is `.ps1`-only. |
| 11 | Frozen skills: exactly 20 indexed folders; frontmatter present, `name` matches folder, body ≤500 lines. |
| 12 | Relative Markdown links resolve locally (scoped: root docs, Web indexes, frozen SKILL.mds, `IstarFormat/Frontend/docs`; external/anchor/out-of-checkout targets skipped). |
| 13 | Maintained docs carry no machine-specific paths (drive/user/home literals; evidence RESEARCH-VISUAL files and the checker script itself excluded). |
| 14 | ABECEDARIO glyph grid complete: A–Z + 0–9 present, 6 rows each with visible art. |
| 15 | No empty catch blocks in `.ps1` (commented probes pass; the checker script itself excluded). |
| 16 | No remote code execution (`Invoke-Expression`, `iex`, `[scriptblock]::Create(`) without a consumed marker ≤4 lines above, keyed by repo-relative path (official-installer / local-init / local-command-runner categories). Does **not** inspect downloads or self-update logic. |
| 17 | Every hex color in `DESIGN.md` appears in `IstarFormat/Frontend/web/shared/tokens.css`; the `HTML-Presentation-Starter` `styles.css` hex set is a subset of it; Lab `--sage-200`/`--sage-800` equal shared `:root`/`html.light` `--accent` (dark/light identity pairs). |
| 18 | Verbatim PS1 blocks stay identical across examples (CRLF→LF, trailing whitespace trimmed, SHA-256 compared): `Write-Step..Write-Info` helpers in Mini/Pack/Spicetify; ECO aliases hashtable in Ecosystem/Mini/Pack; `Get-IstarEcosystemTheme` and the dir/file/default trio in Ecosystem/Pack. |
| 19 | Lab serve/check parity: own JS served by `serve.js` equals own JS checked by `package.json` `scripts.check` (vendored gsap files excluded; `serve.js` itself must be checked). |

Note the deliberate divergence documented in `scripts/verify.ps1`: the legacy
default/`-Full` path runs this checker under Windows PowerShell 5.1, while
`-Only istarformat` (and CI) run it under `pwsh`. Do not switch shells
without identical-behavior evidence.

## `scripts/verify.ps1` levels

`pwsh -File scripts/verify.ps1` — exit 0 only if every selected check passes.

| Invocation | Checks | Meaning |
|---|---|---|
| _(default)_ | 7: Agents kernel sync · IstarKit contract tests (`node IstarKit/test/manifest.test.js`) · Skills validation · IstarFormat self-check (PS 5.1) · PowerShell parse sweep · Secret pattern sweep · Agents portability scan | Legacy fast hub gate. |
| `-Only hub` | 6 = default minus the IstarFormat self-check | Self-check belongs to the istarformat level (pwsh/CI form). |
| `-Only istarformat` | 7, in CI order: self-check (pwsh) · skills validation · web-assets sync `--check` · Design Lab `npm run check` · frozen-Python lint (ruff errors only: E9/F821/F822/F823) · skills pytest (4 routes) · tui-testing pytest (explicit SKIP counts as PASS when pywinpty/pyte absent) | Mirrors CI job `istarformat`. No IstarKit contract tests here (they need live config/gitignored fragment/global skills). |
| `-Only istaroc` | 2: Plugins/IstarOC typecheck + tests | CI `istaroc` parity. |
| `-Only istar-control` | 3: compileall + ruff + pytest (`uv`, MCPs/Istar-Control) | CI `istar-control` parity. |
| `-Only istar-control-panel` | 2: typecheck + tests (local assumes deps installed; CI does fresh `npm install`) | CI `istar-control-panel` parity. |
| `-Only editors-tools` | 2: Aider installer syntax (output-content gate: both OK markers required) · FreeAI role separation (`validate:roles`, read-only) | Deliberately excludes dirty-worktree/write-report/user-profile checks (see script header). |
| `-Only istarkit` | 1: safety + generator-regression (pinned schemas/AJV when installed, else simulated) + v2.4.1 schema gate + fragment-drift synthetics + IstarKit adapter tests (`node --test`) | Isolated; does not run live contract tests. Not part of default/hub/`-Full`. |
| `-Only neuron` | 1: `uv run --extra dev pytest` in Research/Neuron | Standalone only; deliberately **not** in `-Full`. |
| `-Full` | 21: default 7 + istaroc 2 + istar-control 3 + panel 2 + editors-tools 2 + istarformat extras 5 (sync, Lab check, Python lint, skills pytest, tui-testing pytest) | Self-check/skills/manifest are not duplicated. |

`-Only` wins over `-Full` when both are given. Local prerequisite contract:
the script assumes deps already installed (npm packages, `uv`/`uvx`, Python +
pytest/PyYAML) and fails loudly per check instead of installing silently,
exactly like CI provisioning. Heavy local invocations can wait on downloads:
bound the whole run with a runner-level timeout rather than waiting
unbounded (never kill unrelated processes).

`Skills/validate-skills.ps1` (inside the levels above): every top-level
`Skills/*/SKILL.md` must have valid YAML frontmatter (`name` == folder,
`description` a string ≤1024 chars), unique names, ≤500 lines recommended
(WARN only above that), and every backticked `` `references/…` `` path must
exist (cross-skill possessive references are ignored by design).

## CI jobs (`.github/workflows/ci.yml`)

Parity by construction: each job provisions deps, then calls the same
`verify.ps1 -Only <level>` entrypoint as local.

| Job | Runner | Provisioning → entrypoint |
|---|---|---|
| `istarkit` | ubuntu | Node 22 → `-Only istarkit` |
| `istar-control` | windows | `uv` + `uv sync --extra test --extra wgc` → `-Only istar-control` |
| `istar-control-panel` | ubuntu | Node 22 + fresh `npm install` → `-Only istar-control-panel` |
| `istaroc` | ubuntu | Presence guard on `Plugins/IstarOC/package.json` (tracked, so active): Node 22 + `npm install` → `-Only istaroc` |
| `istarformat` | windows (20 min) | Node 22 + Python 3.12 + `uv` + `pip install pytest PyYAML` → `-Only istarformat` (7 checks; validates the curated skill set, incl. any new skill) |

## Exact commands to leave the tree green before committing

Run from the hub root, in this order (bound each with a sane timeout;
captured output via temp redirect is fine):

```powershell
pwsh -File Skills/validate-skills.ps1
pwsh -File IstarFormat/Test-RepoDocs.ps1
pwsh -File scripts/verify.ps1
```

Expected healthy baselines at time of writing: skill validation reports the
full curated count with 0 errors (pre-existing line-count WARNs on two
legacy large skills are acceptable; a new skill must stay ≤500 lines in its
`SKILL.md`, `references/` files do not count toward that limit);
`Test-RepoDocs.ps1` reports its full pass count with 0 failures;
`scripts/verify.ps1` default reports 7 checks, 0 failed. If a pointer/index
edit legitimately changes a count, report the new exact count — do not force
the old number. After any fix, re-run the full suite, not just the failing
check.
