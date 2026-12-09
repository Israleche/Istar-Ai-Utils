---
title: Istar Format — CHANGELOG
description: Repo change history. Read to see what changed between versions.
---

# CHANGELOG — Istar Format

> Format: `<version> — date — changes`. The CHANGELOG tracks the repo release
> series (v4.x); each document carries its own `version:` frontmatter.
> Verified by `Test-RepoDocs.ps1`.

## Sin publicar — Investigación visual y referencia de componente

| Alta | Qué |
|------|-----|
| Investigación web | Índices de cuatro estudios visuales, de componentes y galerías con fuentes, límites de observación y condiciones de licencia y reutilización |
| Animated Number | Índice del componente aislado de Motion Primitives, MIT y commit fijado; no es ejecutable ni se ha probado, y requiere dependencias y helper externos |

## v4.14.0 — 2026-11-26 — Cobertura de stacks y tecnología web

| Alta | Qué |
|------|-----|
| `ENCYCLOPEDIA_WEB.md` v2.2 | Selector de rendering (static/SSR/SPA/hybrid/PWA), frameworks frontend y backend alternativos, toolchain/lockfiles, APIs, persistencia, CMS/search, SEO/i18n, seguridad, pruebas por capas, CI/CD y observabilidad |
| Despliegue | Selector por workload y runtime; CI/release/rollback y operaciones; secretos generalizados; el túnel queda como patrón privado específico |
| Docker | Receta Python corregida y endurecida con `WORKDIR`, instrucciones separadas, `pip --no-cache-dir` y usuario sin privilegios |
| `Stack-Web.md` v2.1 | Matriz breve de arquitectura, runtime, API, datos y tests; receta Docker corregida |
| Referencias | Sustituidas comparaciones volátiles de versiones/descargas por documentación oficial actual de frameworks, contratos, pruebas, seguridad y runtime |
| Índices | Se sincronizan `AGENTS.md`, `README.md`, `llms.txt` y `Web/LOCAL-RESOURCES.md`; se corrige el conteo de secciones web |

## v4.13.0 — 2026-11-25 — Biblioteca local web/UI y ejemplos curados

| Alta | Qué |
|------|-----|
| `Web/` | Hub de recursos web, inventario local con provenance y límites de copia, más guía de herramientas MCP/browser del host |
| `Skills/` | 12 snapshots web locales: diseño de interacción, vocabulario de animación, GSAP/Lenis/Motion/Anime.js/Rive/Spline, fuentes de componentes y rendimiento React. Total: 20 |
| `Proyectos-Web-de-Ejemplo/` | Dos ejemplos ejecutables sin dependencias ni backend: showcase de tokens IstarCloud y starter HTML de presentaciones con navegación por teclado |
| Tokens IstarCloud | Copia local de `web/shared/tokens.css` desde IstarClaw; no incluye portal, endpoints ni configuración de producción. El inventario señala la divergencia con el documento de diseño 2026-10-21 |
| Stack IstarClaw | `Stack-IstarClaw.md` reescrito contra AGENTS/manifests locales; la enciclopedia de agosto queda marcada como histórica. No copiar comandos de VPS |
| Documentación | `ENCYCLOPEDIA_WEB.md` §17; `Web/README.md`, `LOCAL-RESOURCES.md`, `MCP-TOOLS.md`; índices README/AGENTS/llms/skills sincronizados |
| `Test-RepoDocs.ps1` | Requiere nuevos índices/ejemplos, comprueba 20 frontmatters de skills y ausencia de BOM también en HTML/CSS/JS |
| Límites de curación | Proyectos externos, históricos o con contenido operativo/datos no se copiaron en bloque; se documentaron con provenance y límites |

## v4.12.0 — 2026-11-25 — Suites de test reparadas + self-check sin puntos ciegos

| Alta | Qué |
|------|-----|
| `Skills/tui-testing/tests/*.py` (5) | Rutas al directorio de ejemplos corregidas al nombre canónico con guiones. Los 14 tests fallaban en bloque desde el renombrado de la carpeta |
| `Skills/ui-ux-pro-max/scripts/tests/` | Eliminados `test_catalog_refresh.py`, `test_relevance_evaluator.py` y `fixtures/`: probaban tres scripts que el repo no distribuye y rompían la colección entera |
| `test_validate_tokens.py` | `subprocess.run` con `encoding="utf-8"` + `errors="replace"`: en Windows cp1252 la salida UTF-8 del validador reventaba el hilo lector y dejaba `stdout` en `None` |
| `validate_data.py` | Digest de los 4 snapshots de catálogo calculado sobre contenido con CRLF→LF normalizado: el checkout aplica `eol=CRLF` y los hashes grabados eran de LF, así que el contrato fallaba en cualquier clon |
| `Test-RepoDocs.ps1` | `$legacyPatterns` suma la ruta legacy con espacios; `.kilorules` entra a `$strict`; nuevas secciones 9 (rutas legacy en `.py`/`.ps1`/`.cjs`/`.js`) y 10 (sin BOM en `.md`/`.txt`/`.csv`/`.json`) |
| `.kilorules` | Dos rutas legacy corregidas a `Proyectos-PS1-de-Ejemplo/` |
| Encoding | BOM retirado de `CHANGELOG.md`, `Code Format Standards.md`, `ENCYCLOPEDIA_STACK.md`, `ENCYCLOPEDIA_TUI.md`, `llms.txt`, `Proyectos-PS1-de-Ejemplo/README.md` (regla §3: solo `.ps1` lleva BOM) |
| Versiones | `README.md` 4.0.0 → 4.12.0; `ENCYCLOPEDIA_TUI.md` frontmatter 4.7 y cabecera 4.1 → 4.12.0; nota de versionado del CHANGELOG alineada |
| `AGENTS.md` | Mapa: TUI §18–§19 y tamaño real, WEB y CHANGELOG con tamaños reales; §5 documenta también la variante legacy con espacios |
| Repo | `.gitignore` suma `.omo/` y `desktop.ini`; `git init` + primer commit (el árbol no estaba versionado); worktree normalizado a CRLF según `.editorconfig`/`.gitattributes` |

## v4.11.0 — 2026-10-05 — Web encyclopedia (English, UX-first, best-practice verified)

| Addition | What |
|------|-----|
| `ENCYCLOPEDIA_WEB.md` (new, v2.0) | 16-section web encyclopedia in English: decision trees (content→Astro, app→Next, AI API→FastAPI, CRUD→Django, p99→Go, TS→NestJS), UX foundations (Nielsen SaaS, 4 states, IA, copy), visual craft (hierarchy, type, OKLCH, responsive, dark mode), tokens + Tailwind v4 CSS-first + shadcn, Astro 7 vs Next 16, motion (1 engine + Lenis), forms, WCAG 2.2 AA, Core Web Vitals budgets, backend/data/auth/deploy recipes, 5-pass UX audit, 15 anti-patterns, 19 verified 2026 sources |
| `Stack-Web.md` (new, v2.0) | 30-second English quick reference: decision table + copy/paste frontend/backend/data/auth/deploy + UX non-negotiables |
| `DESIGN_STACKS.md` v2.0 | Rewritten in English; adds §4 web decisions (which doc to read per need) + §5 agent flow with web step |
| `AGENTS.md` / `README.md` / `Skills/README.md` | Converted to English; new routing row (web builds → `ENCYCLOPEDIA_WEB.md` § + `Stack-Web.md`); README gains 1-line web summary |
| `llms.txt` | New entries for both web docs; skills count fixed (7 → 8) |
| `Test-RepoDocs.ps1` | New required/frontmatter/strict entries + `web: sections contiguous` check (≥14 sections) |

## v4.10.1 — 2026-10-02 — Self-check ejecutable + links y conteos PS1

| Alta | Qué |
|------|-----|
| Fix crítico `Test-RepoDocs.ps1` | Doble BOM (`EF BB BF EF BB BF`) → un solo BOM: el `U+FEFF` fantasma sacaba a `param()` de primera posición y el self-check ni ejecutaba. Ahora `55/55 PASS, exit 0` |
| `Test-RepoDocs.ps1` cobertura | `Istar-Ecosystem.ps1` entra a la lista `required` (faltaba desde v4.10.0); comentario `# --- 6.` duplicado → `7` |
| Links rotos | `llms.txt` apuntaba a `Proyectos%20PS1%20de%20Ejemplo/` (espacios) → `Proyectos-PS1-de-Ejemplo/`; `Proyectos-PS1-de-Ejemplo/README.md` usaba `../../` (escapa del repo) → `../` |
| Conteos 7 vs 8 skills | `AGENTS.md`, `README.md`, `DESIGN_STACKS.md` decían 7; la octava (`tui-testing`) ya existía. Tablas y descripciones sincronizadas a 8 |
| `.editorconfig` | Excepción `trim_trailing_whitespace = false` para `ABECEDARIO_ASCII.txt` (los trailing spaces son estructurales del banner) |
| `AGENTS.md` §5 | Ruta legacy corregida (`Proyectos de Ejemplo/` → `Proyectos-PS1-de-Ejemplo/`); mapa actualiza líneas reales y suma `Istar-Ecosystem.ps1` |

## v4.10.0 — 2026-09-18 — Tema del ecosistema Istar (un pick aplica en todos)

| Alta | Qué |
|------|-----|
| `Istar-Ecosystem.ps1` (nuevo) | Contrato compartido: `$HOME/.istar/ecosystem.json` (`SelectedTheme` + `UpdatedBy` + `UpdatedAt`), set canónico de 6 (los de `Istar-Pack`), aliases legacy, helpers `Get/Set-IstarEcosystemTheme` para copiar verbatim |
| 4 scripts sincronizados | `Istar-Pack` y `Spicetify_Manager` y `Agent-Tui` leen+publican; `Mini-Tui-Starter` sigue (solo lectura). Precedencia: ecosistema gana al arrancar; cada pick escribe local + ecosistema |
| `Spicetify_Manager` set canónico | Tabla TUI migrada a los 6 canónicos (`Theme` default `'GardensDream'`); nombres viejos (`Default`, `GardenDream`, `Dracula`, `Nord`, `TokyoNight`) resuelven vía alias |
| `Agent-Tui` +6 sets | `ThemeSets` suma los 6 canónicos (los 3 previos quedan como legacy y publican su equivalente); `/themes` y `config.json` fluyen al ecosistema |
| `ENCYCLOPEDIA_TUI.md` §14.1 | Reglas del ecosistema (archivo, precedencia, publish, aliases, roles, snippet fuente) |
| Repos originales | Portar a `<projects dir>/Istar-PowerShell-Pack/Istar-Pack.ps1` (gh `Israleche/powershell-istar-pack`) y `<projects dir>/Istar-SpicetifyManager/Spicetify_Manager.ps1` (gh `Israleche/SpicetifyManager`): mismo bloque `ECO` + hooks de `Import/Export-Settings` de este cambio |

## v4.9.0 — 2026-09-17 — Motor fullscreen (alt-screen + diff)

| Alta | Qué |
|------|-----|
| Agent-Tui fullscreen | Screen-buffer + repaint diferencial por fila, alt-screen con historial preservado al salir, viewport con auto-follow, prompt box + statusbar pineados, loop por ticks (50ms, silencioso en idle), typeahead por cola, turnos `#N`, word-wrap, overlays intactos |
| Reglas duras | Nada escribe fuera del painter salvo modales (invalidan diff) y OSC; repaints duplican raw (tests por unicidad, nunca conteos); crash trap sale de alt-screen primero |
| `Agent-Tui` animación lista | `$Script:SpinnerSets` (7 sets curados: dots-10 oficial @80ms, line, arc, circle, pulse, bounce, box + L1→line); aire entre turnos y sobre el prompt; logo `d`/`p` redibujados y verificados por visión |
| Render por lotes + debug | Frame en 1 Write-Host (CUP inline) en vez de ~80; cursor oculto en trabajo; `AGENT_TUI_DEBUG=1` traza transiciones |
| `ENCYCLOPEDIA_TUI.md` §2.6 | Chart de animaciones listas (frames + intervalo + fuente + licencia) con reglas (tick↔intervalo, L1 ASCII, A vs W/F) |

## v4.8.1 — 2026-09-17 — Caza de bugs ConPTY + interrupción real

| Torture E2E (12 caminos) | `test_agent_edge.py`: edición mid-line, historial vacío, enters vacíos, slash inválido, pickers cancelados, deny por dígito/Esc, `!` vacío, línea 150 chars, `@` sin match, Ctrl+D |
| Abort con Esc | `Write-StreamText` revisa teclas por palabra: Esc aborta el stream y deja `▫ model · interrupted` (como el `interrupted` de tus capturas) |
| Typeahead queue-lite | El stream capturaba las teclas del usuario y las perdía → ahora se colectan (`Typed`) y prellenan el siguiente prompt; el flush del loop las conserva |
| Ctrl+C → Ctrl+D | Ctrl+C llega como señal de break, no como tecla estable (sonda ConPTY: proceso vivo, tecla tragada) → quit determinista en Ctrl+D, documentado en código |
| Driver | Re-feed char-by-char ante secuencias partidas (un chunk malo desincronizaba toda la pantalla pyte); `wait_for_count` solo para strings de un solo Write-Host |
| Fix `Remove-Ansi` silencioso | `-replace` con concatenación inline + reemplazo vacío devolvía el input intacto (sin error): medición fallida → padding corto → colas viejas en filas cortas. Migrado a `[regex]::Replace` + test headless `test_render_units.py` que lo clava |

## v4.8.0 — 2026-09-17 — Agent-Tui demo (clon opencode)

| Alta | Qué |
|------|-----|

| `Proyectos-PS1-de-Ejemplo/Agent-Tui.ps1` (nuevo, ~1000 líneas) | Loop Elm (Model+Update+View), readline con historial/flechas/Tab, slash palette (9 cmds), `@file` fuzzy + contexto, `!shell` con permiso, sesiones JSON + picker, 3 temas vivos, streaming simulado, look opencode (overlay borderless, accent bar, logo pixel, tips, statusbar, paleta hex real); interactivo-only (exit 2 pipeado) |
| `ENCYCLOPEDIA_TUI.md` §18 | Mapa Elm-in-PS + no-objetivos deliberados |
| `Skills/tui-testing/tests/test_agent_tui.py` | 4 E2E ConPTY (turno+historial, permiso !cmd, @file, persistencia). Lección: pywinpty `env` exige string `k=v\0`; `verify` con `\0` final |
| `Agent-Tui` look opencode | Overlay borderless (`Show-OverlayMenu`, highlight durazno full-row, `esc`), prompt box con barra de acento + placeholder fantasma + meta, transcript con `│` + `▫`, logo pixel, tips, statusbar, paleta hex real vía `Write-Styled` (fallback 16 colores) |

## v4.7.0 — 2026-09-17 — Agentes manejando TUIs (skill tui-testing)

| Alta | Qué |
|------|-----|

| `Skills/tui-testing/` (nueva) | `tui_driver.py` (ConPTY+pyte: spawn/wait_for/send/snapshot) + `tests/test_mini_starter.py`: menú de flechas E2E en verde (7s). Lección: ConPTY entrega en ráfagas → drain-until-quiet, nunca un solo pump |
| `TUI_SURVEY.md` §8 | Puentes agente→TUI (tmux, node-pty, wexpect, curtaincall/tuiwright, VHS, computer-use) con veredicto por plataforma |

## v4.6.1 — 2026-09-17 — Starter con navegación real

| Alta | Qué |
|------|-----|

| Starter §8 dual-mode | `Read-MenuSelection` portado verbatim de `Istar-Pack.ps1` (flechas + repaint in-place, fallback numerado, `Esc` = salir, `Footer`); `Read-AnyKey` + `Test-InteractiveConsole`; pausa canónica tras cada acción; `Bullet` en `$Script:Box` |
| Fix crash interactivo | `Write-BoxLine` era `Mandatory` y los placeholders le pasan `''` → ahora `[string]$Text = ''` como en ambos canónicos; el crash trap lo reportó con línea exacta |
| Fix geometría repaint | Las filas repintadas usaban la geometría con indent del canónico (`width+2`) sobre esqueleto sin indent → ahora `V + PadRight(inner) + V` con el mismo `$inner`; verificado capturando output (todas las filas = BoxWidth) |
| Fix scroll en ventanas cortas | Newlines entre captura de cursor y repintado scrollean y las filas absolutas quedan stales (filas fantasma, sin separador; reproducido a 20 filas vía ConPTY) → compensación de scroll en `menuTop` + captura de footer tras el hint |
| Live redraw | `Write-Banner` con `Clear-Host` gateado a consola interactiva (como Istar-Pack): cada menú redibuja en limpio en vez de scrollear; pipeado/CI intacto |
| Subtools navegables | `Request-Permission` reescrito sobre `Read-MenuSelection` (flechas, `Action:` en footer, Esc=Deny); paneles hello/diff abren con `Write-Banner` como cada pantalla canónica |
| Progreso live | `Write-ProgressBar -Live`: reescribe una sola línea (`\r` + pad, L1-safe) + cursor oculto + taskbar + elapsed; documentado en §2.4 |
| Full animado | Spinner trio portado (§7b, Braille→Classic en L1) + fase indeterminada en demo + summary line + banner ASCII `MINI TOOL` con FadeIn (fallback texto <78 cols) |
| Crash trap global | `trap` tras el bootstrap: muestra mensaje + línea que falla, espera tecla, exit 1 (la ventana ya no se cierra sin dejar leer el error) |

## v4.6.0 — 2026-09-17 — Survey amplio + degradación runtime

| Alta | Qué |
|------|-----|

| `TUI_SURVEY.md` (nuevo) | lazygit/dockers/k9s, btop/htop, gum/huh/glow/VHS, Spectre/Rich/Ink, ConsoleGuiTools→PSTui, PSFzf, fzf/skim — tablas + top-10 portable + vía de graduación `ocgv` |
| Starter `-Level` (adoptado) | `Auto/L1/L2/L3` con auto-detect (WT→L3, VT→L2, si no L1); L1 fuerza boxes ASCII + barras `Arrow` + silencia VT |
| §15 troubleshooting | Nueva fila: re-init `$Script:` clobbera params bindeados (bug real cazado en este cambio) |

## v4.5.0 — 2026-09-17 — Patrones opencode + Claude Code

| Alta | Qué |
|------|-----|
| `ENCYCLOPEDIA_TUI.md` §17 | Patrones absorbidos de ambas TUIs: permiso triple (default=once, evidencia #48550), diff visible, sesiones/undo/checkpoints, statusline, discovery + mapa house + no-absorbidos + fuentes |
| Starter §8b (adoptado) | `Request-Permission` (once/session/deny, memoria-only), `Write-DiffLine` (`+/−/@@`), `Show-SettingsDiff` (demo con datos reales); progreso demo ahora pide permiso |

## v4.4.0 — 2026-09-17 — Técnicas web con veredicto

| Alta | Qué |
|------|-----|
| `ENCYCLOPEDIA_TUI.md` §16 | 16 técnicas web triadas por nivel L1–L4: gate VT, cursor, OSC 9;4, alt-screen, CSI 2026, ciudadanía CLI, rechazados con porqué + fuentes |
| Starter §1b (adoptado) | `Test-VirtualTerminal`, `Test-WindowsTerminal`, `Hide/Show-Cursor`, `Set/Clear-TaskbarProgress` — todo no-op sin VT/WT; demo los ejercita con `finally` |
| §10.4 | `Write-Question` marcado como shipeado en el starter |

## v4.3.0 — 2026-09-17 — Extras TUI

| Alta | Qué |
|------|-----|
| `Proyectos-PS1-de-Ejemplo/Mini-Tui-Starter.ps1` | Starter (~730 líneas, UTF-8 con BOM obligatorio en PS 5.1): bootstrap + crash trap, capacidades VT gateadas, `-Level` L1/L2/L3, menú dual-mode con flechas, paleta/box, status helpers + `Write-Question`, permiso triple + diff + taskbar OSC 9;4, settings JSON. Sin `Clear-Host` (apto para agentes/CI) |
| `Test-RepoDocs.ps1` | Self-check del repo: archivos requeridos, frontmatter, cero refs legacy en docs estrictos, parse PS1, anchors del abecedario, secciones TUI contiguas. Exit 0/1 |
| `ENCYCLOPEDIA_TUI.md` §14 | Sistema de temas (`$Script:Themes/Descriptions/Accents`, fallback chain, receta para agregar tema) |
| `ENCYCLOPEDIA_TUI.md` §15 | Troubleshooting (mojibake, emoji 2-col, `ValidateSet`, flicker, trailing spaces, hangs en CI, colores PS 5.1, settings) |
| Este `CHANGELOG.md` | Historial del repo |

## v4.2.0 — 2026-09-17 — Auditoría TUI (docs vs código)

| Alta | Qué |
|------|-----|

| Cambio | Detalle |
|--------|---------|
| §2.4 / §2.5 corregidos | Estilos documentados = estilos shipeados (`ValidateSet` real); galería movida a §10.5/§10.6 |
| §5 nota corregida | Paleta = colores; los glyphs se cambian en los helpers |
| De-legacyficación | 4 refs al nombre legacy del template → `Istar-Pack.ps1`; §11 ya no pide dot-sourcear |
| §12 / §13 nuevos | Anatomía del script + bootstrap copiable; contrato de 14 helpers compartidos |
| `ABECEDARIO_ASCII.txt` | Bloque `[AGENT NOTE]` machine-readable (coverage, anchos, no-trim) |
| `Proyectos-PS1-de-Ejemplo/README.md` | Catálogo de helpers + guía template en 6 pasos |

## v3.0.0 — 2026-09-17 — Repo para agentes

| Alta | Qué |
|------|-----|

| Cambio | Detalle |
|--------|---------|
| `AGENTS.md` (nuevo) | Contrato canónico: mapa, routing por tarea, prioridades, convenciones |
| `llms.txt`, `.editorconfig`, `.gitattributes`, `.gitignore` (nuevos) | Índice machine-readable + `.ps1` UTF-8 con BOM + ignora `__pycache__` |
| `Code Format Standards.md` | Reescrito como markdown limpio (sin wrapper PS1), rutas reales, frontmatter |
| `README.md` | Reescrito como router humano/agente |
| `.kilorules` | Reducido a shim que delega a `AGENTS.md` |
| Frontmatter | En `README`, enciclopedias, `DESIGN_STACKS`, `Stack-IstarClaw`, READMEs |
| `Skills/README.md` | Índice de 7 skills con criterios de elección |
| Limpieza | `__pycache__/` eliminados |
