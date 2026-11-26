---
title: Proyectos-PS1-de-Ejemplo — Índice
description: Ejemplos reales de TUI PowerShell. Istar-Pack.ps1 es el template primario vigente.
---

# Proyectos-PS1-de-Ejemplo — Índice

> Ejemplos reales de TUI PowerShell con formato house Istar. **Empieza aquí:
> `Mini-Tui-Starter.ps1`. Referencia completa: `Istar-Pack.ps1`.**
> Contrato copiable (bootstrap, helpers, anchos, settings): `../ENCYCLOPEDIA_TUI.md` §12–§15.

| Archivo | Líneas | Qué es | Úsalo como… |
|---------|--------|--------|-------------|
| `Istar-Ecosystem.ps1` | ~150 | Contrato de tema compartido (`$HOME/.istar/ecosystem.json`, set canónico de 6 + aliases + helpers `Get/Set-IstarEcosystemTheme`) | **Copia el bloque `ECO` verbatim** a tu script (single-file, sin dot-source). Detalle en `../ENCYCLOPEDIA_TUI.md` §14.1 |
| `Mini-Tui-Starter.ps1` | ~780 | Esqueleto (UTF-8 con BOM): bootstrap + crash trap, VT gateado (§1b), `-Level`, paleta/box, status + `Write-Question`, menú dual-mode (§8), permiso triple + diff (§8b), spinner + progreso live + summary, banner art con FadeIn, settings; redraw en limpio interactivo, pipeado intacto. **Sigue el tema del ecosistema** (solo lectura) | **Punto de partida para scripts nuevos** (cópialo y construye encima) |
| `Agent-Tui.ps1` | ~1300 | Clon demo estilo opencode con motor fullscreen real: alt-screen + diff por fila, loop por ticks, typeahead, turnos `#N`, word-wrap, overlays, sesiones, temas, streaming | **Ver §18-§19** de la enciclopedia |
| `Istar-Pack.ps1` | ~2.200 | Setup de terminal one-shot con multi-tema (6 temas Oh My Posh, autodetección PS 5.1/7+). **Publica cada pick al ecosistema** | Referencia completa (menú dual-mode, spinners, temas) |
| `Spicetify_Manager.ps1` | ~2.650 | Manager de Spicetify/Spotify con catálogo online, marketplace y self-update. **Set TUI = canónico de 6 + aliases legacy** | Patrones adicionales (comparar contra Istar-Pack ante dudas) |

## Tema del ecosistema (un pick aplica en todos)

El tema activo vive en `$HOME/.istar/ecosystem.json` (`SelectedTheme` canónico
de 6 + `UpdatedBy` + `UpdatedAt`). Precedencia al arrancar: ecosistema (si trae
clave conocida) gana sobre el settings local. Cada cambio de tema escribe ambos
archivos. Nombres viejos siguen funcionando vía aliases
(`GardenDream`→`GardensDream`, `Dracula`→`DraculaReborn`, `Default`→`GardensDream`,
`Nord`/`TokyoNight`/`opencode`→`MidnightCyber`, `light`/`mono`→`MonoSlate`).
Roles: `Istar-Pack`, `Spicetify_Manager` y `Agent-Tui` leen+escriben;
`Mini-Tui-Starter` solo sigue. Contrato y snippet: `Istar-Ecosystem.ps1` +
`../ENCYCLOPEDIA_TUI.md` §14.1.

## Helpers compartidos (contrato house — copiar verbatim)

Idénticos en ambos archivos. Detalle y firmas en `../ENCYCLOPEDIA_TUI.md` §13.

`Write-Step/Ok/Warn/Err/Info/Log` · `Write-BoxTop/Line/Separator/Subtitle/KeyValue/Bottom` ·
`Write-Box` · `Write-ProgressBar` (`Blocks/Dots/Arrow/Solid`) ·
`New/Update/Complete-Spinner` (`Braille/Block/Classic/Geometric`) ·
`Read-YesNo` · `Read-AnyKey` · `Test-InteractiveConsole` · `Read-MenuSelection` ·
`Import/Export-Settings` · `Update-BoxWidth` · `Update-PaletteFromTheme` · `Initialize-ConsoleSize`

Extras por archivo: `Write-SuccessBox`, `Show-NumberedMenu`, `Center-Text` (Spicetify) ·
`Write-FadeIn` (Istar-Pack).

## Cómo empezar un script nuevo

Atajo: copia `Mini-Tui-Starter.ps1` tal cual y construye encima (ya trae
bootstrap, helpers y menú). Para patrones avanzados (menú dual-mode,
spinners, temas), porta desde `Istar-Pack.ps1`:

```
1. Copia la cabeza (primeras ~60 líneas): #Requires, <# .SYNOPSIS/.DESCRIPTION/.EXAMPLE #>, [CmdletBinding()] + param()
2. Copia §1 BOOTSTRAP: $ErrorActionPreference='Stop', UTF-8 console + chcp 65001 en try/catch (snippet en ../ENCYCLOPEDIA_TUI.md §12)
3. Copia §4 TABLES: $Script:Palette + $Script:Box (glyphs como [char]0x…, ver §12)
4. Copia de §5–§9 solo los helpers de la tabla de arriba que necesites
5. Replica el estilo de funciones Show-* + Start-App como entry point
6. Guarda tu .ps1 en UTF-8 con BOM (ver ../AGENTS.md §3 y ../.editorconfig)
```

Histórico: el template anterior está extraviado desde la limpieza
v2.0.0 (ver `../../Code Format Standards.md`). Hasta su restauración,
`Istar-Pack.ps1` es la referencia primaria.
