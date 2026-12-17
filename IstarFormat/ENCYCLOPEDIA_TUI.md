---
title: TUI Visual Encyclopedia
description: Vocabulario visual para TUIs PowerShell/CLI. Glyphs L1-L4, panels, progress, paletas. Leer por sección, no entero.
version: 4.12.0
load-when: al construir o modificar una TUI, panel, progress bar o banner
---

# TUI Visual Encyclopedia

> **Version 4.12.0** — Universal reference for building Text User Interfaces in
> PowerShell (and other CLI languages). Designed for both human developers and
> AI agents: every glyph is tagged with a compatibility level so you can
> reason about portability without running the script.

This document is the companion reference for the house templates in
`Proyectos-PS1-de-Ejemplo/` — `Istar-Pack.ps1` (full style reference) and
`Spicetify_Manager.ps1` (second example); template choice for a new script:
`AGENTS.md` §2. The templates implement the core
of what is described here (box system, status helpers, progress, spinners,
menus, settings); the gallery rows (§2.4 candidates, §7, §8) are opt-in
vocabularies you add via §10. This document is the canonical visual
vocabulary to consult when extending or rebranding a template, or when
authoring a brand-new tool that should match the house
style. Templates are single-file deliverables: **copy** the helpers you need
into your script, don't dot-source them.

---

## How to read this document

Each section opens with a short intent statement, followed by glyph tables.
Every glyph is annotated with a **compatibility level**:

| Level | Tag              | Meaning                                                                |
| ----- | ---------------- | ---------------------------------------------------------------------- |
| L1    | `UNIVERSAL-ASCII` | 100% safe. Works in legacy `cmd.exe`, MS-DOS, PS 5.1 conhost, any UNIX terminal. No encoding setup required. |
| L2    | `UTF8-STANDARD`   | Requires `chcp 65001` or `[Console]::OutputEncoding = UTF8` on Windows. Native on Linux/macOS. |
| L3    | `MODERN-EMOJI`    | Works in Windows Terminal, VS Code Terminal, PS 7+, modern Linux/macOS terminals. Fails on old `cmd.exe`. |
| L4    | `NERD-FONTS`      | Requires a patched dev font (FiraCode NF, Meslo, Cascadia NF).          |

### Master column-width rule (for AI agents computing padding)

- **L1 / L2 / L3 box-drawing characters** occupy exactly **1 column** in any
  monospaced font.
- **L3 emojis and L4 nerd-font icons** occupy **2 columns** in most modern
  terminals (Windows Terminal, Alacritty, iTerm2).
- When computing `padding = inner_width - text_length`, subtract **2** for
  every emoji and **1** for every box-drawing character.

### AI parsing hints

When an AI agent reads this file and needs to render a panel, it should:
1. Pick a compatibility level based on the target terminal (default L2).
2. Select glyphs only from that level or below.
3. Compute padding using the master column-width rule above.
4. Use the box-drawing helpers from `Proyectos-PS1-de-Ejemplo/Istar-Pack.ps1`
   (`Write-BoxTop`, `Write-BoxLine`, `Write-BoxSeparator`, `Write-BoxSubtitle`,
   `Write-BoxKeyValue`, `Write-BoxBottom`, `Write-Box`) — they already
   implement these rules. Copy them into your script (single-file pattern).

---

## Section 1 — Platform / Shell / Subsystem compatibility matrix

| Level | Tag                | cmd.exe (legacy) | cmd.exe (Win11) | PS 5.1 conhost | PS 7+ Windows | Linux Bash/Zsh | macOS Terminal/iTerm2 |
| ----- | ------------------ | :--------------: | :-------------: | :------------: | :-----------: | :------------: | :-------------------: |
| L1    | UNIVERSAL-ASCII    |        ✅        |       ✅        |       ✅       |      ✅       |       ✅       |          ✅           |
| L2    | UTF8-STANDARD      |        ⚠️ a       |       ✅        |       ⚠️ a      |      ✅       |       ✅       |          ✅           |
| L3    | MODERN-EMOJI       |        ❌        |       ✅        |       ❌       |      ✅       |       ✅       |          ✅           |
| L4    | NERD-FONTS         |        ❌        |       ⚠️ b       |       ❌       |      ⚠️ b      |       ⚠️ b      |          ⚠️ b           |

> _a_ Requires `chcp 65001` or `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8`.
> _b_ Depends on the configured terminal font, not the shell.

---

## Section 2 — Block characters & progress-bar systems

### 2.1 Vertical block fractions (L2/L3)

Useful for vertical progress bars and equalizers. Each character is 1 column wide.

```
█ ▉ ▊ ▋ ▌ ▍ ▎ ▏ ▐ ░ ▒ ▓ ▔ ▕ ▖ ▗ ▘ ▙ ▚ ▛ ▜ ▝ ▞ ▟
```

### 2.2 Horizontal fractional sparklines (L3)

Ideal for single-line CPU/RAM micro-graphs.

```
▂ ▃ ▄ ▅ ▆ ▇ █
```

### 2.3 Braille matrix (L3)

High-density dots for micro-graphs or high-fidelity spinners.

```
⠋ ⠙ ⠹ ⠸ ⠼ ⠴ ⠦ ⠧ ⠇ ⠏ ⠁ ⠂ ⠄ ⠆ ⠝ ⠟ ⠽ ⠫ ⠻ ⠉ ⠚ ⠒
```

### 2.4 Progress bars — what the templates actually ship

Both house templates implement `Write-ProgressBar` with **exactly these four
styles** (verified in `Istar-Pack.ps1` §7 and `Spicetify_Manager.ps1`). Do not
invent style names — `ValidateSet` rejects them:

| `-Style` | Level | Fill → Empty | Looks like |
| -------- | :---: | ------------ | ---------- |
| `Blocks` (default) | L2 | `█` (U+2588) → `░` (U+2591) | `  [██████░░░░░░░░░░░░░░░░░░░░░░░░]  20%  Label` |
| `Dots` | L2 | `●` (U+25CF) → `○` (U+25CB) | same shape, dotted |
| `Arrow` | L1 | `=` + `>` → `.` | `  [======>.......................]  20%  Label` |
| `Solid` | L2 | `▓` (U+2593) → space | same shape, half-dense |

Contract details (copy these, don't redesign):

- Signature: `-Percent` (int, clamped 0–100), `-Style`, `-Width = 30`, `-Label`.
- Renders `  [<bar>] <pct, 3-wide>  <Label>` in `$Script:Palette.Accent`.
- `Arrow` draws `('=' * ($filled - 1)) + '>'`; at 0% the bar is all dots.
- `-Live`: rewrites a single line in place (carriage return + full-width pad
  erases the prior frame — L1-safe, no ANSI, no scroll). Pair with hidden
  cursor + elapsed label; release the line with `Write-Host ''` when done.

#### Gallery — candidate styles for §10.5 (NOT shipped, add via `switch`)

Industrial density (`█▓▒░` quartiles), fractional fluid (`█▍` + spaces),
geometric (`●○` / `■▢` / `◆◇`), single-thread (`▕███░░░▏`). Use glyphs at or
below your target terminal's level (§1).

### 2.5 Spinners — what the templates actually ship

Both house templates implement `New-Spinner` with **exactly these four
styles** (`ValidateSet` rejects anything else). The spinner is **synchronous
and repaints in place**: `New-Spinner` captures `[Console]::CursorTop`,
`Update-Spinner` jumps back with `[Console]::SetCursorPosition(0, $Top)`, and
`Complete-Spinner` closes the line. Never use emoji frames here — a 2-column
glyph breaks the in-place repaint math.

| `-Style` | Level | Real frames (from `Istar-Pack.ps1` §8) |
| -------- | :---: | -------------------------------------- |
| `Braille` (default) | L3 | 6 frames: `⠋ ⠙ ⠹ ⠸ ⠼ ⠴` |
| `Block` | L2 | 4 quadrant blocks: `▖ ▘ ▝ ▒` |
| `Classic` | L1 | `\| / - \` |
| `Geometric` | L2 | `◤ ◥ ◢ ◣` |

Keep frame counts between 4 and 12 for smooth animation at 80–120 ms per
frame. Emoji spinners (e.g. lunar phases) are NOT shipped — re-add via §10.6
if you need one, remembering each frame costs 2 columns in padding math.
The full trio (`New/Update/Complete-Spinner`) is ported in
`Mini-Tui-Starter.ps1` §7b with L1 auto-degrade (Braille → Classic).

---

### 2.6 Ready-made animation chart (copy, don't invent)

Curated terminal-safe sets (all frames exactly 1 column; emoji/2-col sets
excluded). Sources: cli-spinners (MIT, sindresorhus — interval included),
Charm bubbles (FPS stated), Spectre reference (90 styles), spych.

| Set | Frames | Interval | Source | Use |
|-----|--------|----------|--------|-----|
| `dots` | ⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏ (10) | 80ms | cli-spinners | Default think spinner (Agent-Tui `$Script:SpinnerSets`) |
| `line` | `- \ | /` | 100ms | cli-spinners / bubbles | L1 fallback (pure ASCII) |
| `arc` | ◐◓◑◒ | 100ms | spych ("Claude-style") | Modelled as "working" |
| `circle` | ○◎●◎ | 120ms | spych | Pulse alternative |
| `pulse` | ·•●• | 120ms | spych | Subtle, text-adjacent |
| `bounce` | ⠁⠂⠄⡀⠄⠂ | 100ms | spych | Playful |
| `box` | ▖▘▝▗ | 100ms | cli-spinners `boxBounce` | Geometric |
| `hamburger` | ☱☲☴☲ | 300ms | bubbles | ⚠️ 2 columns (U+2631 W) — only with ×2 padding math |
| `ellipsis` | '' '.' '..' '...' | 333ms | bubbles | L1-safe trailing dots |
| `meter` | ▱▱▱→▰▰▰→▱▱▱ | ~140ms | bubbles | Mini progress-as-spinner |
| `star` | ✶✸✹✺✹✷… | ~70ms | cli-spinners | Celebratory (L2) |

Rules: match the tick to the interval (dots = 10 frames → ~100ms tick ≈
1 cycle/s); keep L1 to ASCII sets (`line`, `ellipsis`); Ambiguous-width
glyphs (○●·•◐, EAW class A) render 1 col on Western terminals — verified
by `test_render_units.py`, which rejects W/F. Emoji sets (globe, moon,
monkey) are 2-col: never inside 1-col math.

---

## Section 3 — Frames, borders, and intersection matrices

The template uses **modern curved corners** by default. Other styles are
documented here so you can swap them in by editing the `$Script:Box` table.

### 3.1 Thin single line (L2) — 1 column

```
Esquinas: ┌ ┐ └ ┘
Líneas:   ─ │
Cruces:   ├ ┤ ┬ ┴ ┼
```

### 3.2 Thick single line (L3) — 1 column

```
Esquinas: ┏ ┓ ┗ ┛
Líneas:   ━ ┃
Cruces:   ┣ ┫ ┳ ┻ ╋
```

### 3.3 Industrial double line (L2) — 1 column

```
Esquinas: ╔ ╗ ╚ ╝
Líneas:   ═ ║
Cruces:   ╠ ╣ ╦ ╩ ╬
```

### 3.4 Curved elegant line (L3) — **default in this template**

```
Esquinas: ╭ ╮ ╰ ╯
Líneas:   ─ │
Cruces:   ├ ┤ ┬ ┴ ┼
```

### 3.5 Dashed lines (L3)

```
2-point:  ╌ ╎
3-point:  ╍ ╏
4-point:  ┄ ┆
Alternate: ┈ ┊
```

### 3.6 Hybrid matrices (L3)

Useful when crossing single and double lines in the same panel.

```
╒ ╕ ╘ ╛ ╞ ╡ ╤ ╧ ╪ ╓ ╖ ╙ ╜ ╟ ╢ ╥ ╨ ╫
```

---

## Section 4 — Hierarchical connectors (trees & pipelines)

### 4.1 Standard tree structure (L2)

```
├──  intermediate node
└──  terminal node
│    vertical continuity conductor
├─── extended intermediate node
└─── extended terminal node
```

### 4.2 Procedural flow indicators (L2/L3)

```
──►   ├──►   └──►   ═►   ╘══►   ╘══>
➔     ➔     🡪     🡫     🡨     🡩
↳     ↴     ↱     ↲
```

---

## Section 5 — Micro-contextual state glyphs

Each state has three levels: L1 (text), L2 (Unicode), L3 (emoji). Pick the
level that matches your terminal.

### 5.1 Success / completed

| Level | Glyphs                                            |
| ----- | ------------------------------------------------- |
| L1    | `[+]` `[OK]` `[DONE]` `(Y)` `V`                   |
| L2    | `✔` `✓` `[✔]` `(✓)` `►` `▶` `▲`                   |
| L3    | 🟢 🟩 ✅ ✔️ 🗲                                       |

### 5.2 Warning / action required / pause

| Level | Glyphs                                            |
| ----- | ------------------------------------------------- |
| L1    | `[!]` `[?]` `[WARN]` `[WAIT]`                     |
| L2    | `⚠` `[⚠]` `⚡` `[⚡]` `♦` `❖`                       |
| L3    | 🟡 🟨 ⚠️ 🔸 🔶 ⏳                                       |

### 5.3 Error / critical / exception

| Level | Glyphs                                            |
| ----- | ------------------------------------------------- |
| L1    | `[x]` `[-]` `[ERR]` `[FAIL]` `(N)`                |
| L2    | `✖` `✗` `[✖]` `(x)` `■` `◄` `◀` `▼`                |
| L3    | 🔴 🟥 ❌ 🛑 ⛔ 💥                                       |

### 5.4 Information / audit / log

| Level | Glyphs                                            |
| ----- | ------------------------------------------------- |
| L1    | `[i]` `[*]` `[INFO]` `[LOG]`                      |
| L2    | `ⓘ` `ℹ` `[ⓘ]` `(i)` `▫` `▪`                        |
| L3    | 🔵 🟦 ℹ️ 🔹 🔷 📋                                       |

> **Template convention (verified):** the inline status helpers (`Write-Step`,
> `Write-Ok`, `Write-Warn`, `Write-Err`, `Write-Info`, `Write-Log`) use the
> **L1** bracket form — `  > `, `  [+] `, `  [!] `, `  [x] `, `  [i] `,
> `  [LOG HH:mm:ss] ` (gated by `$Script:Settings.DebugMode`) — so they render
> in every terminal. Each helper reads its **color** from `$Script:Palette`;
> to go L2/L3, edit the **marker strings in the helper bodies**, never the
> palette (it holds colors, not glyphs). Full contract in §13.

---

## Section 6 — Massive horizontal separators

Copy a full line to visually isolate blocks of output.

### L1 — Pure ASCII

```
--------------------------------------------------------------------------------
================================================================================
________________________________________________________________________________
################################################################################
********************************************************************************
```

### L2 — Solid Unicode

```
────────────────────────────────────────────────────────────────────────────────
════════════════════════════════════════════════════════════════════════════════
▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒
```

### L3 — Heavy modern

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌
❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖❖
```

---

## Section 7 — Thematic icon metadata (L3)

Easy to interpret by humans and LLMs as visual flags/tags. Each emoji occupies
**2 columns** in most modern terminals — subtract 2 from the inner width when
computing padding.

| Icon | Meaning                  | Icon | Meaning                | Icon | Meaning                |
 ---- | ------------------------ | ---- | ---------------------- | ---- | ----------------------
| ⚙️    | Settings / SysConfig     | 🛠️   | Maintenance / Build    | 📦   | Modules / Extensions   |
| 🚀   | Deploy / Launch          | 📂   | Directories / Paths    | 📄   | Files / Scripts        |
| 💻   | Terminal / Processes     | 🔒   | Security / Encryption  | 🔑   | Keys / Credentials     |
| 🌐   | Internet / Network       | 📡   | Connection / Sockets   | 📊   | Statistics / Telemetry |
| 💾   | Save / Backup            | 🔍   | Search / Scan          | ⏱️   | Timeouts / Cron        |
| 🗑️   | Delete / Flush           | 🔔   | Alerts / Events        | 📥   | Download / Update      |

---

## Section 8 — Single-line Unicode typefaces (mock fonts)

For injecting stylized words without breaking the console grid with a giant
ASCII banner.

### 8.1 Monospaced typewriter

```
𝙰 𝙱 𝙲 𝙳 𝙴 𝙵 𝙶 𝙷 𝙸 𝙹 𝙺 𝙻 𝙼 𝙽 𝙾 𝙿 𝚀 𝚁 𝚂 𝚃 𝚄 𝚅 𝚆 𝚇 𝚈 𝚉
𝚊 𝚋 𝚌 𝚍 𝚎 𝚏 𝚐 𝚑 𝚒 𝚓 𝚔 𝚕 𝚖 𝚗 𝚘 𝚙 𝚚 𝚛 𝚜 𝚝 𝚞 𝚟 𝚠 𝚡 𝚢 𝚣
𝟶 𝟷 𝟸 𝟹 𝟺 𝟻 𝟼 𝟽 𝟾 𝟿
```

### 8.2 Bold sans-serif (mathematical)

```
𝐀 𝐁 𝐂 𝐃 𝐄 𝐅 𝐆 𝐇 𝐈 𝐉 𝐊 𝐋 𝐌 𝐍 𝐎 𝐏 𝐐 𝐑 𝐒 𝐓 𝐔 𝐕 𝐖 𝐗 𝐘 𝐙
𝐚 𝐛 𝐜 𝐝 𝐞 𝐟 𝐠 𝐡 𝐢 𝐣 𝐤 𝐥 𝐦 𝐧 𝐨 𝐩 𝐪 𝐫 𝐬 𝐭 𝐮 𝐯 𝐰 𝐱 𝐲 𝐳
𝟎 𝟏 𝟐 𝟑 𝟒 𝟓 𝟔 𝟕 𝟖 𝟗
```

### 8.3 Reverse-circled block digits

```
❶ ❷ ❸ ❹ ❺ ❻ ❼ ❽ ❾ ⓿
🅛 🅞 🅖 🅘 🅝  🅢 🅣 🅤 🅢
```

---

## Section 9 — Full maquetted examples (copy & paste)

### Example 1 — Advanced control panel with double line and hybrid indicators (L2)

```
╔══════════════════════════════════════════════════════════════════════════╗
║                    SPICETIFY MANAGER - CONTROL PANEL                    ║
╠══════════════════════════════════════════════════════════════════════════╣
║                                                                          ║
║  ⚙️ Entorno del Sistema:                                                 ║
║  ├── Directorio de Spicetify ....... [ %APPDATA%\spicetify     ]      ║
║  ├── Estado de Spotify Desktop ...... [ ✔ ONLINE ]                       ║
║  └── Aplicación Automática (Hook) .. [ ⚡ ENABLED ]                      ║
║                                                                          ║
║  📊 Estado de la Instalación Actual:                                     ║
║  ├─ Descargando Componentes Core [████████████████████░░░░░░░░░░] 66%   ║
║  └─ Verificando Integridad ...... [ ⓘ PENDING ]                         ║
║                                                                          ║
╠══════════════════════════════════════════════════════════════════════════╣
║ [1] Aplicar Cambios  [2] Reparar Rutas  [3] Copia de Seguridad  [4] Salir ║
╚══════════════════════════════════════════════════════════════════════════╝
```

### Example 2 — Minimalist log panel with curved corners (L3, default in template)

```
╭──────────────────────────────────────────────────────────────────────────╮
│ 📋 LOG DE SUBSISTEMAS Y DEPURACIÓN                                       │
├──────────────────────────────────────────────────────────────────────────┤
│  🟢 10:04:12 [INFO] Inicializando codificación UTF-8 en host local...    │
│  🟡 10:04:13 [WARN] Detectada versión antigua del reproductor cliente.   │
│  🔴 10:04:15 [FAIL] Error crítico al enlazar socket del Marketplace.     │
│  ──► Reintentando conexión de respaldo en 5 segundos...                  │
╰──────────────────────────────────────────────────────────────────────────╯
```

### Example 3 — Structured tree menu (L2)

```
┌─[ MÓDULOS DEL REPOSITORIO ]
│
├── 📦 Temas Disponibles
│   ├── ──► Dribbblish (Configurado)
│   ├── ──► Sleek
│   └── ──► Ziro
│
├── 🛠️ Extensiones Activas
│   ├── [✔] Adblock_Native.js
│   └── [✖] Shuffle_Plus.js (Desactivado)
│
└─ Código de Salida del Proceso: 0x000 (Exitoso)
```

---

## Section 10 — How to extend the template

### 10.1 Rebrand the banner

Edit the `$bannerLines` array inside `Write-Banner`
(`Proyectos-PS1-de-Ejemplo/Istar-Pack.ps1` §10). Keep each line the same
width so the layout stays balanced. Build the 6 lines from
`ABECEDARIO_ASCII.txt` (uppercase only — uppercase your title first), render
them with `Write-FadeIn -DelayMs 25`, then keep the status strip
(`progress / debug / runtime / theme`) so the banner stays informative.
⚠️ Banner lines often end in **trailing spaces** that keep the block
rectangular — exclude banner arrays from whitespace-trimming formatters or
the art will rag.

### 10.2 Re-skin the box style

Edit the `$Script:Box` table at the top of section 4 in the template. Swap
the curved-corner glyphs for any of the alternatives in Section 3 of this
document. All rendering functions read from this table, so the change
propagates everywhere automatically.

### 10.3 Re-palette the colors

Edit the `$Script:Palette` table. Every helper reads from this table, so
changing one entry (e.g. `Muted = 'DarkCyan'`) updates the entire UI.

### 10.4 Add a new status helper

Follow the convention: indent 2 spaces, use a 3-char bracket marker, and
read the color from `$Script:Palette`. Example:

```powershell
function Write-Question {
    [CmdletBinding()] param([Parameter(Mandatory)][string]$Text)
    Write-Host ("  [?] $Text") -ForegroundColor $Script:Palette.Warning
}
```

(This exact helper ships in `Mini-Tui-Starter.ps1` — copy it. Use the recipe
for further markers.)

### 10.5 Add a new progress-bar style

Extend the `switch ($Style)` block inside `Write-ProgressBar`. Pick glyphs
from Section 2 of this document, respecting the compatibility level of your
target terminal.

### 10.6 Add a new spinner style

Extend the `switch ($Style)` block inside `New-Spinner`. Use frame arrays
from Section 2.5. Keep frame counts between 4 and 12 for smooth animation
at 80–120 ms per frame.

---

## Section 11 — AI agent quick-start checklist

When an AI agent is asked to build or extend a TUI script in this house style,
it should:

1. **Copy, don't import.** Templates are single-file deliverables. Copy the
   bootstrap (§12) plus only the helpers you need (§13) into the new script.
   Never dot-source a template.
2. **Pick** a compatibility level (default L2) and stay within it — validate
   every glyph against §1 before shipping. Use only shipped
   `Write-ProgressBar` / `New-Spinner` style names (§2.4, §2.5);
   `ValidateSet` rejects invented names.
3. **Compute** padding with the master column-width rule (1 per box char,
   2 per emoji), and store box glyphs as `[char]0x…` codes so the file parses
   even where the editor font lacks them (§12).
4. **Rebrand** via the three tables (`$Script:Palette`, `$Script:Box`,
   `$bannerLines`), not by patching rendering functions (§10.1–10.3).
5. **Persist** user-tunable state via the `Import-Settings` /
   `Export-Settings` JSON pattern (§13), guarded by a `-NoPersist` switch.
6. **Adapt width** with `Update-BoxWidth` (default 62, clamp 50–80) instead of
   hardcoding panel widths.
7. **Protect trailing spaces** in banner art from formatters (§10.1).

---

## Section 12 — House script anatomy + minimal bootstrap (copy & paste)

Section order in `Istar-Pack.ps1` (mirror it; `Spicetify_Manager.ps1` follows
the same skeleton with domain sections swapped in):

| § | Block | Anchor in `Istar-Pack.ps1` (by block/function name) |
|---|-------|-----------------------------------------------------|
| 0 | `#Requires -Version 5.1`, `<# .SYNOPSIS … #>`, `[CmdletBinding()] param()` | File header comment block (`.SYNOPSIS` …), `[CmdletBinding()] param()` |
| 1 | Bootstrap: error prefs, UTF-8 console, version detection | `1. BOOTSTRAP` block, `Initialize-ConsoleSize` function |
| 2–3 | Settings defaults + `Import-Settings` / `Export-Settings` (JSON in `$HOME`) | `2. METADATA & PATHS` block + `3. SETTINGS MANAGEMENT` block (`Import-Settings` / `Export-Settings`) |
| 4 | `$Script:Palette` (colors) + `$Script:Box` (glyphs as `[char]0x…`) | `4. COLOR PALETTE & BOX-DRAWING GLYPHS` block: `$Script:Palette`, `$Script:Box` |
| 5–9 | Status helpers, box renderers, progress, spinner, input readers | `5. UI HELPERS` (`Write-Step` … `Write-Log`), `6. BOX RENDERING` (`Update-BoxWidth`, `Write-Box*`), `7. PROGRESS BAR` (`Write-ProgressBar`), `8. SPINNER` (`New-Spinner` / `Update-Spinner` / `Complete-Spinner`), `9. INPUT HELPERS` (`Read-YesNo`, `Read-AnyKey`, `Test-InteractiveConsole`, `Read-MenuSelection`) |
| 10 | `Write-FadeIn` + `Write-Banner` (`$bannerLines` + status strip) | `10. BANNER` block: `Write-FadeIn`, `Write-Banner` (`$bannerLines` + status strip) |
| 11+ | `Test-*` environment checks, domain logic, `Show-*` menus, `Start-App` entry | `11. ENVIRONMENT CHECKS` block (`Test-*` …), `12. THEME CATALOG` block, domain `Install-*` / `Show-*` functions, `25. ENTRY POINT` block (`Start-App`) |

Minimal bootstrap (works on PS 5.1 and 7+):

```powershell
#Requires -Version 5.1
[CmdletBinding()] param([switch]$NoPersist)
$ErrorActionPreference = 'Stop'
$ProgressPreference    = 'SilentlyContinue'
try {
    $utf8 = New-Object System.Text.UTF8Encoding $false
    [Console]::OutputEncoding = $utf8
    [Console]::InputEncoding  = $utf8
    $OutputEncoding = $utf8
    $null = & chcp.com 65001 2>$null
} catch { Write-Verbose 'Mejor esfuerzo: el host no ofrece esta capacidad.' }
```

Glyph-as-codepoint rule: store box/progress/spinner glyphs as
`[string][char]0x256D`-style codes in `$Script:Box` (not literals), with the
rendered char in a trailing comment. The file then parses even if an editor
saves it without BOM — output is still UTF-8 at runtime via the bootstrap.

---

## Section 13 — Shared helper contract (what to copy)

These helpers exist **identically in both templates** — treat them as the
house contract and copy verbatim:

| Helper | Contract |
|--------|----------|
| `Write-Step/Ok/Warn/Err/Info` | `  > / [+] / [!] / [x] / [i] ` + `$Text`, color from `$Script:Palette` (Muted/Success/Warning/Danger/Info) |
| `Write-Log` | Same shape, `[LOG HH:mm:ss]` prefix, **only when `$Script:Settings.DebugMode`** |
| `Write-BoxTop/Line/Separator/Subtitle/KeyValue/Bottom` | Curved L3 box (default), `Update-BoxWidth` on entry, read `$Script:Box` |
| `Write-Box` | One-shot panel: Top + lines + Bottom |
| `Write-ProgressBar` | §2.4 — 4 shipped styles, clamped 0–100, Accent color |
| `New/Update/Complete-Spinner` | §2.5 — in-place repaint lifecycle |
| `Read-YesNo` / `Read-AnyKey` | `y/yes` match; any-key pause |
| `Test-InteractiveConsole` | Arrow-key UI if interactive, else numbered fallback |
| `Read-MenuSelection` | Dual-mode menu: arrow-key repaint via `SetCursorPosition` when interactive, `[n]` + `Read-Host` + `Write-Warn 'Invalid option.'` otherwise |
| `Import/Export-Settings` | JSON round-trip; skip when `-NoPersist`; create parent dir; `Write-Debug` (never throw) on failure |
| `Update-BoxWidth` | `Min(80, console-4)`, clamp 50–80, fallback 62 |
| `Update-PaletteFromTheme` | Recolor `$Script:Palette` from active theme before banner |
| `Initialize-ConsoleSize` | Floor for buffer/window before first draw |

Single-template extras (copy only if you need that pattern):

| Helper | From | Use |
|--------|------|-----|
| `Write-SuccessBox` | Spicetify | End screen: title + summary + `› `-bulleted next steps (Top/Lines/Separator/Bottom composition) |
| `Show-NumberedMenu` + `Test-MenuHeader` | Spicetify | Simpler static numbered menu (alternative to `Read-MenuSelection`) |
| `Center-Text`, `Set-ConsoleCursorPosition`, `Clear-Console` | Spicetify | Centered titles, cursor math, flicker-free clears |
| `Write-FadeIn` | Istar-Pack | Line-by-line reveal (`-DelayMs`, banner default 25 ms) |

## Section 14 — Theme system (how `Istar-Pack.ps1` recolors itself)

`Istar-Pack.ps1` §12 runs a 3-table theme system. The TUI recolors to match
the selected Oh My Posh theme because `Write-Banner` calls
`Update-PaletteFromTheme` on every draw:

| Table | Shape | Purpose |
|-------|-------|---------|
| `$Script:Themes` (`[ordered]`) | key → display name (6 keys: `GardensDream`, `MidnightCyber`, `SakuraBloom`, `SolarFlare`, `MonoSlate`, `DraculaReborn`) | Catalog; menus iterate `.Keys` so new entries appear automatically |
| `$Script:ThemeDescriptions` | key → one-line vibe | Theme browser subtitles |
| `$Script:ThemeAccents` | key → `@{ Primary; Accent; Banner }` (plain 16-color console names) | TUI recolor source |

Resolution chain in `Get-ThemeAccent`: `-ThemeKey` param →
`$Script:Settings.SelectedTheme` (persisted, default `'GardensDream'`) →
hard fallback `'GardensDream'`. `Update-PaletteFromTheme` then maps
`Banner → $Script:Palette.Logo` and `Primary → $Script:Palette.Accent` —
only two keys change, everything else (box, progress, status) follows.

To add a theme: append one key to all three tables + one `switch` case in
`Get-ThemeJson` (the Oh My Posh v2 JSON). Browser (`Show-ThemeBrowser` /
`Invoke-SelectTheme`), banner and settings need zero changes. Keep accent
values inside the 16 console colors so PS 5.1 conhost renders them.

### 14.1 Istar ecosystem theme (one pick applies everywhere)

Shared file `$HOME/.istar/ecosystem.json`:

```json
{ "SelectedTheme": "GardensDream", "UpdatedBy": "Istar-Pack", "UpdatedAt": "2026-09-18T00:00:00Z" }
```

| Rule | Value |
|------|-------|
| Canonical set | The 6 `Istar-Pack.ps1` keys (`GardensDream`, `MidnightCyber`, `SakuraBloom`, `SolarFlare`, `MonoSlate`, `DraculaReborn`); default `GardensDream` |
| Precedence on start | Ecosystem file (when it holds a known key) wins over the local settings file |
| Publish on change | Every theme pick writes local settings AND the ecosystem file (`UpdatedBy` = tool name) |
| Legacy aliases | `GardenDream`→`GardensDream`, `Dracula`→`DraculaReborn`, `Default`→`GardensDream`, `Nord`/`TokyoNight`/`opencode`→`MidnightCyber`, `light`/`mono`/`MonoSlate`→`MonoSlate` |
| Roles | `Istar-Pack` / `Spicetify_Manager` / `Agent-Tui` read+write; `Mini-Tui-Starter` follows (read-only, no menu) |
| Source snippet | `Proyectos-PS1-de-Ejemplo/Istar-Ecosystem.ps1` — copy the `ECO` block verbatim (single-file pattern, no dot-sourcing) |


---

## Section 15 — Troubleshooting (symptom → cause → fix)

| Symptom | Cause | Fix |
|---------|-------|-----|
| `┌ ─ │` render as `?` / mojibake on PS 5.1 | File saved without BOM; conhost fell back to ANSI | Save UTF-8 with BOM (`.editorconfig` enforces it) or store glyphs as `[char]0x…` codes (§12) |
| Panel columns drift after an emoji | Emoji = 2 columns, box chars = 1 | Subtract 2 per emoji in padding math (§"Master column-width rule"); never use emoji in spinners (§2.5) |
| `ValidateSet` rejects `-Style` | Invented style name | Only shipped names: progress `Blocks/Dots/Arrow/Solid` (§2.4), spinner `Braille/Block/Classic/Geometric` (§2.5) |
| Menu flickers on redraw | `Clear-Host` + full redraw per keypress | Repaint only option rows via `SetCursorPosition` (`Read-MenuSelection`); never clear inside a loop |
| Banner right edge ragged | Formatter trimmed trailing spaces | Exclude banner arrays from whitespace trimming (§10.1) |
| Script hangs on `Read-Host` in CI / agent runs | Waiting on stdin | Pipe the choice (`"3" \| script -NoPersist`); branch on `Test-InteractiveConsole` |
| Colors wrong on PS 5.1 conhost | Hex / 24-bit colors unsupported | Use the 16 console color names; L2+ glyphs additionally need `chcp 65001` (§1) |
| Settings silently reset to defaults | `-NoPersist` passed, `$HOME` read-only, or corrupt JSON | By design `Import-Settings` never throws (defaults win, `Write-Debug` logs); check the switch and the file |
| Bound param ignored at runtime | A `$Script:X = <default>` line in the body clobbers the bound `-X` param (same scope, case-insensitive) | Never re-init a param-backed `$Script:` var; the param default IS the init — resolve into it once (e.g. in `Start-App`) |
| Repaint rows overflow the panel (double borders, ragged right) | Repaint math copied from another geometry: indent/inner mismatch with the skeleton builders (canonical rows are indented `width+2`, starter rows are flat `width`) | Derive repaints from the SAME shape: every row `V + PadRight(inner) + V` with one shared `$inner`; verify by capturing output and asserting a single row width |
| Panel breaks only on short windows / reopen (phantom empties, missing separator) | Newlines between cursor capture and repaint scroll the screen; absolute rows go stale (proven at 20 rows via ConPTY) | Shift `menuTop` back by counted scrolls; capture the footer row AFTER the last newline (hint); repaints must emit no newlines |

## Section 16 — Web-sourced techniques (2026, with adoption verdict)

Sourced 2026-09-17 from MS Learn, `cli/cli`, Charm, `clig.dev`, PatternFly.
Rule: every technique ships **gated or not at all** — PS 5.1 conhost must
never see a raw `ESC`. Gate on `$Host.UI.SupportsVirtualTerminal`
(MS `about_Special_Characters`) and `$env:WT_SESSION` (Windows Terminal).

### 16.1 The capability gate (ADOPTED — starter §1b)

```powershell
function Test-VirtualTerminal {
    [CmdletBinding()] param()
    try { return [bool]$Host.UI.SupportsVirtualTerminal } catch { return $false }
}
```

Check this before **any** `ESC` sequence. Related: honor `$env:NO_COLOR`
(`no-color.org`) — when set, skip decoration and print plain text.

### 16.2 Adopted: cursor hide + taskbar progress (starter §1b)

| Technique | Sequence | Gate | Why |
|-----------|----------|------|-----|
| Hide cursor during progress/spinner, restore in `finally` | `ESC[?25l` / `ESC[?25h` (MS Console VT doc) | `Test-VirtualTerminal` | Kills cursor bounce; `finally` restores even on Ctrl-C paths |
| WT tab-ring + taskbar bar | `ESC]9;4;<state>;<0-100>BEL` aka OSC 9;4 (MS WT tutorial) | `$env:WT_SESSION` | Progress visible when the window is behind others. States: 0 clear, 1 normal, 2 error, 3 indeterminate, 4 warning. **Always clear (state 0) on completion** |

PS 5.1-safe form (no `` `e `` escape, which needs PS 6+):

```powershell
Write-Host -NoNewline ([string][char]27 + "]9;4;1;$pct" + [string][char]7)
```

### 16.3 Recipes (documented, opt-in)

- **Alternate screen** (`ESC[?1049h` … `ESC[?1049l`, `gh` CLI pattern): full-screen
  menus without touching scrollback. Print the final state to stdout after
  `l` (Gemini CLI "preserved history" pattern) or the user loses it.
- **Synchronized output** (`ESC[?2026h` … `ESC[?2026l`, CSI 2026): atomic
  repaints, zero tear. Verify on your WT version before relying on it.
- **Single-line refresh, L1**: `"text`rNew"` (`\`r\`` overwrites the line,
  MS `about_Special_Characters`) — cheapest in-place update, works in
  `cmd.exe`. Our spinners use `SetCursorPosition`; `` `r `` is the fallback.
- **Window title** (`ESC]0;title BEL`): one-liner, handy for long installs.
- **Host progress on PS 7.2+**: `$PSStyle.Progress.View = 'Minimal'`
  (single-line) vs `'Classic'`. Rule of thumb: owned bars (§2.4) for script
  UI, host `Write-Progress` for long PS7 tasks — never both at once.
- **Bubbles catalog ideas** (patterns, not code): `?` help footer in every
  menu, dot-pagination for long lists, elapsed/stopwatch next to progress,
  fuzzy-filter before long option lists.

### 16.4 CLI citizenship (clig.dev / PatternFly / Thoughtworks)

- Exit codes: 0 success, 1 error, 2 misuse (bad flags). Scripts chain on this.
- stdout = data, stderr = human info. Gated ANSI still lands in redirected
  output — keep piped/machine output on a separate clean path.
- Never mandate prompts: every `Read-Host`/`Read-MenuSelection` needs a
  flag/pipe equivalent (`-NoPersist` + piped digits in the starter). If stdin
  isn't interactive, don't hang — require flags.
- Destructive actions: `Read-YesNo` (already §13) + `-Force` to skip it in
  scripts; severe ones (wipe remote/server) should ask for the name, not `y`.
- Ctrl-C: say something immediately, time-box cleanup, restore cursor
  (`finally { Show-Cursor }`).

### 16.5 Rejected (with why)

| Technique | Why not |
|-----------|---------|
| 24-bit truecolor palette (`$PSStyle…RGB()`) | PS 7.2+ and 24-bit terminal only; the 16-name palette rule (§14) stands |
| Hyperlinks OSC 8 | Spotty support; a plain URL is clickable in WT anyway |
| Mouse tracking / bracketed paste | Raw-mode app territory (Bubble Tea, Claude/Gemini CLIs) — not single-file scripts |
| `$PSStyle` backport module (PSGallery) | New external dependency for cosmetic gain; hand-rolled gates (§16.1) cover it |
| ISE support | Dead host; don't test, don't document workarounds |

### 16.6 Sources

- MS Learn: `about_ANSI_Terminals` ($PSStyle, OutputRendering, NO_COLOR),
  `about_Special_Characters` (`` `e ``, `` `r ``, SupportsVirtualTerminal),
  Console VT sequences (`?25l/h`), WT progress-bar-sequences (OSC 9;4)
- `cli/cli#5679` — alt-screen + cursor positioning PS sample on Windows
- `charmbracelet/bubbles` — spinner/progress/table/paginator/help components
- `clig.dev` + PatternFly CLI handbook + Thoughtworks CLI guidelines —
  exit codes, stdout/stderr, confirm/force/dry-run, Ctrl-C
- Google Developers Blog 2025-11 (Gemini CLI render overhaul) — sticky
  headers, anchored prompt, preserved history
- `earendil-works/pi` (tui) — CSI 2026 synchronized output pattern

## Section 17 — Absorbed patterns: opencode + Claude Code (2026-09-17)

Two loved agent TUIs, two stacks (opencode = Go/Bubble Tea; Claude Code =
Node/Ink). What BOTH do is validated — absorb the shape, not the code.

### 17.1 Permission UX (the #1 pattern)

Both prompt with three outcomes, both scope "always" to the session, both
default to least privilege:

| Rule | opencode | Claude Code | House adoption |
|------|----------|-------------|----------------|
| Outcomes | Allow / Allow for session / Deny (keys `a/s/d`, Esc = deny) | 1. Yes / 2. Yes during session / 3. No + redirect (esc) | `Request-Permission` (starter §8b): arrow-navigated `Read-MenuSelection` with the same three outcomes, `Action:` in the footer, Esc = deny |
| Default | "Allow once" focused — defaulting to Always was filed as a dangerous-UX bug (anthropics/claude-code#48550) | Same; persisting needs explicit opt-in (#18699) | Enter = Allow once |
| "Always" scope | Session-only + shows the patterns it will match (smart prefix, e.g. `git checkout *`) | Session-only unless saved to settings.json | `$Script:SessionAllowed` — memory-only, never persisted |
| Tiers | allow / ask / deny per tool + pattern rules (last match wins); `.env` denied by default; `doom_loop` (same call 3x) forces ask | allow / ask / deny; deny > ask > allow; read-only cmds (ls, cat, grep, git status…) never prompt | Read-only `Test-*` never gate; gate only `Invoke-*/Install-*/Write-*`; deny-by-default destructive globs |
| Auto mode | `--auto` approves non-denied (muted indicator) | acceptEdits / bypass via Shift+Tab cycle | `-Silent` precedent (Istar-Pack): explicit flag, never default |

### 17.2 Change visibility

- opencode renders the diff INSIDE the permission prompt (split view above
  120 cols, unified below — width-aware like `Update-BoxWidth`); Claude has a
  `/diff` viewer with word-level highlight plus dimmed rejected diff.
- House: `Write-DiffLine` (starter §8b) — `+` Success, `-` Danger, `@@`
  Info, context Muted. Show the diff BEFORE the destructive apply, inside or
  above the permission box.

### 17.3 Sessions, undo, checkpoints

- opencode: sessions list/switch/timeline/fork/rename/share, `/compact`,
  git-backed `/undo` + `/redo`. Claude: `/rewind` checkpoints (code + convo).
- House mapping: backup-before-apply (`Backup-ExistingProfile`,
  `Backup-SpicetifyBeforeApply`) IS the checkpoint pattern — label it so in
  menus ("Checkpoint created …"). Doctor pattern: `Show-Verification` /
  `Test-*` matrix = `/doctor`.

### 17.4 Status, cost, todos

- Statusline (Claude `statusLine` command; opencode muted auto indicator):
  model/dir/git/tools modules — the house banner strip
  (progress/debug/runtime/theme) is the same idea; keep it to one line.
- `/cost` + `/context` meters → house recipe: after long ops print one
  summary line ("12 files, 34s, 0 errors"), never a dashboard. Adopted in
  the starter demo (`Done: 6 steps, 1.8s, 0 errors.`).
- Todo toggle (Ctrl+T) → house recipe: phased `Write-Step "[2/5] …"` lines;
  a full task list only for 3+ phase installers.

### 17.5 Command discovery

- `/` palette + leader key (ctrl+x) + `?` footer + `@file` fuzzy attach.
- House: numbered menus are already discoverable; add a one-line footer hint
  (`Read-MenuSelection -Footer`) with the 2–3 keys that matter. `@file` is
  free — PS scripts take paths as args.

### 17.6 Not absorbed (out of scope for single-file scripts)

Queued prompts while busy, background-agents view, vim mode, mouse capture,
bracketed paste, shell `!` mode (PS already IS the shell).

### 17.7 Sources

- opencode docs (TUI, permissions, keybinds) +
  `internal/tui/components/dialog/permission.go` (`a/s/d`, Esc = deny) +
  `tui.json` (theme, diff_style, mouse, leader)
- Claude cheatsheet 2026-08 (plan mode, /rewind, /cost, /diff, modes) +
  keybindings + terminal-config docs (diffAdded/Removed tokens, statusline)
  + issues #11380, #18699, #48550 (permission-UX evidence)
- `mritd/claude-statusline` — statusline modules + bar-styles catalog

---

## Section 18 — Agent-TUI demo: Elm-in-PS map (opencode clone)

`Proyectos-PS1-de-Ejemplo/Agent-Tui.ps1` (~860 líneas) reimplements the
opencode surface as composable house primitives. Mapping:

| opencode | Agent-Tui | Notes |
|----------|-----------|-------|
| `appModel` + `Update` + `View` | `Start-App` loop + `Read-ChatLine` (Update) + render-on-change (View) | No virtual-DOM diff: scrolling transcript IS the view (classic-renderer pattern); chrome repaints in place |
| `/` palette | `Invoke-SlashCommand` (help/models/themes/sessions/compact/clear/new/exit) | `/models` + `/themes` reuse `Read-MenuSelection` |
| `@file` fuzzy | `Complete-InputToken` (Tab) + `Resolve-FileContext` (head attach) | Cwd-scoped, top-5 matches shown |
| `!` shell + permission tiers | `Invoke-ShellCommand` gated by `Request-Permission` | Dangerous words in agent turns also gate |
| sessions / undo / compact | JSON sessions + picker + backup-before-apply precedent | Git-backed undo stays out (needs a repo contract) |
| statusline | `Write-StatusBar` (cwd + key hints) printed at banner + after every turn; prompt meta row (`model · n msgs`) always visible | Full pinned bar rejected: conflicts with scrolling transcript |
| prompt box | Accent-bar 2-row box (input + `model · n msgs` meta) + ghost placeholder + hints row, centered column | Verified in ConPTY model |
| overlays | `Show-OverlayMenu`: borderless indented dialog, title + muted `esc`, full-row peach highlight, footer hints | Replaces box pickers everywhere (models/themes/sessions/permission) |
| true palette | `OpencodeHex` (real `#fab283/#5c9cf5/#9d7cd8/#6a6a6a…` from `theme/opencode.go`) via 24-bit `Write-Styled`, 16-name fallback | L1 stays clean; no hard VT dependency |
| themes (`tui.json`) | `$Script:ThemeSets` + live `Set-Theme` + `config.json` | 3 sets; persisted like `SelectedTheme` |
| streaming | `Write-StreamText` word-append (no repaint needed) | Wire a real model by replacing `Get-AgentReply` with `Invoke-RestMethod` (SSE parse) |
| interrupt | Esc checked per word aborts the stream → `▫ model · interrupted` (same status opencode shows) | Full cancel of real HTTP streams stays future work |
| typeahead | Keys typed mid-turn are collected (`Typed`) and prefill the next prompt (queue-lite); Esc discards | Full queued submit stays future work |
| quit key | Ctrl+D quits; Ctrl+C deliberately unbound (arrives as break signal, probed via ConPTY: process lives, key swallowed) | Matches opencode binding `ctrl+d` for exit |
| attention sounds | Rejected | `Write-Ok` summary line instead; sound needs user opt-in per machine |

Deliberate non-goals (§17.6 applies): alternate screen (history loss),
mouse capture, background agents, vim mode. Interactive console required —
refuses with exit 2 when piped (like any real agent TUI).

### 18.1 Gap clon-vs-real (honesto, 2026-09-17)

| Dimensión | opencode real | Este clon | Brecha |
|-----------|---------------|-----------|--------|
| Render | Fullscreen takeover, repaint diferencial por regiones, cero scroll en sesión | Scrolling main buffer + clears por pantalla; repintados puntuales (menú, barra, spinner) | Estructural: sin screen-buffer model no hay fullscreen real |
| Input | Raw keyboard (modifiers, focus, bracketed paste, mouse) + leader keys | `ReadKey` básico (flechas, Tab, Esc, Ctrl+D); sin modificadores complejos, mouse ni paste detection | Media: parse VT manual posible pero costoso |
| Layout | lipgloss flexbox + adaptive light/dark + reflow + ancho CJK/emoji correcto | Matemática manual de strings; terminal parte líneas largas y rompe columnas emoji | Grande en texto largo/CJK |
| Async | Cmds concurrentes: stream + spinner + background a la vez; Esc cancela el stream real | Single-thread secuencial; Esc aborta el stream simulado; sin background | Parcial: abort implementado; background fuera de alcance |
| Texto | glamour markdown + syntax highlight + links clicables | Texto plano | Contenido: sin render markdown |
| Backend | Server + SQLite sesiones, LSP, MCP, agentes, permisos por herramienta, git undo/redo | JSON files, permisos demo, sin LSP/MCP/undo real | Alcance: otro proyecto |
| Visión | Imágenes inline (kitty/sixel) para modelos multimodales | Imposible en PS puro | No |
| Sonido/notif | Attention sounds + notificaciones desktop OSC | No implementado | Fácil, no pedido |

---

## Section 19 — Fullscreen engine (Agent-Tui v2)

Agent-Tui migrated from scrolling transcript to a real fullscreen model:
alt-screen takeover, frame = H rows repainted only where changed, transcript
viewport (auto-follow tail), prompt box (3 rows) + statusbar pinned.

| Piece | How | Rule |
|-------|-----|------|
| Screen model | `$Script:Scr` (W/H/Prev/Alt) + `Sync-ScreenSize` per tick; resize forces full repaint | Never cache W/H across ticks |
| Frame | `Get-FrameRows` (viewport + dropdown + prompt + status) → `Fit-Row` pads every row to exactly W by visible width | Every row exactly W; ANSI stripped for math only |
| Diff | Per-row string compare vs `Prev`; modals set `Prev=@()` on return | Only the frame painter writes; dialogs invalidate |
| Alt-screen | `?1049h` enter / `?1049l` exit + transcript reprint to scrollback (preserved-history pattern) | Crash trap exits alt-screen first or the terminal stays blank |
| Tick loop | 50ms: poll key → update input/work → render if dirty | Idle loop emits zero bytes (waits stay deterministic) |
| Streaming | 3 words/tick appended to a transcript slice (`LineStart`); Esc aborts | Repaints duplicate raw bytes: test with unique markers (`· #N`), never counts on repainted text |
| Typeahead | Console buffer + `$Script:KeyQueue` (stream can't push back); Esc discards | Prefill next prompt; submission stays manual |
| Turn IDs | `#$TurnCount` in agent meta | The only reliable turn-completion signal for tests |
| Batched render | One `Write-Host` per frame (inline CUP jumps), not one per row | ~80 host calls → 1; the main ConPTY lag source |
| Cursor discipline | Hidden during work slices, restored after; parked at input per frame | No cursor bounce on progress |
| Debug log | `AGENT_TUI_DEBUG=1` traces think/stream/finish transitions to temp log | For user-side freeze reports |
| Word wrap | `Wrap-Text` (plain) + style per line; hard-splits pathological tokens | No row may exceed W or the grid breaks |
| Overlays | Unchanged absolute-row code inside alt-screen (no scroll ever) | Still invalidates the diff on return (defensive) |
| Non-VT | Refuses with exit 2 (like piped) | Fullscreen is a VT-only mode; Mini-Starter keeps L1-L3 |

---

_End of encyclopedia. v4.7 — §18 (Agent-TUI Elm map). v4.5 — §17 (opencode +
Claude Code patterns). v4.4 — §16 (web techniques). v4.3 — §14 (themes) +
§15 (troubleshooting)._
