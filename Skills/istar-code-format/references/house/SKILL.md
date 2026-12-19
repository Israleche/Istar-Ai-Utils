---
name: istar-code-format-house
description: "Compact house-format snapshot for Istar PowerShell scripts, TUIs and ASCII banners: Mini-Tui-Starter, ECO theme, L1-L4 glyphs, menu repaint and banner geometry. Use when you need the PS1/TUI detail without loading the full IstarFormat encyclopedias, or when the user says 'como el formato' or 'istar format'. The canonical source is IstarFormat/; its examples win over this snapshot."
---

# Istar Code Format: house snapshot

Canonical source: `IstarFormat/` in this hub. Its examples win over generic
best practices and over this snapshot. Contract detail lives in
`IstarFormat/AGENTS.md` and `IstarFormat/Code Format Standards.md`.

## Locate the source

Resolve in this order and use the first path that exists:

1. `$env:ISTAR_FORMAT_DIR` (the `IstarFormat/` root).
2. The hub copy: `IstarFormat/` at the repository root (this file lives at
   `Skills/istar-code-format/references/house/`).

If neither exists, say so explicitly and fall back to
`references/portable/SKILL.md` for project-local references. Never invent a
path.

Read `IstarFormat/AGENTS.md` first; then load only the file the task needs:

| Task | Read/copy |
|---|---|
| New `.ps1` | `IstarFormat/Proyectos-PS1-de-Ejemplo/Mini-Tui-Starter.ps1` whole; add only needed parts of `IstarFormat/Proyectos-PS1-de-Ejemplo/Istar-Pack.ps1` |
| Menu / panel / progress | matching §12–§13 of `IstarFormat/ENCYCLOPEDIA_TUI.md` |
| Banner | first 25 lines of `IstarFormat/ABECEDARIO_ASCII.txt` + horizontal-banner rule |
| ECO theme across tools | ECO block of `IstarFormat/Proyectos-PS1-de-Ejemplo/Istar-Ecosystem.ps1` verbatim; never dot-source |
| Fullscreen agent TUI | `IstarFormat/Proyectos-PS1-de-Ejemplo/Agent-Tui.ps1` + `IstarFormat/ENCYCLOPEDIA_TUI.md` §18–§19 |
| Interactive TUI test | `Skills/tui-testing/SKILL.md` (ConPTY + pyte + pytest) |
| Web/design work | outside this skill: `Skills/istarformat/SKILL.md` |

## Non-negotiable `.ps1` contract

1. `#Requires -Version 5.1` → `.SYNOPSIS/.DESCRIPTION/.NOTES/.EXAMPLE` → `[CmdletBinding()] param()` → `$ErrorActionPreference = 'Stop'`.
2. UTF-8 bootstrap and a global `trap`; explicit `try/catch`, never empty.
3. `Verb-Noun` PascalCase functions; 4-space indent; single BOM in UTF-8 files.
4. Copy §12–§13 helpers verbatim (`Write-Step/Ok/Warn/Err/Info/Log`, box writers, progress, `Read-YesNo/AnyKey`, menu readers). Do not dot-source them.
5. `Write-BoxLine` takes `[string]$Text = ''`, not `Mandatory`.
6. L1 ASCII / L2 box-drawing / L3 emoji / L4 Nerd Fonts; degrade Braille→Classic in L1 and use ASCII bullets in non-VT consoles.

## Menu and banner rules

- Draw banner and box borders once; repaint only the two changed rows on each key.
- Compensate scroll after capturing `$menuTop`; keep Mini and canonical box geometry separate.
- Always paint the footer; capture its row after the hint.
- `Esc` exits, digits jump, `Enter` repositions the cursor.
- One banner is one 6-line block, single accent color, ≤66 columns; take glyphs from `IstarFormat/ABECEDARIO_ASCII.txt`.

## Verification

- Parse: `[System.Management.Automation.Language.Parser]::ParseFile` with zero errors and exactly one UTF-8 BOM.
- In IstarFormat: `IstarFormat/Test-RepoDocs.ps1` must exit 0 after doc/example edits.
- Visual changes require a screenshot from the user; parsing does not catch wrapping or color.
- Interactive arrows need `Skills/tui-testing/SKILL.md`; piped runs only cover `Read-Host`.
