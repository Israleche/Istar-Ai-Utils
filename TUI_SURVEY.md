---
title: TUI Survey — Herramientas profesionales y qué absorber
description: Mapa de TUIs reales (lazygit, btop, Charm, Spectre, Rich, PS-nativo, finders) con veredicto portable/no-portable al house style.
version: 1.1.0
load-when: al elegir un patrón nuevo que no esté en ENCYCLOPEDIA_TUI.md
---

# TUI Survey — Herramientas profesionales

> Relevamiento 2026-09-17. Criterio: ¿qué idea sobrevive en un `.ps1`
> single-file compatible con PS 5.1? Lo que sí → `ENCYCLOPEDIA_TUI.md`;
> lo que no → documentado con el porqué. Patrones de agentes
> (opencode/Claude) viven en §17; técnicas VT en §16.

## 1. Full TUIs (pantalla completa, keyboard-first)

| Herramienta | Stack | Ideas que absorben | No portable |
|-------------|-------|-------------------|-------------|
| **lazygit** (73k⭐, Go/gocui) | Paneles + `?` ayuda contextual por panel, `Tab` cicla, `1–5` salta, `/` filtra todo + `Esc` limpia, `Space` toggle, `ctrl+z/y` undo/redo de TODO, comandos custom con contexto, `@` command log | `?` footer + `/` filtro en menús >12 items + undo_named ("Checkpoint…") | Rebase interactivo, grafos (requieren motor) |
| **lazydocker** (Go/gocui) | Logs + stats vivos lado a lado, mismo esqueleto lazygit | Panel doble "acción + log" para instaladores largos | — |
| **k9s** (Go) | Navegación por recursos con aliases cortos, skins YAML, plugins | Alias de una letra por vista + skins = §14 themes | Cluster manure (dominio, no patrón) |
| **btop++** (C++, v1.4.7) | Flags `-t` (tty: 16 colores + símbolos tty) y `-lc` (24→256 degradado), presets de layout 0–9, `terminal_sync`, menú game-style, teclas clicables (paridad mouse+teclado), follow-mode, min-width 80 | **Degradación runtime por flags** → `-Level` en el starter; presets → §14; `terminal_sync` → §16.3 | Truecolor gradients, mouse real |
| **htop** (C/ncurses) | `t` tree, `/` search vs `\` filter (distingue!), `.` sort-column, `k` menú de señales (sin tipear PIDs), F1 ayuda | Distinguir buscar vs filtrar; menús de acciones con nombre en vez de IDs crudos | — |

## 2. Script UX kits (la liga directa del house style)

| Herramienta | Forma | Ideas que absorben |
|-------------|-------|-------------------|
| **gum** (Charm, Go, Win via Scoop) | `choose/input/write/filter/confirm/file/pager/spin/style/table/log` como comandos | `choose --limit` = `Read-MenuSelection`; `confirm` (exit 0/1) = `Read-YesNo`; `spin --` corriendo un comando = spinner con label; `table -w` anchos = `Write-BoxKeyValue`; `log` niveles = status helpers |
| **huh** (Charm) | Forms con modo accesible para screen readers | Regla: toda TUI debe funcionar con output plano (`-NoPersist` + pipe ya lo dan) |
| **glow** (Charm) | Auto dark/light, `-w` wrap, `-p` pager, file/stdin/URL | Auto-detección antes que flags (precedente: `Get-TerminalLevel`); `-w` = `Update-BoxWidth` |
| **VHS** (Charm) | `.tape`: demos de TUI como código (Type/Sleep/Enter) | Nuestros smoke tests pipeados SON tapes manuales — nómbralos así |

## 3. Frameworks por lenguaje (vocabulario, no dependencia)

| Framework | Catálogo útil | Reglas de oro portables |
|-----------|---------------|------------------------|
| **Spectre.Console** (.NET, 40+ widgets) | Table/Tree/BarChart/Calendar/Figlet/Rule/Panel; prompts con validación + defaults; 80+ spinners; markup `[green]x[/]`; 20+ bordes | **Una sola operación live dueña de la terminal**; prompts con default visible; Status (spinner) vs Progress (barra) vs Live (pantalla) — no mezclar |
| **Rich** (Python) | `Live(refresh_per_second=4)` ("4fps se siente fluido"), transient vs persistente, `live.console.print` sobre el live, `screen=True`, `…` si la terminal es corta | Número concreto 4–8 fps para spinners (§2.5: 80–120ms ✓ compatible); **degradar con `…` al truncar** en vez de cortar seco |
| **Ink** (React/JS — Claude/Gemini CLIs) | Ver §17 | Componentes focusables = paneles lazygit; ancho reactivo = `Update-BoxWidth` |
| **Textual** (Python) | CSS para terminal, pilot testing | Pilot ≈ VHS ≈ smoke pipeado (misma idea, tres nombres) |

## 4. Nativo PowerShell (el techo del ecosistema)

| Herramienta | Estado 2026 | Veredicto house |
|-------------|-------------|-----------------|
| **Out-ConsoleGridView / Show-ObjectTree** (`ConsoleGuiTools`, Terminal.Gui) | Feature-complete, último release 0.7.7 (2024); fork comunitario **tui-cs/PSTui** (`ocgv`/`shot`); PS 7.2+ | **Vía de graduación oficial**: si tu script supera boxes+menús, gradúa a `ocgv` (filtro regex, sort, `Space` multi-select → pipeline, `Enter`/`Esc`, `-OutputMode`, `-Filter`, `-Title`) en vez de reinventarlo |
| **Out-GridView** (Desktop, PS7 reintroducido) | Solo Windows con Desktop | Solo si el público es Desktop-only; si no, `ocgv` |
| **PSMenu** (Sebazzz, módulo PS) | `Show-Menu` one-liner, callbacks con save/restore de cursor, callback = reloj vivo sobre el menú | Disciplina de cursor; callbacks para headers vivos |
| **PSFzf** (wrapper fzf) | Tab completion + pickers difusos | Patrón: `Test-CommandAvailable 'fzf'` (ya existe en Istar-Pack) → picker difuso si está, menú numerado si no |
| **PSReadLine** | Predictive IntelliSense, `F7History` vía `ocgv` (Get-Help Notes) | El historial con picker es el `@` command log de lazygit en PS |
| **oh-my-posh** | Temas JSON | Ya integrado (Istar-Pack §12, §14) |

## 5. Fuzzy finders (sintaxis que los usuarios ya saben)

fzb/skim comparten gramática: `espacio` = AND, `|` = OR, `!` = NOT, `^$` anchors,
`TAB` multi-select, `Enter` aceptar, `Esc` abortar, `--preview`, `--height`
(modo inline), `--phony` (selector sin fuzzy), `--header-lines` sticky header.
**Si agregas filtro a un menú house, clona esta gramática** — cero aprendizaje.

## 6. Top-10 portable (priorizado)

1. `-Level L1/L2/L3` runtime con auto-detect (btop `-t`) → **adoptado en starter**
2. `?` footer contextual por menú (lazygit) → `-Footer` (§17.5)
3. `/` filtro en menús largos, gramática fzf (fzf/skim/lazygit)
4. Truncar con `…` + degradar, nunca cortar seco (Rich)
5. Spinner 4–8 fps con label de paso actual (Rich + bubbles)
6. `gum confirm` = bool + exit code (`Read-YesNo` ✓ ya)
7. Tablas con anchos declarados (gum `table -w`, Spectre `Width()`)
8. Graduar a `ocgv`/`shot` antes de reinventar grids (PSTui)
9. Smoke pipeado = VHS tape (ya; nómbralo)
10. fzf si está, numerado si no (PSFzf + `Test-FzfAvailable`)

## 8. Puentes agente→TUI (testear lo interactivo)

Piped stdin solo alcanza `Read-Host`. Para `[Console]::ReadKey` /
`SetCursorPosition` (menús de flechas, pausas) el agente necesita una
consola real manejable. Adoptado en este repo: **pywinpty + pyte + pytest**
(skill `Skills/tui-testing/`), verificado E2E contra el starter.

| Puente | Plataforma | Veredicto |
|--------|-----------|-----------|
| **pywinpty (ConPTY) + pyte + pytest** | Windows 10 1809+ | **ADOPTADO** — wheels precompilados, sin compilador; `wait_for` con auto-poll (ConPTY entrega en ráfagas: un solo pump ve pantalla vieja) |
| **tmux** (`send-keys` + `capture-pane`) + skills (mitsuhiko, smux, eins78) + MCP (`libtmux-mcp`, `tmux-agents`) | Linux/macOS | Estándar Unix (terminal-bench, agentes multi-sesión). En Windows no es nativo — no instalar para esto |
| **node-pty** (ConPTY) + xterm.js | Win/Linux/Mac | Válido si tu harness ya es Node; aquí Python ganó por cero build |
| **wexpect** (puro Python, ctypes) | Windows | Plan B sin PTY real (consola oculta). Útil para CLIs línea-a-línea, no para asserts de pantalla |
| **curtaincall / tuiwright** (pytest + PTY + snapshots) | Unix-first (pexpect/PTY real) | Vigilar; en Windows sin verificar — no adoptar hasta probarlo aquí |
| **VHS** (Charm, `.tape`) | Linux/Mac (+ win sin confirmar) | Nuestros smokes pipeados ya son "tapes"; reevaluar si se necesita GIFs |
| **computer-use** (screenshots + SendKeys, skill + MCP locales) | Windows real | Último recurso: maneja CUALQUIER consola visible, pero lento y frágil para asserts |

## 9. Fuentes

- lazygit.dev (guide, keybindings, features) · lazydocker.com · k9s cheatsheet 2026
- `aristocratos/btop` README + manpage (`-t/-lc`, `terminal_sync`, presets) · htop.dev/man
- `charmbracelet/{gum,huh,glow,vhs}` READMEs · `spectreconsole` docs (widgets, live, async) · `Textualize/rich` live.rst
- `PowerShell/ConsoleGuiTools` (feature-complete notice → `tui-cs/PSTui`) · PSGallery 0.7.7 · `kelleyma49/PSFzf` · `junegunn/fzf` README (syntax, `--height`, `--phony`)
- `luoyuctl/awesome-tui-design-agenttrace` (btop DESIGN.md: notch titles, 3 graph modes)
