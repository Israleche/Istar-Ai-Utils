# ROADMAP — Istar AI Utils hub

Único registro vivo de estado, decisiones y pendientes del ecosistema; enlazado desde la raíz en [`AGENTS.md`](../AGENTS.md) e indexado en [`README.md`](README.md).
Al cerrar una tarea: marcar ☑ solo tras su verificación de cierre y anotar fecha/evidencia en la misma fila.

## Base consolidada (2026-12-08, verificado)

- ☑ `IstarFormat/Test-RepoDocs.ps1`: 494 PASS / 0 FAIL, con secciones §13–§17 (verificación conjunta 2026-12-08).
- ☑ Verificación conjunta 2026-12-08: `IstarKit/test/manifest.test.js` 16 checks PASS; `scripts/verify.ps1` 6 checks PASS / 0 failed (incl. Agents kernel sync); `sync-web-assets.mjs --check` OK.
- ☑ Pytest de skills de IstarFormat: 191 passed (+7923 subtests).
- ☑ Job CI `istarformat` en `.github/workflows/ci.yml`, migrado a `verify.ps1 -Only` (un solo step de verificación + paso previo `Install pytest`, ci.yml:73-95; primera corrida en GitHub aún ⚠️ pendiente de push, ver bloqueos).
- ☑ Paleta verde canónica `#bdcea4` / `#486443` en `IstarFormat/DESIGN.md`; lavanda superseded (ver R3).
- ☑ Sync de tokens Frontend → ejemplo con `--check` (`IstarFormat/Frontend/scripts/sync-web-assets.mjs --check`; tokens en `IstarFormat/Frontend/web/shared/tokens.css`).
- ☑ Seguridad visible en ejemplos PS1: instaladores oficiales como excepción visible con marcador chequeable (ver Decisiones).
- ☑ 2026-12-08 Design Lab: targeted re-check completo, 14/14 bugs visuales corregidos (capturas `lab-visual-audit-3/4` en temp; evidencia local, no versionada).
- ☑ Verificación integral disponible en `scripts/verify.ps1` y `Skills/validate-skills.ps1`.
- ☑ Verificación integral final 2026-12-08 (esta corrida; `Start-Process` con stdout/stderr redirigidos a `C:\Users\Isra\AppData\Local\Temp\opencode\verify-final\`, `WaitForExit(600000)`): `pwsh -NoProfile -File scripts/verify.ps1 -Full` exit 0, 43.3 s, 13 checks / 0 failed (defecto 6 + IstarOC 2 + Istar-Control 2 + sync/Lab/pytest IstarFormat: pytest 191 passed + 7923 subtests, Istar-Control 110 passed/12 skipped, ruff «All checks passed!»); `IstarFormat/Test-RepoDocs.ps1` exit 0, 2.9 s, Passed: 494 Failed: 0; `node IstarKit/test/manifest.test.js` exit 0, 0.1 s, 16 contract checks passed; `node IstarFormat/Frontend/scripts/sync-web-assets.mjs --check` exit 0, 0.1 s, «Shared web assets are synchronized.»; Lab vivo GET `http://127.0.0.1:4175/` 200, título «Istar Design Lab», listener 4175 PID 35112 (`node serve.js`) sin parar; `git status --short` 132 total (45 en IstarFormat), `git diff --stat`/`--shortstat` 62 files changed, 1547 insertions(+), 756 deletions(-) — solo conteos, árbol mezcla preexistente + sesión.
- ☑ Fase 2 (2026-12-08, ronda del escritor): `generate.js` portable ☑ (env `ISTAR_OC_CONFIG` + ajv local/configRoot; fragmento NO regenerado — ver bloqueos); scrub rutas runtime ☑ (5 ficheros, envs documentadas; nota comportamiento sync-istar-agent); `verify -Only` ☑ (5 invocaciones PASS: defecto 9.0s/6, istarformat 16.3s/6 con pytest 191+7923, hub 6.6s/5, istaroc 16.8s/2, istar-control 13.6s/2 con ruff OK; `-Full` 13/13 en 41.7s; hang >300s clasificado ENTORNO/runner — pipes anidados, pwsh idle tras completar — con timestamps+comentario en `scripts/verify.ps1:72-75,96-102`).
- ☑ Migración CI→`verify -Only` (2026-12-08): job `istarformat` en `ci.yml:73-95` con un solo step de verificación `Verify istarformat (local entrypoint)` (`pwsh -NoProfile -File scripts/verify.ps1 -Only istarformat`) + paso previo `Install pytest`; steps finales verificados por parse YAML: checkout, setup-node, setup-python, Install pytest, Verify istarformat (local entrypoint). Primer run en GitHub sigue ⚠️ pendiente de push.
- ☑ Nivel local `istar-control-panel` en `scripts/verify.ps1` (2026-12-08): `-Only istar-control-panel` = typecheck + tests (6/6 PASS en esta corrida); incluido en `-Full` (15 checks). Nota: local asume `node_modules` del panel ya instalado — instalado en esta verificación vía `npm install --no-audit --no-fund` (sin `package-lock.json` previo: lock npm nuevo generado y retirado, `bun.lock` intacto, `node_modules/` ignorado vía `.gitignore:16`); CI hace install fresco.
- ☑ Verificación de cierre final (2026-12-08, esta corrida; `Start-Process` con stdout/stderr redirigidos a `C:\Users\Isra\AppData\Local\Temp\opencode\verify-final2\`, `WaitForExit(600000)`): `pwsh -NoProfile -File scripts/verify.ps1 -Only istar-control-panel` exit 0, 5.1 s, 2 checks / 0 failed (typecheck PASS, tests 6 PASS / 0 fail); `pwsh -NoProfile -File scripts/verify.ps1 -Full` exit 0, 52.8 s, 15 checks / 0 failed (incl. IstarFormat self-check 494 PASS / 0 FAIL, Istar-Control 110 passed / 12 skipped, skills pytest 191 passed + 7923 subtests); parse YAML de `ci.yml` OK; Lab GET `http://127.0.0.1:4175/` 200, título «Istar Design Lab», listener PID 35112 (`node serve.js`) intacto (sin timeouts: ningún PID terminado).
- ☑ Migración CI de los jobs `istaroc`/`istar-control`/`istar-control-panel` a `verify.ps1 -Only` (2026-12-08): en `.github/workflows/ci.yml` los 4 jobs terminan en su step `Verify <nivel> (local entrypoint)` con `pwsh -NoProfile -File scripts/verify.ps1 -Only <nivel>` tras sus installs (`uv sync --extra test --extra wgc` en istar-control:22-23, `npm install` en istaroc:64-65 e istar-control-panel:43-44, `Install pytest` en istarformat:88-90; parse YAML OK); primer run real en GitHub sigue ⚠️ pendiente de push.
- ☑ Paridad compileall (2026-12-08): el nivel local `istar-control` ejecuta `uv run python -m compileall -q istar_control` (`scripts/verify.ps1:214`, invocado en `-Only istar-control:311` y en `-Full:343`) replicando el antiguo step CI; `-Full` pasa a 16 checks.
- ☑ Verificación de cierre `-Full` (2026-12-08, esta corrida; `Start-Process` pwsh con stdout/stderr redirigidos a `C:\Users\Isra\AppData\Local\Temp\opencode\verify-final3\`, `WaitForExit(600000)`, sin timeout ni PID terminado): `pwsh -NoProfile -File scripts/verify.ps1 -Full` exit 0, 60.0 s, 16 checks / 0 failed (defecto 6 + IstarOC 2 + Istar-Control 3 [compileall+lint+tests 110 passed/12 skipped] + panel 2 [6 tests PASS] + trío IstarFormat 3 [sync OK, Lab check OK, pytest 191 passed + 7923 subtests]; IstarFormat self-check 494 PASS / 0 FAIL); parse YAML de `ci.yml` OK (4 jobs); Lab GET `http://127.0.0.1:4175/` 200, título «Istar Design Lab», listener 4175 PID 35112 (`node serve.js`) intacto.
- ☑ Verificación de cierre de iteración `-Full` 18 checks (2026-12-08, esta corrida; `Start-Process` pwsh con stdout/stderr redirigidos a `C:\Users\Isra\AppData\Local\Temp\opencode\verify-final5\`, `WaitForExit(600000)`, sin timeout ni PID terminado — jamás el Lab PID 35112): `pwsh -NoProfile -File scripts/verify.ps1 -Full` exit 0, 48.2 s, 18 checks / 0 failed (defecto 7 [kernel SHA256 `4E38A976…` idénticos, manifest 16, skills 33 validated, self-check PS5.1 494 PASS / 0 FAIL, parse 34 ficheros, secret 0 hits, Agents portability scan 21 ficheros / 0 hits] + IstarOC 2 [tests 30 pass / 1 skipped] + Istar-Control 3 [compileall, lint «All checks passed!», tests 110 passed / 12 skipped] + panel 2 [6 tests PASS] + 4 [sync OK, Lab check OK, pytest 191 passed + 7923 subtests, tui-testing SKIP explícito «SKIP: tui-testing deps missing (pywinpty, pyte) - install locally to run» — cuenta PASS sin cobertura real; sigue pendiente instalar `pywinpty`/`pyte` localmente para cobertura real, owner Usuario, ya en «Pendientes con owner»]); nivel nuevo `neuron` re-verificado en esta corrida (standalone local: NO está en `-Full` ni en CI — parse YAML de `ci.yml` OK, 4 jobs sin `neuron`, cada uno cerrando en su step `Verify <nivel> (local entrypoint)` con `-Only istarformat/istaroc/istar-control/istar-control-panel`): `pwsh -NoProfile -File scripts/verify.ps1 -Only neuron` exit 0, 1.9 s, 1 check PASS (48 passed, 3 skipped; conteo propio, coincide con la evidencia del escritor); `pwsh -NoProfile -File IstarFormat/Test-RepoDocs.ps1` exit 0, 3.4 s, Passed: 494 Failed: 0; Lab GET `http://127.0.0.1:4175/` 200, título «Istar Design Lab», listener 4175 PID 35112 (`node serve.js`) vivo al final.
- ☑ Gate V2 solo-errores para el Python de `IstarFormat/Skills` en `scripts/verify.ps1` (2026-12-08, esta corrida de cierre; `Start-Process` pwsh con stdout/stderr redirigidos a `C:\Users\Isra\AppData\Local\Temp\opencode\verify-lint-final\`, `WaitForExit(600000)`, sin timeout ni PID terminado — jamás el Lab PID 35112): check `IstarFormat Python lint (errors)` (`uvx ruff check --select E9,F821,F822,F823 IstarFormat/Skills`; definición en `scripts/verify.ps1:242-251`, invocaciones en `-Only istarformat` (`:322`) y en `-Full` (`:371`)); medición inicial 0 hallazgos («All checks passed!», también en corrida directa de ese `uvx ruff check …` con exit 0 y sin warnings), sin tocar ningún `.py`; el estilo de los snapshots congelados de IstarFormat queda deliberadamente NO gateado. Precisión: el gate de errores sí existe ya vía el `verify.ps1` del hub y entra en CI por el job `istarformat` (su step `-Only istarformat` incluye el `:322`); IstarFormat en sí sigue sin config de lint propia y el estilo no se gatea. Re-verificación `-Full` de esta corrida: `pwsh -NoProfile -File scripts/verify.ps1 -Full` exit 0, 98 s, 19 checks / 0 failed (defecto 7 [kernel SHA256 `4E38A976…` idénticos, manifest 16, skills 33 validated, self-check PS5.1 494 PASS / 0 FAIL, parse 34 ficheros, secret 0 hits, Agents portability scan 21 ficheros / 0 hits] + IstarOC 2 [typecheck + tests 30 pass / 1 skipped] + Istar-Control 3 [compileall, lint «All checks passed!», tests 110 passed / 12 skipped] + panel 2 [typecheck + 6 tests PASS] + 5 de IstarFormat en `-Full` [sync OK, Lab check OK, Python lint errores PASS 0.30 s «All checks passed!», skills pytest 191 passed + 7923 subtests, tui-testing SKIP explícito «SKIP: tui-testing deps missing (pywinpty, pyte) - install locally to run» — cuenta PASS sin cobertura real]); Lab GET `http://127.0.0.1:4175/` 200, título «Istar Design Lab», listener 4175 PID 35112 (`node serve.js`) intacto.
- ☑ Verificación de cierre de iteración `-Full` 21 checks + drift (2026-12-08, esta corrida; `Start-Process` pwsh `-NoProfile -File scripts/verify.ps1 -Full` con stdout/stderr redirigidos a `C:\Users\Isra\AppData\Local\Temp\opencode\verify-final6\`, `WaitForExit(600000)`, sin timeout ni PID terminado — jamás el Lab PID 35112): exit 0, 58.5 s, 21 checks / 0 failed (defecto 7 [kernel SHA256 `4E38A976…` idénticos, manifest 16, skills 33 validated, self-check PS5.1 494 PASS / 0 FAIL, parse 34 ficheros, secret 0 hits, Agents portability scan 21 ficheros / 0 hits] + IstarOC 2 [typecheck + tests 30 pass / 1 skipped] + Istar-Control 3 [compileall, lint «All checks passed!», tests 110 passed / 12 skipped] + panel 2 [typecheck + 6 tests PASS] + editors-tools 2 [Aider installer syntax PASS gateado por contenido de salida — log: `INSTALLER SYNTAX OK` + `CONFIGURATOR SYNTAX OK`, 0.70 s; FreeAI role separation PASS (`validate:roles`, «All role validations passed!», 0.80 s); exclusiones `validate:security`, `validate`/`generate:comparison` (escriben en el repo) y `validate-kilo-configs.ps1` (user-scope) documentadas en el header de `scripts/verify.ps1:41-64`] + 5 de IstarFormat [sync OK, Lab check OK, Python lint errores PASS «All checks passed!», skills pytest 191 passed + 7923 subtests, tui-testing SKIP explícito «SKIP: tui-testing deps missing (pywinpty, pyte) - install locally to run» — cuenta PASS sin cobertura real]); drift-report no-failing en el manifest test (normalización aplicada): `node IstarKit/test/manifest.test.js` exit 0, 0.12 s, 16 checks, compared 17 servers / 7 with drift por campos sin valores [cloudflare `oauth`, godot-mcp `environment`, godot-mcp-toolkit `cwd`+`environment`, memory `environment`, oci-jopsis `environment`, oci-oracle `environment`, tavily `oauth`]; instructions 1 only in fragment (`hooks/post-task-reflection.md`), 0 only in manifest; Lab GET `http://127.0.0.1:4175/` 200, título «Istar Design Lab», listener 4175 PID 35112 (`node serve.js`) vivo al final.
- ☑ `tui-testing` con venv aislado en la skill (2026-12-09, esta corrida; logs en `C:\Users\Isra\AppData\Local\Temp\opencode\tui-venv\`, `Start-Process`+redirect con `WaitForExit`, sin tocar Lab PID 35112): venv creado en `IstarFormat/Skills/tui-testing/.venv` con Python 3.12.10 (`py -3.12`; el `python` por defecto del sistema es 3.14.6), ignorado por git vía `IstarFormat/.gitignore:4:.venv/` (`git check-ignore -v …/.venv/Scripts/python.exe` OK, `git status` sin entradas del venv); instalados solo en ese venv `pywinpty 3.1.2` (wheel cp312), `pyte 0.8.2`, `pytest 9.2.0`; suite directa `.venv\Scripts\python -m pytest -q -p no:cacheprovider IstarFormat/Skills/tui-testing/tests` exit 0, 14 passed / 0 skipped / 0 failed en 89.19 s; `scripts/verify.ps1` (`$checkIstarFormatTuiPytest`) prefiere el python de ese venv cuando existe (probe `import winpty, pyte` + pytest con él) y sin venv conserva el probe con el python del sistema y el SKIP explícito — en CI el venv no existe, así que sigue SKIP igual que antes; re-verificación `pwsh -NoProfile -File scripts/verify.ps1 -Only istarformat` exit 0, 175.5 s, 8 checks / 0 failed (self-check 513 PASS / 0 FAIL), con el check tui en corrida real: «14 passed in 107.21s», fila PASS 111.00 s (sin SKIP); Lab GET `http://127.0.0.1:4175/` 200, título «Istar Design Lab», listener 4175 PID 35112 (`node serve.js`) vivo al final, sin tocar el server. Caveat clasificado (fallo inicial de entorno, no de la suite): `IstarFormat/Test-RepoDocs.ps1` (§4–§5) barría entonces todo `.ps1` bajo `IstarFormat/` incluyendo `.venv`, y el `Scripts/Activate.ps1` generado por `venv` no llevaba BOM → `[FAIL] bom: Activate.ps1` (512 PASS / 1 FAIL) en la primera re-verificación; se añadió BOM UTF-8 solo a ese fichero local ignorado por git (sin tocar tests ni código versionado) y la re-verificación pasó; fix durable posterior: `Test-RepoDocs.ps1` excluye `.venv` de sus barridos (fix durable); un venv recreado desde cero ya no reproduce ese FAIL ni infla el conteo (494 PASS / 0 FAIL con el venv presente en disco), y el BOM añadido a `Activate.ps1` local queda irrelevante.
- ☑ Opción A ejecutada (2026-12-09, esta corrida): las 20 skills congeladas movidas de `IstarFormat/Skills/` a `Archive/IstarFormat-Skills-frozen-2026/` (`git mv`, 179 renames, 0 ins/del en el movimiento); referencias actualizadas en `scripts/verify.ps1` (12 sustituciones: lint solo-errores, 4 destinos pytest de skills, probe/ruta del venv `tui-testing`), `IstarFormat/Test-RepoDocs.ps1` (bases §1/§2/§3/§11/§12/§13 re-apuntadas a la raíz archivada, barridos §9/§10 extendidos al árbol archivado, segundo prefijo `$skillsPrefix` + `$rel` corregido en §12), `IstarFormat/AGENTS.md`, `IstarFormat/DESIGN_STACKS.md`, `Skills/README.md:63` e `IstarFormat/Web/README.md:17`. Única edición sobre el snapshot congelado, autorizada por el padre: aritmética `REPO` en los 5 tests `tui-testing/tests/test_*.py` (subida hasta el ancestro que contiene `IstarFormat/Proyectos-PS1-de-Ejemplo` y descenso a `IstarFormat`; sin tocar aserciones ni lógica) + nota de reubicación en el README archivado; el resto del snapshot está intacto (renames al 100 %). Verificación: `pwsh -NoProfile -File IstarFormat/Test-RepoDocs.ps1` 494 PASS / 0 FAIL (`skills: 20 indexed folders` PASS); `pwsh -NoProfile -File scripts/verify.ps1 -Only istarformat` exit 0, 8 checks / 0 failed (lint sobre la ruta archivada «All checks passed!», skills pytest 191 passed + 7923 subtests desde rutas archivadas, `tui-testing` REAL vía el venv movido a `Archive/IstarFormat-Skills-frozen-2026/tui-testing/.venv`: 14 passed in 87.06s, sin SKIP); `node IstarKit/test/manifest.test.js` 16 PASS. El `.venv` sigue ignorado en la nueva ruta vía `.gitignore:1:.venv/` (`git check-ignore -v` OK) y nunca se stagea. Commit de esta corrida: `refactor(skills): archive frozen IstarFormat skills distribution` (sin push).

## Roadmap por fases

| ID | Fase | Tarea | Estado | Verificación de cierre |
|---|---|---|---|---|
| R1 | 0 | Registro vivo: este `docs/ROADMAP.md`, enlazado desde raíz e índice | ☑ | Existen `docs/ROADMAP.md`, enlace en `AGENTS.md` y entrada en `docs/README.md` (`Test-Path`) |
| R2 | 0 | `.gitignore`: cubrir working copies del hub | ☑ 2026-12-08 | `.gitignore:12-15`; `git check-ignore -v` ×3 OK (`.gitignore:13 AgentsWorkSpace/`, `:14 Skills.legacy-20261130/`, `:15 .playwright-mcp/`); `README.md:46` corregido a «local folder ignored by git» |
| R3 | 0 | Eliminar de `docs/` la contradicción de paleta lavanda | ☑ 2026-12-08 | `docs/istar-format.md:17,33-37` marca lavanda HISTÓRICO/superseded y verde vigente en `IstarFormat/Frontend/web/shared/tokens.css`; grep `v2.1 — normativo`=0 y `B7ACDF\|5F5887`=0 |
| R4 | 0 | Paridad CI mínima: jobs que reproducen los checks locales clave | ☑ 2026-12-08 (paridad; primer run ⚠️) | `.github/workflows/ci.yml:93-95` step 'Verify istarformat (local entrypoint)'; YAML parse OK; primer run en GitHub sigue ⚠️ pendiente (ver bloqueos) |
| R5 | 0 | Banners shim: avisos en shims que remiten a la fuente canónica | ☑ 2026-12-08 | Banners en `IstarFormat/Skills/README.md:8` y `Agents/skills/istar-code-format/SKILL.md:6`; checker en esta corrida: 493 PASS / 0 FAIL, exit 0 |
| R6 | 1 | Sync del kernel de Agents verificable (`Agents/`, gen. en `IstarKit/adapters/opencode/generate.js`) | ☑ 2026-12-08 | `sync-kernel.ps1` + check en `scripts/verify.ps1`; verify: «Agents kernel copies match (SHA256 4E38A976… idénticos)» PASS |
| R7 | 1 | Test de derivación del `MANIFEST` de IstarKit | ☑ PARCIAL 2026-12-08 | `manifest.test.js` 16/16 PASS incl. `distribution_ids`+test, `instructions` sin fantasma, `local_project` hechos; igualdad runtime↔fragmento PENDIENTE de regeneración tras corregir config viva (ver deuda) |
| R8 | 1 | Check de tokens: `IstarFormat/DESIGN.md` vs `tokens.css` | ☑ 2026-12-08 vía checker existente | §17 de `IstarFormat/Test-RepoDocs.ps1:399-402` (hex `DESIGN.md` ⊆ `tokens.css`); PASS `tokens: DESIGN.md hexes present in shared tokens.css` en corrida 494/0, sin script nuevo |
| R9 | 1 | `IstarFormat/Frontend/IMPORT.md` (a crear) + mapping al Design Lab | ☑ 2026-12-08 | `IMPORT.md` creado y mapping al Lab (`IstarFormat/Proyectos-Web-de-Ejemplo/Istar-Design-Lab`) coincide (`Test-Path` ×2 OK) |
| R10 | 2 | `generate.js` portable sin ajv global | ☑ 2026-12-08 | `generate.js` portable ☑ (env `ISTAR_OC_CONFIG` + ajv local/configRoot; fragmento NO regenerado — ver bloqueos/Pendientes con owner); generación de adaptadores sin instalar ajv a nivel global del sistema |
| R11 | 2 | `opencode.json` de la raíz documentado | ☐ | Cada bloque/clave de `opencode.json` explicado y coincidente con el fichero real |
| R12 | 2 | Fallback absoluto para skill del hub fuera del repo | ☐ | Fuera del repo, la skill resuelve por ruta absoluta al hub sin enlaces rotos |
| R13 | 2 | Flatten de `Agents/.git` anidado | ☑ 2026-12-09 | Merge `ccdb0998` (2 padres: hub `503c7b6` + Agents `4ce3ec2`; read-tree `--prefix=Agents/` + commit-tree): `HEAD:Agents` == SRC_TREE `abb400e5…` (diff vacío, 36 ficheros, sin gitlink `160000`); backup anidado conservado en `S:\Proyectos\Agents-nested-backup`; espejo público sincronizado por el push previo (`a388548..4ce3ec2`), futuros por `git subtree split --prefix=Agents`; `verify.ps1` defecto: checks de Agents PASS (kernel sync + portability 21 ficheros), 2 FAIL preexistentes ajenos por `Skills/istar-code-format/SKILL.md` borrado en worktree (anterior al merge; diff PRE→merge solo toca `Agents/`) |
| R14 | 3 | Archivar skills congeladas de IstarFormat (Opción A) | ☑ 2026-12-09 | Snapshot en `Archive/IstarFormat-Skills-frozen-2026/` (179 renames); checker 494/0 y `verify -Only istarformat` 8/0 con pytest (191) y tui-testing (14) reales desde rutas archivadas — ver bullet en «Base consolidada» y D4 |
| R15 | 3 | Inventario de deriva de skills globales frente al hub | ☐ | Inventario publicado con cada deriva clasificada (quedarse / migrar / archivar) |

## Deuda detectada por auditoría transversal (2026-12-08)

Hallazgos ya verificados por explore+reviewer; no cierran ninguna fila R por sí solos.

| Tarea | Evidencia | Fase |
|---|---|---|
| Repos anidados sin `.gitmodules` | ≥8 repos anidados (`Agents/`, `Editors/`×2, `Tools/FreeAI-Reference/`, `Archive/`×3); decisión junto a R13 (flatten `Agents`) | 2 (junto a R13) |
| Higiene git pendiente de shell | Confirmar con `git ls-files` si >30 `desktop.ini` y artefactos (`dist/`, caches) están trackeados; top binarios; `rm --cached` solo si se confirma | 1, antes de D5 |
| MANIFEST: doble fuente de ids | 35 ids vivos vs 20 de distribución (`canonical_distribution` mal etiquetado; test solo cuenta ≥20) → R7 ampliado: mapear ids↔archivos o declarar doble fuente + test cruzado | 1 (R7 ampliado) |
| `mcp.runtime` muerto/stale | `generate.js` copia config viva; fragmento con ruta Godot inexistente y memoria sin env → borrar la sección o hacerla fuente única consumida por el generador + test runtime↔fragmento; igualdad runtime↔fragmento PENDIENTE de regeneración tras corregir config viva (diseño de normalización ya en el informe del escritor; no reescrito aquí) | 1 (R6/R7) |
| `hooks/post-task-reflection.md` inexistente | Fichero inexistente propagado al fragmento → crear o retirar + check en test | 1 |
| MCP local `istar-control` ausente del MANIFEST | MCP local presente en config pero ausente del MANIFEST → registrar o excluir explícito | 1 (R7) |
| Snapshot sensible versionado | ☑ 2026-12-08 redactado: `docs/istarclaw/index-istarclaw.md`, 24 sustituciones (conteos por tipo sin valores; grep IP en `docs/istarclaw/**`: solo loopback, 0 otras) | 1, prioridad seguridad |
| `istar-code-format`: 5 copias / 3 contenidos | La copia de `Agents/` lleva el `name:` canónico con contenido portable → renombrar a `istar-code-format-portable` o shim | 1, tras banner B5 (R5) |
| Docs stale restantes | `reorganization.md` 48→49, ecosystem 18→17 (browse nativo), Istar-Control README `.venv`→uv, `docs/istar-format.md:52` fragmento no incluye IstarFormat, `README.md:75` CI desactualizado, legacy `README:3` registro falso; `AGENTS.md` raíz sin Research/scripts/Plugins-panel ya corregido en `AGENTS.md:17,21,23` (2026-12-08); ☑ 2026-12-08 correcciones docs stale cerradas en 7 ficheros (frases stale viejas =0 en grep de cierre) | 1 |
| Portabilidad runtime ☑ scrub rutas runtime (5 ficheros, envs documentadas; nota comportamiento sync-istar-agent) | Scripts sync/port con defaults `S:\Sync` (pasar a env var), skill `android-modding` con comandos absolutos a sibling, `Tools/opencode-web.ps1` binario absoluto → junto a R10/R11/R12 | 2 (R10/R11/R12) |
| `verify` ≠ CI estructural | Parse/secret sweep solo local, compileall/panel solo CI, `powershell` (5.1) vs `pwsh` divergencia → tarea de unificación (`verify -Only` + paridad), a decidir tras suites | 1 |
| Portabilidad Fase 2 en curso ☑ 2026-12-08 | `generate.js` portable ☑ (env `ISTAR_OC_CONFIG` + ajv local/configRoot; fragmento NO regenerado — ver bloqueos); scrub rutas runtime ☑ (5 ficheros, envs documentadas; nota comportamiento sync-istar-agent); `verify -Only` ☑ (ronda del escritor, 5 invocaciones PASS: defecto 9.0s/6, istarformat 16.3s/6 con pytest 191+7923, hub 6.6s/5, istaroc 16.8s/2, istar-control 13.6s/2 con ruff OK; `-Full` 13/13 en 41.7s; hang >300s clasificado ENTORNO/runner — pipes anidados, pwsh idle tras completar — con timestamps+comentario en `scripts/verify.ps1:72-75,96-102`); sin cerrar R11–R12 | 2 (R10/R11/R12) |

## Commit de base — batches preparados 2026-12-08 (pendiente aprobación, nada commiteado)

Solo inventario y propuesta con comandos de lectura (`git status --porcelain`, `git diff --stat`, `git ls-files --others --exclude-standard`): no se ha ejecutado ningún `git add`/`commit`/`stash` en el hub ni en los repos anidados. La decisión D5 (commit de base limpia) sigue PENDIENTE del usuario; esta sección es su preparación por componentes.

### Inventario real (2026-12-08)

- Hub (`master`): porcelain 132 entradas = tracked 62 (61 modificados + 1 borrado `Skills/.gitkeep`) + untracked 70 entradas; ficheros untracked reales 997. Tracked por top-level: `IstarFormat/` 38M, `MCPs/` 10M, `docs/` 4M, `Skills/` 2M+1D, `scripts/` 2M, y 1M cada uno `.github/`, `.gitignore`, `IstarKit/`, `Plugins/`, `README.md`. Untracked (entradas) por top-level: `Skills/` 34, `docs/` 11, `IstarFormat/` 7, `MCPs/` 6, `IstarKit/` 4, y 1 cada uno `Archive/`, `Agents/`, `Editors/`, `Plugins/` (IstarOC), `Research/`, `Tools/`, `AGENTS.md`, `scripts/`. Ficheros untracked reales por top-level: `Skills/` 731, `Research/` 103, `docs/` 59, `IstarFormat/` 36, `Plugins/` 24, `IstarKit/` 23, `Archive/` 9, `MCPs/` 6, `Editors/` 2, resto 1 (en `Agents/` y `Tools/` el hub cuenta 1 entrada por repo anidado, no sus ficheros internos).
- Repo anidado `Agents/` (`main`): porcelain 11 = 10 tracked modificados + 1 untracked (`scripts/sync-kernel.ps1`); diffstat tracked: 10 files, 27 insertions(+), 11 deletions(-).
- Repo anidado `Tools/FreeAI-Reference/` (`main`): porcelain = 8 tracked (5 modificados + 3 borrados en `scripts/docs/references/limits-*`) + 5 untracked; diffstat tracked: 8 files, 23 insertions(+), 32 deletions(-).
- Asignado a los batches propuestos del hub: 51 tracked + 39 untracked = 90 ficheros. Fuera de batch: 11 tracked y ~958 untracked (ver «Excluidos deliberadamente»).

### Seguridad (pase previo a proponer cualquier add)

- ☑ Ningún batch incluye `.env`, credenciales, `node_modules/` ni `dist/`: porcelain del hub con patrón sensible (`.env|credential|secret|.pem|.key|node_modules|/dist/`) = 0 hits; scan por conteo del diff hub asignado (`api-key`/`password`/`PRIVATE KEY` asignados) = 0; el secret sweep de `scripts/verify.ps1` ya dio 0 hits en sus scopes (ver Base consolidada).
- Paths sensibles o de riesgo vistos y EXCLUIDOS de todos los batches: `Tools/FreeAI-Reference/.codex/config.toml` y `Tools/FreeAI-Reference/.opencode/opencode.json` (config local del repo anidado; posible credencial en texto plano — no revisarla ni commitearla sin decisión expresa), los 3 `desktop.ini` untracked de ese repo, `Plugins/IstarOC/src/secret-guard.ts` (el nombre contiene «secret», es código guard, no una credencial) y `Research/Neuron/.env.example` (plantilla permitida por `.gitignore`), ambos en árboles preexistentes no asignados.
- Ignorados que un `git add` correcto deja fuera pero un `-f` arrastraría: `Istar-Design-Lab/node_modules/` = 180 ficheros ignorados frente a 28 no ignorados; `Plugins/istar-control-panel/node_modules/` = 21033 ficheros ignorados. Regla para todos los batches: `git add -- <rutas explícitas>`, nunca `-A`, nunca `-f`.

### Untracked — decisión por ruta

| Ruta | Ficheros | Recomendación |
|---|---|---|
| `AGENTS.md` (raíz) | 1 | INCLUIR en B4 — mapa del hub nuevo para git; revisar el fichero entero antes del add, no solo las líneas de ROADMAP |
| `docs/ROADMAP.md` | 1 | INCLUIR en B4 |
| `IstarFormat/DESIGN.md` | 1 | INCLUIR en B1 — paleta canónica verde; el checker §17 exige sus hex en `tokens.css` |
| `IstarFormat/AUDITORIA-2026-12-03.md` | 1 | EXCLUIR de la base — auditoría puntual con fecha, no fuente canónica; se queda untracked |
| `IstarFormat/Web/AUDITORIA-SITIOS-2026-12-03.md` | 1 | EXCLUIR de la base — ídem; se queda untracked |
| `IstarFormat/Proyectos-Web-de-Ejemplo/Istar-Design-Lab/` | 28 | INCLUIR en B1 — 1,07 MB total, incluye 9 fuentes binarias (woff2/ttf + OFL) y `package-lock.json`; sus 180 `node_modules/` ignorados quedan fuera |
| `IstarFormat/Proyectos-Web-de-Ejemplo/Istar-Identity-Draft/` | 3 | EXCLUIR de B1 — draft paralelo al Lab; decisión separada antes de versionarlo |
| `IstarFormat/Frontend/IMPORT.md` | 1 | INCLUIR en B1 |
| `IstarKit/test/` (`manifest.test.js`) | 1 | INCLUIR en B5 |
| `Skills/android-modding/SKILL.md` | 1 | INCLUIR en B6 — el directorio entero es ese único fichero; era untracked |
| `scripts/verify.ps1` | 1 | INCLUIR en B3 — era untracked y es el entrypoint que la CI llamará; sin él B3 queda cojo |
| `Agents/scripts/sync-kernel.ps1` (repo Agents) | 1 | INCLUIR en B7, commit dentro del repo `Agents/`, nunca en el hub |
| `IstarFormat/Skills/design-system/templates/design-tokens-starter.css` | 1 | INCLUIR en B2 — referenciado por `generate-slide.py` (`TOKENS_CSS`); observado en inventario, no en la lista inicial |
| `Skills/istar-code-format/references/{house,portable}/SKILL.md` | 2 | INCLUIR en B6 — variante fallback/portable de la skill; observado en inventario |
| Resto de untracked (~950 ficheros: `Skills/` resto ~728, `Research/` 103, `docs/` resto 58 incl. `docs/istarclaw/` 49, `IstarKit/adapters/` resto 17 + `memory/` 3 + `README.md`, `Archive/` 9, `MCPs/` diag 6, `Editors/` 2, `Plugins/IstarOC/` 24, `Skills/validate-skills.ps1`) | — | EXCLUIR — suciedad preexistente no atribuida a esta sesión; cada árbol necesita su propia decisión, nunca `git add .` |

### Batches propuestos

| Batch | Repo | Rutas (git add exacto, resumido si son muchas) | Ficheros | Commit propuesto | Verificación previa al commit |
|---|---|---|---|---|---|
| B1 | hub | `git add -- IstarFormat/Frontend/README.md IstarFormat/Frontend/docs/WEB-DESIGN-SYSTEM.md IstarFormat/Frontend/scripts/sync-web-assets.mjs IstarFormat/Proyectos-Web-de-Ejemplo/README.md IstarFormat/Proyectos-Web-de-Ejemplo/HTML-Presentation-Starter/slides.js IstarFormat/Proyectos-Web-de-Ejemplo/IstarCloud-Design-System/index.html IstarFormat/DESIGN.md IstarFormat/Frontend/IMPORT.md IstarFormat/Proyectos-Web-de-Ejemplo/Istar-Design-Lab/` (sin `-f`) | 36 = 6 tracked (61+/16−) + 30 untracked | `feat(istarformat): add Design Lab, Frontend import and canonical DESIGN` (71) | `sync-web-assets.mjs --check` OK; checker §17 (`DESIGN.md` ⊆ `tokens.css`); Lab responde 200 si está levantado |
| B2 | hub | `git add -- IstarFormat/Test-RepoDocs.ps1 IstarFormat/Proyectos-PS1-de-Ejemplo/ IstarFormat/Skills/README.md IstarFormat/Skills/design-system/scripts/generate-slide.py IstarFormat/Skills/design-system/templates/design-tokens-starter.css IstarFormat/Skills/design/ IstarFormat/Skills/rive-integration/SKILL.md IstarFormat/Skills/slides/references/html-template.md IstarFormat/Skills/ui-ux-pro-max/SKILL.md IstarFormat/Web/LOCAL-RESOURCES.md IstarFormat/Web/README.md` + los 13 docs núcleo uno a uno (`IstarFormat/.gitattributes`, `.gitignore`, `.kilorules`, `ABECEDARIO_ASCII.txt`, `AGENTS.md`, `CHANGELOG.md`, `Code Format Standards.md`, `ENCYCLOPEDIA_STACK.md`, `ENCYCLOPEDIA_TUI.md`, `README.md`, `Stack-IstarClaw.md`, `Stack-Web.md`, `llms.txt`); `IstarFormat/Web/` NO como directorio: arrastraría `AUDITORIA-SITIOS-2026-12-03.md` (excluida) | 33 = 32 tracked (983+/455−) + 1 untracked | `fix(istarformat): align checker, PS1 security markers and design skills` (71) | `IstarFormat/Test-RepoDocs.ps1` 494 PASS / 0 FAIL; pytest de skills 191 passed (+7923 subtests) |
| B3 | hub | `git add -- .github/workflows/ci.yml scripts/verify.ps1` | 2 = 1 tracked (54+/12−) + 1 untracked | `ci: run verify.ps1 -Only levels in all hub jobs` (47) | Parse YAML OK; `verify.ps1 -Only` de los 4 niveles + `-Full` en verde (primer run real en GitHub solo tras push del usuario) |
| B4 | hub | `git add -- .gitignore README.md docs/README.md docs/istar-ai-ecosystem.md docs/istar-format.md docs/skills-suite.md AGENTS.md docs/ROADMAP.md` | 8 = 6 tracked (88+/74−) + 2 untracked | `docs(hub): add root map and living roadmap, ignore working copies` (65) | `git check-ignore` ×3 OK (working copies); grep lavanda normativa = 0; enlaces a `docs/ROADMAP.md` desde raíz e índice |
| B5 | hub | `git add -- IstarKit/MANIFEST.json IstarKit/test/manifest.test.js IstarKit/adapters/opencode/generate.js` (solo ese adaptador; los otros 17 ficheros de `adapters/` quedan fuera) | 3 = 1 tracked (37+/9−) + 2 untracked | `feat(istarkit): manifest distribution ids and portable generate.js` (66) | `node IstarKit/test/manifest.test.js` 16 PASS; fragmento NO regenerado (fuera de este batch, ver bloqueos) |
| B6 | hub | `git add -- Skills/.gitkeep Skills/README.md Skills/istar-code-format/SKILL.md Skills/istar-code-format/references/ Skills/android-modding/ scripts/port-codex-to-claude.py scripts/sync-istar-agent.js` (resto de `Skills/` untracked, fuera) | 8 = 5 tracked incl. 1 borrado (135+/74−) + 3 untracked | `fix(portability): env-based paths in hub skills and scripts` (59) | Grep de rutas absolutas (`S:\Sync`, `C:\Users`) en el diff = 0; ejecutar `Skills/validate-skills.ps1` en local sin incluirlo en el add |
| B7 | `Agents/` (`main`) | `git -C Agents add -- AGENTS.md skills/istar-code-format/SKILL.md scripts/sync-kernel.ps1` | 3 = 2 tracked (6+/3−) + 1 untracked | `feat(agents): sync kernel via script and mark portable skill template` (69) | `pwsh -File scripts/sync-kernel.ps1` sin diff neto del kernel; check «Agents kernel copies match» en `verify.ps1` PASS |
| B8 | `Tools/FreeAI-Reference/` (`main`) | `git -C Tools/FreeAI-Reference add -- scripts/opencode-web.ps1` | 1 tracked (9+/4−) | `fix(scripts): resolve opencode binary from OPENCODE_BIN or PATH` (63) | `opencode-web.ps1 -Help` responde; grep de la ruta absoluta antigua en el diff = 0 |

Estado dry-run (2026-12-08, sin staging real; `git diff --cached --stat` vacío en hub, `Agents/` y `Tools/FreeAI-Reference/` tras los dry-run):

- B1 (hub): dry-run re-validado 2026-12-08: 36 ficheros, 0 errores de pathspec.
- B2 (hub): dry-run re-validado 2026-12-08: 33 ficheros, 0 errores de pathspec.
- B3 (hub): dry-run re-validado 2026-12-08: 2 ficheros, 0 errores de pathspec.
- B4 (hub): dry-run re-validado 2026-12-08: 8 ficheros, 0 errores de pathspec.
- B5 (hub): dry-run re-validado 2026-12-08: 3 ficheros, 0 errores de pathspec.
- B6 (hub): dry-run re-validado 2026-12-08: 8 ficheros, 0 errores de pathspec.
- B7 (`Agents/`): dry-run re-validado 2026-12-08: 3 ficheros, 0 errores de pathspec.
- B8 (`Tools/FreeAI-Reference/`): dry-run re-validado 2026-12-08: 1 ficheros, 0 errores de pathspec.

Desviaciones respecto a la agrupación sugerida (1 línea): B7 y B8 se reducen a las rutas de esta sesión porque el inventario muestra tracked extra preexistente en ambos repos anidados; `MCPs/` y el panel quedan sin batch por ser 100% preexistentes; `Istar-Identity-Draft/` y las dos auditorías quedan fuera de B1/B2; B2 absorbe los 13 docs núcleo de IstarFormat por coherencia con el checker §13–§17.

### Excluidos deliberadamente (sin batch)

- Hub tracked (11): `MCPs/Istar-Control/` 10 ficheros (código y tests, diffstat 178+/129− junto al panel) y `Plugins/istar-control-panel/README.md` (sucio preexistente, no de esta sesión; su `node_modules/` instalado va ignorado). Revisión fichero a fichero en una propuesta aparte; no mezclar con la base.
- `Agents/` tracked (8): `CONTRIBUTING.md`, `README.md`, `SECURITY.md` y `agents/istar-{context,read,search,think,vision}.md` — conjunto coherente v6/permissions ajeno al resumen de sesión; batch aparte en ese repo tras revisar el diff entero.
- `Tools/FreeAI-Reference/` tracked (7): `AGENTS.md`, `CONTRIBUTING.md`, `README.md`, `tutorials/agents/claude-code/setup-free.md` y los 3 borrados `scripts/docs/references/limits-*`; más sus 5 untracked (2 configs locales + 3 `desktop.ini`). Todo fuera de B8.
- Untracked del hub no listados arriba (~950 ficheros): ver fila «Resto de untracked» — ninguno entra en estos batches.

### Orden de commit recomendado

1. B4 (docs hub) — cierra el mapa y la `.gitignore` de working copies; sin dependencias de código. Verificar: check-ignore ×3 y enlaces.
2. B1 (Lab+Frontend+DESIGN) — debe preceder a B2: en un árbol limpio el checker §17 de B2 exige `IstarFormat/DESIGN.md` ya versionado. Verificar: sync `--check` + §17.
3. B2 (checker/PS1/skills) — el grueso tracked de IstarFormat. Verificar: `Test-RepoDocs.ps1` 494/0 + pytest de skills.
4. B5 (IstarKit) — independiente; dejar anotado que el fragmento sigue sin regenerar. Verificar: manifest test 16 PASS.
5. B6 (portability) — `Skills/` raíz + `scripts/` raíz. Verificar: grep rutas absolutas = 0 + validate-skills local.
6. B3 (CI) — último del hub: `verify.ps1` ya commiteado entra en la misma foto que los jobs que lo invocan. Verificar: parse YAML + `verify.ps1 -Full`; el primer run en GitHub lo evidencia el push del usuario.
7. B7 y B8 (repos anidados) — en cualquier orden entre sí, al final por higiene: son commits en `Agents/` y `Tools/FreeAI-Reference/`, nunca en el hub. Riesgo a evitar: jamás `git add Agents/` ni `git add Tools/` en el hub (quedarían gitlinks sin `.gitmodules`; el flatten de `Agents/.git` es la tarea R13, pendiente de decisión y de árbol limpio).

## Decisiones

Plantilla por decisión (3 líneas): Decisión / Por qué / Cómo revertir. Una decisión
pendiente se registra igual, pero marcada PENDIENTE y sin efectos hasta que el usuario la tome.

### D1. Paleta verde canónica; lavanda superseded

- Decisión: verde `#bdcea4` / `#486443` vigente en `IstarFormat/DESIGN.md`; lavanda superseded.
- Por qué: una sola paleta canónica evita contradicciones entre docs, tokens y ejemplos.
- Cómo revertir: restaurar valores lavanda en `IstarFormat/DESIGN.md` y tokens, y anotar el cambio aquí.

### D2. Instaladores oficiales: excepción visible chequeable

- Decisión: los instaladores oficiales en ejemplos PS1 son excepción visible con marcador chequeable; sin hashes fijados a ramas `main`.
- Por qué: un hash contra una rama móvil rompe en cuanto upstream publica; la excepción marcada es auditable en cada revisión.
- Cómo revertir: retirar el marcador y fijar hashes/versiones inmutables en los ejemplos afectados.

### D3. Reformateo de comillas de generate-slide.py aceptado

- Decisión: se acepta el reformateo de comillas en `generate-slide.py`; semántica verificada por smoke.
- Por qué: el smoke cubre el comportamiento; el diff de formato no cambia la salida.
- Cómo revertir: restaurar el fichero desde el commit previo y repetir el smoke.

### D4. Skills: Opción A ejecutada (2026-12-09; sustituye al estado «pendiente» anterior)

- Decisión: Opción A tomada y ejecutada el 2026-12-09 (ver bullet en «Base consolidada» y fila R14): distribución congelada archivada en `Archive/IstarFormat-Skills-frozen-2026/`, canónica del hub sin cambios en `Skills/`. Única edición sobre el snapshot: aritmética `REPO` de los 5 tests de `tui-testing` + nota de reubicación en su README.
- Por qué: una única fuente canónica por skill elimina la deriva entre hub y copia global.
- Cómo revertir: si se elige otra opción, sustituir esta nota por la decisión tomada y su plan de migración.

### D5. Commit de base limpia — PENDIENTE de decisión del usuario

- Decisión: PENDIENTE. Hacer un commit de base limpia antes de Fase 1+.
- Por qué: el árbol tiene suciedad preexistente; sin base limpia, cada verificación posterior mezcla ruido ajeno.
- Cómo revertir: no aplica hasta tomarla; si se rechaza, registrarlo aquí y asumir la revisión por ficheros.

### D6. Tema cerrado por instrucción del usuario (2026-12-09)

- Decisión: Ignorar context7 por completo: no sanear/rotar la credencial en la config viva, no regenerar el fragmento desde la config viva tal cual; el drift-report del manifest test permanece no-failing.
- Por qué: instrucción explícita del usuario de ignorarlo al completo, sin acción pendiente ni del usuario ni del agente.
- Cómo revertir: solo si el usuario lo reabre explícitamente, registrando aquí la nueva decisión.

## Pendientes/bloqueos conocidos

- `tui-testing`: suite corrida localmente con venv aislado en la propia skill (ver bullet ☑ 2026-12-09 en «Base consolidada»; 14 passed, ignorado por git) y `verify.ps1` la ejecuta si ese venv existe —sin venv (p. ej. en CI) el check sigue siendo SKIP explícito, no cobertura—. `IstarFormat/Test-RepoDocs.ps1` excluye `.venv` de sus barridos recursivos, así que recrear el venv ya no rompe el self-check (494 PASS / 0 FAIL con venv presente) y el BOM añadido a `Activate.ps1` local es irrelevante.
- ⚠️ CI primer run sigue pendiente en GitHub (paridad R4 verificada localmente 2026-12-08, YAML OK): `setup-python@v5` en `.github/workflows/ci.yml` sin referencia previa en el repo; primer run pendiente.
- Working tree con suciedad preexistente: no commitear a ciegas; revisar `git status`/`git diff` de cada fichero antes de cualquier commit.
- Design Lab: targeted re-check completo 2026-12-08, 14/14 corregidos (ver Base consolidada; capturas `lab-visual-audit-3/4` en temp, evidencia local no versionada).
- Fragmento IstarKit NO regenerado: `generate.js` portable ☑ no implica fragmento regenerado; regeneración en standby por decisión registrada (ver D6 y «Pendientes con owner»).

## Pendientes con owner

| Tarea | Owner | Desbloqueo |
|---|---|---|
| Regeneración del fragmento IstarKit + promoción del drift-report (hoy no-failing: 17 comparados / 7 con deriva) a gate | Ninguno en curso | En standby por instrucción del usuario (context7 ignorado); las divergencias restantes (godot/oci/memoria/oauth) siguen registradas como deriva visible, sin regeneración mientras tanto |
| Batches de commit B1–B8 preparados en este mismo ROADMAP (sección «Commit de base», nunca `git add .` a ciegas) | Usuario aprueba; ejecución: agente o usuario por batch | Aprobación del usuario por batch (ver D5) |
| Primer run CI en GitHub (jobs en push/PR; setup-python@v5 sin referencia previa en el repo) | Usuario (push) / CI lo evidencia | Push del usuario; CI evidencia el primer run |
| Flatten de Agents/.git (subtree, precedente docs/istar-format.md) | ☑ 2026-12-09 ejecutado (merge `ccdb0998`, ver R13) | Hecho: subtree en el hub; backup conservado en `S:\Proyectos\Agents-nested-backup` hasta que el padre verifique el push |
| Archivar 20 skills congeladas (Opción A: a `Archive/` + migrar targets pytest/lint/tui) | ☑ 2026-12-09 ejecutada (ver «Base consolidada» y D4) | Hecho: snapshot en `Archive/IstarFormat-Skills-frozen-2026/`; `verify.ps1` apunta a las rutas archivadas; commit sin push en esa tarea |
| tui-testing deps: instalar `pywinpty`+`pyte` localmente para cobertura real | ☑ 2026-12-09 (venv aislado en la skill; ver bullet en «Base consolidada») | Si se borra el venv: `py -3.12 -m venv Archive/IstarFormat-Skills-frozen-2026/tui-testing/.venv` + `.venv\Scripts\python -m pip install pywinpty pyte pytest` (sin paso BOM: `Test-RepoDocs.ps1` excluye `.venv` de sus barridos, 494 PASS / 0 FAIL con venv presente); `verify.ps1` la ejecuta si el venv existe; en CI sin venv sigue SKIP explícito |
| Timeout por-check in-script en `verify.ps1` — NO implementado a propósito | Agente (no aplica) | Hang >300 s clasificado ENTORNO/runner (pipes anidados, pwsh idle tras completar); mitigación = timeout de runner documentado en `scripts/verify.ps1:72-75` |

## Cómo mantener este fichero

- Leerlo antes de cambios estructurales; actualizar estado y decisiones en la misma modificación que los produce.
- No borrar decisiones superadas: marcarlas superseded y enlazar a la vigente; el histórico es parte del registro.
- Comprobar enlaces y rutas citadas con `Test-Path` antes de cerrar cada tarea que toque este fichero.
