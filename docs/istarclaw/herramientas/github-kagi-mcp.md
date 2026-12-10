# GitHub + Kagi — MCP servers (2026-08-28)

## GitHub — INSTALADO Y VERIFICADO ✅

**Server oficial:** `github/github-mcp-server` v1.11.0 (binario Go nativo ARM64) en `~\.local\share\opencode\mcp\github-mcp-server.exe`.

| Propiedad | Valor |
|-----------|-------|
| Transport | stdio (local) |
| Auth | `GITHUB_TOKEN` (PAT de la cuenta **[account-id]**, scopes: repo, workflow, read:org, gist) |
| Token fuentes | `.env` raíz + variable de usuario Windows (seteadas desde `gh auth token`, nunca expuesto) |
| Toolsets | `repos,issues,pull_requests` → **44 tools verificadas** (handshake initialize+tools/list OK) |
| Config | `opencode.json` → `mcp.github` (local, enabled) |

**Verificado:** `initialize` OK + `tools/list` → 44 tools (`create_repository`, `create_pull_request`, `get_file_contents`, `create_branch`, `create_or_update_file`...).

**Tools disponibles por agregar** (re-editar `--toolsets`): `users` (notificaciones), `code_security` (secret scanning/Dependabot), `dependabot`, `actions` (workflows CI), `discussions`, `gists`, `context` (datos de usuario Git).

**Nota:** el token gh tiene scopes `repo, workflow, read:org, gist` — el server deriva de ahí sus capacidades. Para secret scanning/dependabot hace falta ampliar scopes del PAT.

## Kagi — CANCELADO (28-ago)

Decisión de Isra: **Kagi es de pago** — fuera. Preferimos gratis. Config removida de opencode.json y KAGI_API_KEY removida del .env. La búsqueda premium ya está cubierta gratis por web-search-prime (MCP instalado).

## PAT fine-grained (28-ago)

- Token reemplazado por un **fine-grained PAT** de [account-id] (vía transcript → user env + .env).
- Alcance actual: **12 repos seleccionados con push** (Istar-vscode-setup, istar-code-agent, vscode-copilot-byok, etc.).
- **PENDIENTE:** [account-id]/IstarClaw NO está en la lista de acceso del PAT → agregarlo en GitHub → Settings → Developer settings → Fine-grained tokens → editar token → Repository access. Hasta entonces el MCP no ve este repo (los otros 12 sí).
- Seguridad: el PAT quedó expuesto en el chat de la sesión → recomendable rotarlo cuando toque (generar nuevo y reemplazar en los 2 lugares: user env + .env).

> Kagi removido de `opencode.json` y `.env` el 2026-08-28 — no reinstalar sin evaluar token budget (17 MCPs = techo).

## Nota de seguridad

- Ningún token commiteado: `.env` está gitignored; PAT fine-grained con 12 repos; rotación recomendada si quedó expuesto en transcript previo.

