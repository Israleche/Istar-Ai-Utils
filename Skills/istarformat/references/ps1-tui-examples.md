# PowerShell, TUI and examples — house rules distilled

Distillate only. Canonical sources (repo-relative to hub root):

- `IstarFormat/AGENTS.md` §3 (non-negotiables), §4 (verification), §5
  (legacy paths), §6 (official-installer exception).
- `IstarFormat/Code Format Standards.md` — mandatory format, workflow,
  Quality Checklist. Read before writing any code.
- `IstarFormat/ENCYCLOPEDIA_TUI.md` — §12 house anatomy/bootstrap, §13
  shared helper contract, §14 themes, §15 troubleshooting, §16 web
  techniques, §18–§19 Agent-Tui; §1–§11 presentation vocabulary.
- `IstarFormat/Proyectos-PS1-de-Ejemplo/README.md` — example/helper index.
- `IstarFormat/ABECEDARIO_ASCII.txt` — banner glyphs and width table.
- `IstarFormat/TUI_SURVEY.md` — professional TUI map + portable top-10, for
  choosing a new pattern outside the encyclopedia.

Priority when sources conflict: example files > `AGENTS.md` +
`Code Format Standards.md` > language conventions > generic practices.

## `.ps1` skeleton (non-negotiables)

Every new script starts by copying `Mini-Tui-Starter.ps1` whole (or the
head + bootstrap of `Istar-Pack.ps1`), then:

```powershell
#Requires -Version 5.1
<#
.SYNOPSIS     ... one line ...
.DESCRIPTION  ... what/contract ...
.NOTES        File Name / Prerequisite / Encoding
.EXAMPLE      .\Script.ps1
#>
[CmdletBinding()]
param(...)
$ErrorActionPreference = 'Stop'
$ProgressPreference    = 'SilentlyContinue'
```

- **Encoding: UTF-8 with BOM, always** for `.ps1` (PS 5.1 reads BOM-less
  files as ANSI and corrupts box-drawing glyphs into parse errors; PS 7
  hides this, which is exactly why the checker enforces it). `.md`/`.txt`/
  `.csv` are UTF-8 **without** BOM. See `IstarFormat/.editorconfig`.
- Pure-ASCII source is the house trick: glyphs as `[char]0x…` codes, so the
  file is ASCII-safe *and* BOM'd. Bootstrap sets UTF-8 console + `chcp 65001`
  inside a probe catch (below).
- Naming: `Verb-Noun` PascalCase functions, 4-space indent, same comment
  language/format/position as the file you imitate — never mix styles.
  Entry point pattern: `Show-*` functions + `Start-App`.
- Global crash trap (starter): built-ins only, prints message + failing
  line, waits for a key, exits 1 — never close the window silently.

### Catches carry evidence

- Never a silent empty `catch {}`. The house pattern logs the failing
  context, e.g. `catch { Write-Verbose "Invalid version string: $_"; return $false }`
  for parse/validation probes, and `Write-Err ("...failed: " + $_.Exception.Message)`
  when the operation aborts.
- Sole exception: documented console-capability probes (UTF-8/chcp setup,
  cursor/RawUI, VT detection via `$Host.UI.SupportsVirtualTerminal`), where
  the catch carries a comment/`Write-Verbose` stating it is best-effort
  ("the host does not offer this capability") and execution continues.
  Checker §15 fails any `.ps1` whose catch body is whitespace-only.

## Remote execution and self-update (narrow exception)

Forbidden in new code: `irm`/`iex`, `Invoke-Expression`,
`[scriptblock]::Create(...)`, and self-update — **except** the official
installers already present in the PS1 examples. No new URLs, ever.

Every allowed use carries its exact marker comment **no more than 4 lines
before** the execution, and the user sees a visible warning that remote code
is about to run:

| Marker (exact text) | Allowed only in |
|---|---|
| `Official-installer exception (see IstarFormat/AGENTS.md):` | `Istar-Pack.ps1`, `Spicetify_Manager.ps1` (existing official installers only) |
| `Local-init exception (see IstarFormat/AGENTS.md):` | `Istar-Pack.ps1` profile templates (init text emitted into the generated profile, not executed by the script) |
| `Local-command-runner exception (see IstarFormat/AGENTS.md):` | `Agent-Tui.ps1` (runs the local command the user typed and confirmed via `Request-Permission`; never downloads) |

Checker §16 mechanics: a marker exempts only the **first** hit after it,
within 4 lines, keyed by repo-relative path (a same-named file elsewhere
cannot self-exempt); hits are `Invoke-Expression` / `iex` /
`[scriptblock]::Create(`. Downloads (`Invoke-WebRequest`, `Invoke-RestMethod`,
`irm`) and self-update logic are **not** checked by §16 — they are governed
by the convention below, so follow it manually.

**Safe self-update pattern** (distilled from `Invoke-SelfUpdate` in
`Spicetify_Manager.ps1`): download to a GUID temp file → abort + delete temp
if empty or first line (BOM stripped) does not match `^#Requires` → abort if
no parseable remote version → abort if not newer (unless forced) →
`Parser::ParseFile` the temp file and abort on any parse error → only then
replace. Never replace the running script with unvalidated content.

## TUI / ASCII pattern

- **Start from `Mini-Tui-Starter.ps1`** (~770 lines): bootstrap + crash trap,
  VT-gated helpers (no-op where the host lacks support, so PS 5.1 conhost
  and CI stay clean), `-Level` gating, palette/box tables, dual-mode menu,
  triple-permission + diff confirmation, spinner + live progress + summary,
  `Write-Question`, JSON settings, FadeIn banner art. Interactive redraw is
  clean; piped/non-interactive input passes through intact.
- **Copy helpers verbatim** from the shared contract
  (`ENCYCLOPEDIA_TUI.md` §12–§13): `Write-Step/Ok/Warn/Err/Info/Log`,
  `Write-Box*` family, `Write-ProgressBar` (Blocks/Dots/Arrow/Solid),
  `New/Update/Complete-Spinner`, `Read-YesNo`, `Read-AnyKey`,
  `Test-InteractiveConsole`, `Read-MenuSelection`, settings import/export,
  box-width/palette/console-size initializers. Port dual-mode menu,
  spinners, or themes from `Istar-Pack.ps1` only when needed.
- **Ecosystem theme contract:** the shared theme block (`ECO` in
  `Istar-Ecosystem.ps1`) is copied verbatim, single-file, no dot-sourcing.
  Active theme lives in the ecosystem JSON under the user profile
  (`$HOME/.istar/ecosystem.json`); known key in ecosystem wins over local
  settings at startup; theme changes write both files; legacy names resolve
  via aliases. `Istar-Pack`, `Spicetify_Manager`, `Agent-Tui` read+write;
  `Mini-Tui-Starter` only follows. Detail: `ENCYCLOPEDIA_TUI.md` §14.1.
- **Banners:** `ABECEDARIO_ASCII.txt` is a 6-line ANSI Shadow alphabet,
  uppercase A–Z + digits + symbols only (uppercase the title first).
  Concatenate row *i* across glyphs (1 space between) = banner line *i*.
  Widths are per-glyph variable (longest of its 6 rows; e.g. M/W widest,
  most letters narrower — measured table in the file's "Width notes").
  Rows are ragged, **not** padded: never trim trailing spaces in banner
  arrays or formatters will break the block. Glyph levels L1–L4 and panel
  vocabulary: `ENCYCLOPEDIA_TUI.md` §1–§11 matching section.

## Example map

### PowerShell (`IstarFormat/Proyectos-PS1-de-Ejemplo/`)

| File | Use as |
|---|---|
| `Mini-Tui-Starter.ps1` | **Starting point for any new `.ps1`** — copy whole, build on top |
| `Istar-Pack.ps1` | Full style reference (~2,200 lines): dual-mode menu, spinners, 6-theme system, ecosystem publisher; primary reference until the former template is restored |
| `Agent-Tui.ps1` | Fullscreen opencode-style clone (~1,300 lines): alt-screen engine, ticks, typeahead, sessions — see encyclopedia §18–§19 |
| `Spicetify_Manager.ps1` | Second real TUI (~2,650 lines): online catalog + marked official-installer/self-update patterns |
| `Istar-Ecosystem.ps1` | Shared theme contract block to copy verbatim |

### Web (`IstarFormat/Proyectos-Web-de-Ejemplo/`, index in its `README.md`)

| Example | What it demonstrates |
|---|---|
| `Istar-Design-Lab/` | Provisional shared identity; 7 hash-routed surfaces (presentation `#inicio`, Claw `#claw`, Cloud `#cloud`, components `#componentes`, motion `#movimiento`, materials `#materiales`, creative `#creativo`). Needs `npm install` → `npm start`; `npm run check` = syntax gate. Start at its "Mapa para agentes" |
| `IstarCloud-Design-System/` | Runnable Cloud tokens/states example (synced tokens; frozen example `theme.js` by design) |
| `Istar-Identity-Draft/` | Earlier static identity draft (SVG, adaptive glass/motion) — comparison only |
| `HTML-Presentation-Starter/` | Accessible slides: keyboard nav, reduced motion, live announcements |
| `Vite-Vanilla-TypeScript/` | Minimal typed Vite baseline, no UI framework |
| `Astro-Blog-Starter/` | Official content-focused Astro blog starter (collections, MD/MDX) |
| `Agent-Blog-Generator/` | Bun/TS static blog generator with agent-editable boundaries |
| `Motion-Primitives-Animated-Number/` | Isolated licensed component reference (not runnable standalone) |

Static hand-authored examples open directly; imported upstream snapshots keep
their own licenses, pins, and runtime needs — read the per-project
`ISTAR-README.md`/notes before reusing assets or code. Examples are
references, not a universal product theme.

## Verify PS1/TUI work

- Parse: `Parser.ParseFile` zero errors (checker §4) + BOM present (§5) +
  no empty catch (§15) + no unmarked remote exec (§16).
- Legacy-path sweep: no old example-folder names in `.py/.ps1/.cjs/.js/.html/.css`
  (checker §9) — the former template name is gone since the v2.0.0 cleanup;
  starter = `Mini-Tui-Starter.ps1`, full reference = `Istar-Pack.ps1`.
- Interactive behavior: pipe a menu choice non-interactively (starter
  `.EXAMPLE` shows `"3" | .\Mini-Tui-Starter.ps1 -NoPersist`) and/or run the
  headless TUI tests via the `tui-testing` sister skill when a desktop
  session is available; otherwise say the interactive pass was not run.
