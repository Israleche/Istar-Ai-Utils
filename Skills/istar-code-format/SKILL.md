---
name: istar-code-format
description: Use IstarFormat as the source for Istar code format, PowerShell TUIs, ASCII banners, and Istar web/design work. Use when asked for IstarFormat, Istar format, el formato, Istar-Pack, or Istar's working conventions; consult the relevant project examples before writing code.
---

# IstarFormat

`IstarFormat/` is the source of truth for Istar's format and working
references. Do not substitute a summary, historical copy, or invented rules
for its current documentation.
Disambiguation: for the full-framework router (web, design, tokens, agents, checker) use `/istarformat` (`Skills/istarformat/SKILL.md`); this skill covers code format and TUI only.

## Locate and read

1. Resolve the `IstarFormat/` root in this order and use the first candidate
   that exists (`Test-Path -LiteralPath <candidate>` returns `$true`):
   - If the `ISTAR_FORMAT_DIR` environment variable is set
     (`$env:ISTAR_FORMAT_DIR`), use it as the `IstarFormat/` root. Set it
     when the hub is installed outside the usual layout or has been moved,
     e.g. to the `IstarFormat/` directory of your local Istar AI Utils copy
     (`$env:ISTAR_FORMAT_DIR = "<path to IstarFormat>"` in PowerShell).
   - Otherwise resolve `../../IstarFormat/` relative to this skill's directory
     (the hub copy).
   - Last resort, only when neither candidate above exists — e.g. this skill
     is installed in the operator's global skill space, outside the hub —
     use this machine's absolute hub path
     `S:\Proyectos\Istar AI Utils\IstarFormat` (POSIX equivalent:
     `/s/Proyectos/Istar AI Utils/IstarFormat`).
   Runnable form (`$skillDir` = the directory containing this `SKILL.md` as
   loaded):

   ```powershell
   $candidates = @(
       $env:ISTAR_FORMAT_DIR
       (Join-Path $skillDir '..\..\IstarFormat')
       'S:\Proyectos\Istar AI Utils\IstarFormat'
   )
   $root = $candidates |
       Where-Object { $_ -and (Test-Path -LiteralPath $_) } |
       Select-Object -First 1
   ```

   Confirm that `AGENTS.md` and `Code Format Standards.md` exist under
   `$root` before using it (`Test-Path -LiteralPath (Join-Path $root 'AGENTS.md')`
   and the same for `Code Format Standards.md`). If no candidate exists, say
   so explicitly and use only verified project-local conventions; never
   invent a path.
2. Read `AGENTS.md` in that directory first. Before writing code, also read
   `Code Format Standards.md`; follow its task routing and load only the
   relevant sections and examples.
3. Consult the target project's instructions and examples as well. Explicit
   user instructions and higher-priority constraints take precedence; do not
   silently replace an explicit request for IstarFormat with portable mode.
4. Apply the applicable source guidance and verify the result using the
   relevant checks in `AGENTS.md` and the target project.

## Task entry points

Paths below are relative to the resolved `IstarFormat/` root:

| Task | Start with |
|---|---|
| New PowerShell script | `Proyectos-PS1-de-Ejemplo/Mini-Tui-Starter.ps1` and `Code Format Standards.md`; follow `AGENTS.md` for further examples |
| TUI, panel or progress | Relevant sections of `ENCYCLOPEDIA_TUI.md` |
| ASCII banner | `ABECEDARIO_ASCII.txt` |
| Design or UI | `Web/README.md`, `Proyectos-Web-de-Ejemplo/Istar-Design-Lab/README.md`, `DESIGN_STACKS.md`, and `Skills/README.md` |
| Web application, site or API | `Web/README.md`, target product's current design system, relevant lab examples, and `ENCYCLOPEDIA_WEB.md`; use `Frontend/docs/WEB-DESIGN-SYSTEM.md` as the vendored Cloud-specific reference |
| Format question | Quality Checklist in `Code Format Standards.md` |
| Interactive TUI testing | `Skills/tui-testing/SKILL.md` |

For project-neutral format matching when IstarFormat is not requested, see
`references/portable/SKILL.md`. The older `references/house/SKILL.md` is a
historical snapshot, not the authoritative source.

## Istar web identity

Treat the Design Lab as a provisional, runnable identity exploration, not as
production UI or a mandate to copy one layout. Start with a shared identity and
adapt hierarchy, density, accent, and motion to the product and audience. Use
neutral matte graphite or optional OLED black as a dark starting point, with
green as an adaptable accent; preserve contrast and the product's needs. Use
purposeful motion, SVG icons, generated visuals, and selective glass; preserve
legibility, keyboard access, reduced motion and transparency, and usable fallback
states. Review real interactions and responsive views against the user's brief;
record the evidence and distinguish observed reference behavior from guesses.
Use the Design Lab README's source map to locate runnable patterns and their
integration boundaries before adapting them to a target project.
The Cloud reference and the lab have separate token sources and scopes: consult
`Web/README.md` before applying or changing either one.
