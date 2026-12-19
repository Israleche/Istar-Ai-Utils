---
name: istar-code-format
description: "Applies Istar's house code format to PowerShell scripts, TUIs and ASCII banners, using the IstarFormat/ examples as the source of truth. Use when asked for IstarFormat, Istar format, el formato, Istar-Pack or Istar's working conventions, or when writing or reviewing a .ps1, menu, panel, progress bar or banner in house style. Not for web, design or token work →istarformat; not for generic PowerShell/bash scripting with no Istar surface →shell; not for headless interactive TUI tests →tui-testing."
---

# IstarFormat: code format, PS1 TUI and banners

`IstarFormat/` is the source of truth for Istar's code format and working
references. Do not substitute a summary, historical copy, or invented rules
for its current documentation.

Disambiguation: this skill covers code format, PowerShell TUIs and ASCII
banners only. For the full-framework router (web, design, tokens, agents,
checker) use `/istarformat` (`Skills/istarformat/SKILL.md`); for TUI test
harnesses use `Skills/tui-testing/SKILL.md`.

Paths are hub-relative from the repository root (`IstarFormat/...`,
`Skills/...`) unless a section says otherwise. Never hardcode a machine path.

## Locate and read

1. Resolve the `IstarFormat/` root: first `$env:ISTAR_FORMAT_DIR` if set, else
   `../../IstarFormat/` relative to this skill's directory (the hub copy).
   There is no absolute fallback: if neither exists, say so and use only
   verified project-local conventions; never invent a path.

   ```powershell
   $candidates = @($env:ISTAR_FORMAT_DIR, (Join-Path $skillDir '..\..\IstarFormat'))
   $root = $candidates |
       Where-Object { $_ -and (Test-Path -LiteralPath $_) } |
       Select-Object -First 1
   if (-not $root) { throw 'IstarFormat not found: set ISTAR_FORMAT_DIR or use the hub copy' }
   ```

   Confirm `IstarFormat/AGENTS.md` and `IstarFormat/Code Format Standards.md`
   exist under `$root` before using it.

2. Read `IstarFormat/AGENTS.md` first. Before writing code, read
   `IstarFormat/Code Format Standards.md` and follow its task routing; load
   only the matching sections and examples (names → grep → sections → full
   file).
3. Read the target project's instructions and examples too. Explicit user
   instructions and higher-priority constraints win; never silently replace
   an explicit IstarFormat request with portable mode.
4. Apply the guidance, then verify (see below).

## Task entry points

| Task | Start with |
|---|---|
| New PowerShell script | `IstarFormat/Proyectos-PS1-de-Ejemplo/Mini-Tui-Starter.ps1` (copy whole) and `IstarFormat/Code Format Standards.md`; `IstarFormat/Proyectos-PS1-de-Ejemplo/Istar-Pack.ps1` only for advanced patterns; template decision in `IstarFormat/AGENTS.md` §2 |
| TUI, panel or progress | matching `§12–§13` of `IstarFormat/ENCYCLOPEDIA_TUI.md` |
| ASCII banner | `IstarFormat/ABECEDARIO_ASCII.txt` (first 25 lines explain usage) |
| ECO theme | ECO block of `IstarFormat/Proyectos-PS1-de-Ejemplo/Istar-Ecosystem.ps1` verbatim; never dot-source it |
| Fullscreen agent TUI | `IstarFormat/Proyectos-PS1-de-Ejemplo/Agent-Tui.ps1` + `IstarFormat/ENCYCLOPEDIA_TUI.md` §18–§19 |
| Interactive TUI testing | `Skills/tui-testing/SKILL.md` |
| Format question | Quality Checklist in `IstarFormat/Code Format Standards.md` |
| Project-neutral format matching | `references/portable/SKILL.md` |
| Detailed house snapshot | `references/house/SKILL.md` |
| Web, design or tokens (out of scope) | `Skills/istarformat/SKILL.md` |

## House contract (what agents get wrong)

Priority: examples in IstarFormat win over the written standards
(`IstarFormat/AGENTS.md`, `IstarFormat/Code Format Standards.md`), which win
over language conventions and generic best practices.

- `.ps1` skeleton: `#Requires -Version 5.1` → comment help
  (`.SYNOPSIS/.DESCRIPTION/.NOTES/.EXAMPLE`) → `[CmdletBinding()] param()` →
  `$ErrorActionPreference = 'Stop'`.
- Encoding: `.ps1` UTF-8 with BOM (PowerShell 5.1 corrupts box-drawing without
  it); `.md/.txt/.csv` without BOM.
- Helpers: copy the `§12–§13` helpers verbatim
  (`Write-Step/Ok/Warn/Err/Info/Log`, box writers, progress,
  `Read-YesNo/AnyKey`, menu readers); never dot-source them. `Write-BoxLine`
  takes `[string]$Text = ''`, not `Mandatory`.
- Glyph levels: L1 ASCII / L2 box-drawing / L3 emoji / L4 Nerd Fonts; degrade
  Braille→Classic and use ASCII bullets outside VT consoles. The L1 fallback
  must define every key the Unicode box uses: a missing `Bullet` once dropped
  the selected-row marker.
- Menu repaint: draw banner and borders once, repaint only changed rows,
  always paint the footer; compensate scroll after capturing `$menuTop`.
  `Esc` exits, digits jump, `Enter` repositions the cursor.
- Banner: one 6-line block, single accent color, ≤66 columns, glyphs from
  `IstarFormat/ABECEDARIO_ASCII.txt`.
- Never a silent `catch {}`: catches carry evidence or a comment naming the
  console-capability probe (`IstarFormat/AGENTS.md` §3).
- No remote code execution or self-update in new code except the marked
  official-installer pattern already in the examples
  (`IstarFormat/AGENTS.md` §6).

## Verify before saying done

- Syntax: the `.ps1` parses with zero errors and has exactly one UTF-8 BOM;
  edited `.md` frontmatter parses.
- Docs/examples edited inside IstarFormat: `IstarFormat/Test-RepoDocs.ps1`
  exits 0.
- Visual/TUI change: a screenshot or a `Skills/tui-testing/SKILL.md` run
  proves wrapping and color; parsing alone cannot.
- Interactive keys: `Skills/tui-testing/SKILL.md`; piped input only covers
  `Read-Host`.
- Report what was actually run, with counts. "Should parse" is not "parses".
