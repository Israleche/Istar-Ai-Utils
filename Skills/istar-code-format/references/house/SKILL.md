---
name: istar-code-format
description: "Apply Istar's house format before writing PowerShell TUIs, Markdown docs or ASCII banners. Use when the task is a .ps1 script, a banner, a menu, or when the user says 'como el formato', 'istar format', or references Istar-Pack / Istar-Format. Copies Mini-Tui-Starter and follows the ECO theme contract and L1-L4 glyph contract."
---

# Istar Code Format

Canonical source: `IstarFormat/` in this hub. Its examples win over generic
best practices.

## Locate the source

Resolve in this order and use the first path that exists:

1. Canonical copy inside this hub: `../../IstarFormat/` from this skill directory.
2. Environment variable `ISTAR_FORMAT_ROOT`.
3. Local machine path `S:/Proyectos/Istar-Format/` (historical default; merged into the hub on 2026-11-30).

If none exists, say so explicitly and fall back to
`istar-code-format-portable` for project-local references. Never invent a path.

Read `AGENTS.md` first; then load only the file the task needs:

| Task | Read/copy |
|---|---|
| New `.ps1` | `Proyectos-PS1-de-Ejemplo/Mini-Tui-Starter.ps1` whole; add only needed parts of `Istar-Pack.ps1` |
| Menu / panel / progress | `ENCYCLOPEDIA_TUI.md` matching §12–§13 |
| Banner | `ABECEDARIO_ASCII.txt` first 25 lines + horizontal-banner rule |
| ECO theme across tools | `Proyectos-PS1-de-Ejemplo/Istar-Ecosystem.ps1` ECO block verbatim; never dot-source |
| Fullscreen agent TUI | `Proyectos-PS1-de-Ejemplo/Agent-Tui.ps1` + `ENCYCLOPEDIA_TUI.md` §18–§19 |
| Interactive TUI test | `Skills/tui-testing/SKILL.md` (ConPTY + pyte + pytest) |

## Frontend tasks

For web/UI work, load `../../IstarFormat/Frontend/docs/WEB-DESIGN-SYSTEM.md`
before generating code, plus `web/shared/tokens.css` for exact values. It is the
normative IstarCloud system: flat UI, selective glass on floating layers, one
lavender accent, token-only colors, WCAG AA contrast, reduced-motion support and
explicit empty/loading/error states.

## Non-negotiable `.ps1` contract

1. `#Requires -Version 5.1` → `.SYNOPSIS/.DESCRIPTION/.NOTES/.EXAMPLE` → `[CmdletBinding()] param()` → `$ErrorActionPreference = 'Stop'`.
2. UTF-8 bootstrap and global `trap`; explicit `try/catch`, never empty.
3. `Verb-Noun` PascalCase functions; 4-space indent; single BOM in UTF-8 files.
4. Copy §12–§13 helpers verbatim (`Write-Step/Ok/Warn/Err/Info/Log`, box writers, progress, `Read-YesNo/AnyKey`, menu readers). Do not dot-source them.
5. `Write-BoxLine` takes `[string]$Text = ''`, not `Mandatory`.
6. L1 ASCII / L2 box-drawing / L3 emoji / L4 Nerd Fonts; degrade Braille→Classic in L1 and use ASCII bullets in non-VT consoles.

## Menu and banner rules

- Draw banner and box borders once; repaint only the two changed rows on each key.
- Compensate scroll after capturing `$menuTop`; keep Mini and canonical box geometry separate.
- Always paint the footer; capture its row after the hint.
- `Esc` exits, digits jump, `Enter` repositions the cursor.
- One banner is one 6-line block, single accent color, ≤66 columns; take glyphs from `ABECEDARIO_ASCII.txt`.

## Verification

- V1: `Parser::ParseFile` with zero errors and exactly one UTF-8 BOM.
- In `IstarFormat/`: `./Test-RepoDocs.ps1` must exit 0 after doc/example edits.
- Visual changes require a screenshot from the user; parsing does not catch wrapping or color.
- Interactive arrows need `Skills/tui-testing/`; piped runs only cover `Read-Host`.
