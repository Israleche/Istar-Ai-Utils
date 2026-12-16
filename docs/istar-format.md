# IstarFormat en Istar-Ai-Utils

`IstarFormat/` es la copia canónica dentro del hub (201 archivos trackeados; las 20 skills congeladas están archivadas en `Archive/IstarFormat-Skills-frozen-2026/`). El 2026-11-30 se consolidaron las dos copias que convivían: el snapshot vendored del 20 de noviembre y el árbol de trabajo `Istar-Format/` (25–29 de noviembre, con `.git` propio y sin remoto). El historial de este último se importó con `git subtree` bajo el prefijo `IstarFormat/` y el repo anidado ya no existe. Del snapshot se conservó `Frontend/` (IstarClaw) y se descartaron sus 14 archivos obsoletos de tests/fixtures de `ui-ux-pro-max`, que la rama nueva eliminó.

## Qué contiene

| Área | Archivos de entrada | Uso |
|---|---|---|
| Contrato | `AGENTS.md`, `Code Format Standards.md` | Prioridad: ejemplos del repo > contrato > convenciones > best practices |
| PowerShell | `Proyectos-PS1-de-Ejemplo/Mini-Tui-Starter.ps1`, `Istar-Pack.ps1`, `Agent-Tui.ps1` | Base para scripts nuevos, menús y TUI fullscreen |
| Tema | `Proyectos-PS1-de-Ejemplo/Istar-Ecosystem.ps1` | Bloque ECO, copiado literalmente; nunca dot-source |
| TUI | `ENCYCLOPEDIA_TUI.md` §12–§19 | Helpers, glyphs L1–L4, geometría de menús y bugs ConPTY |
| Banners | `ABECEDARIO_ASCII.txt` | Glifos del banner horizontal de 6 líneas |
| Web | `ENCYCLOPEDIA_WEB.md`, `Stack-Web.md`, `DESIGN_STACKS.md` | Decisiones y recetas web |
| Recursos web | `Web/README.md`, `Web/LOCAL-RESOURCES.md`, `Web/MCP-TOOLS.md` | Referencias locales, procedencia y flujo MCP/navegador |
| Ejemplos web | `Proyectos-Web-de-Ejemplo/` | HTML estático y snapshots con licencia de Vite, Astro y blog-agent |
| Frontend | `Frontend/README.md`, `Frontend/docs/WEB-DESIGN-SYSTEM.md` | Tokens IstarCloud vigentes en `Frontend/web/shared/tokens.css` (contrato: `DESIGN.md`); documento v2.1 lavanda histórico/superseded |
| Verificación | `Test-RepoDocs.ps1` | ≈490 comprobaciones en checkout limpio (varía con ficheros locales ignorados barridos por §10: `.opencode/`, `.astro/`, `.vscode/`), de docs, BOM, parseo PS1, anclas, skills y enlaces |

## Contrato que hereda el suite

- `.ps1`: `#Requires -Version 5.1`, comentarios `.SYNOPSIS/.DESCRIPTION/.NOTES/.EXAMPLE`, `[CmdletBinding()]`, `$ErrorActionPreference = 'Stop'`, UTF-8 con BOM, `try/catch` explícito y funciones `Verb-Noun`.
- Helpers §12–§13 se copian verbatim; `Write-BoxLine` usa `[string]$Text = ''`, no `Mandatory`.
- Menú: dibujar bordes una vez, repintar solo dos filas, compensar scroll, separar geometría Mini/canónica, pintar siempre el footer; `Esc` sale.
- Banner: una sola fila de 6 líneas, un color, ≤66 columnas, glifos del abecedario.
- Verificación: `Parser::ParseFile` sin errores y un solo BOM; cambios visuales requieren captura del usuario.

## Frontend (desde IstarClaw)

`Frontend/` contiene el formato de diseño web de IstarCloud, vendored desde
`S:\Proyectos\IstarClaw`:

- `IstarFormat/Frontend/docs/WEB-DESIGN-SYSTEM.md` v2.1 (paleta lavanda) —
  HISTÓRICO/superseded: registro histórico; no copiar su acento lavanda. La
  paleta vigente es la verde ejecutable en
  `IstarFormat/Frontend/web/shared/tokens.css` (acentos `#bdcea4` oscuro,
  `#486443` claro), con su contrato en `IstarFormat/DESIGN.md`.
- `docs/UI_UX_ARCHITECTURE.md` y `docs/UI_ROUTES.md` — estructura de producto:
  un ítem de nav = un concepto de usuario, sin vistas falsas.
- `docs/anti-vibecode-design.md`, `docs/kokonutui.md` y
  `docs/gui-agents-2026.md` — reglas anti-convergencia y referencias de
  componentes/herramientas.
- `web/shared/tokens.css` + `theme.js`, copias generadas en `portal/`, `src/web/`
  y `player/`, y `scripts/sync-web-assets.mjs --check`.

IstarClaw sigue siendo el producto donde se aplica; esta copia es la referencia
para frontends nuevos.

## Integración

- `Skills/istar-code-format/SKILL.md` resuelve esta copia (`../../IstarFormat/`); el repo externo ya no existe.
- `IstarKit/MANIFEST.json` registra `format.path`, `format.verification` y `format.skill`; el test de contrato comprueba que los archivos existen.
- `IstarKit/test/manifest.test.js` valida la incorporación; el adapter OpenCode no incluye IstarFormat en el fragmento generado: su registro vive en `MANIFEST` (`format.*`) y en los `AGENTS.md`.

Verificación realizada: corrida local 2026-12-15 en esta máquina: `powershell -File IstarFormat/Test-RepoDocs.ps1` → 495 pass / 0 fail (incluidos 5 ficheros locales no trackeados barridos por §10), `exit=0`; `node Frontend/scripts/sync-web-assets.mjs --check` → "Shared web assets are synchronized."; los contract checks de IstarKit pasan.
