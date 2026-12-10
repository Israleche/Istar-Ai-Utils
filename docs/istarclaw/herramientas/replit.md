# Replit (replit.com) — Cloud IDE + Agent + MCP oficial

> Registrado: 2026-08-28 · Fuente: replit.com + docs.replit.com · **MCP OFICIAL verificado — instalado en opencode**

## Qué es

Cloud IDE con **Replit Agent** (v4, ago-2026): generación full-stack conversacional, ejecución paralela de tareas (kanban multi-user), auth/db/hosting/monitoring incluidos. 50M usuarios, $525M ARR (2026). Free tier + Core $18-20/mes + Pro $90/mes.

## MCP OFICIAL (lo que cambia todo vs Manus/Base44)

Lanzado 14-ago-2026. Server remoto verificado:

| Propiedad | Valor |
|-----------|-------|
| URL | `https://replit-mcp.com/server/mcp` |
| Transport | Streamable HTTP |
| Auth | OAuth (protected-resource discovery) — **requiere cuenta Replit** |
| Estado endpoint | ✅ vivo (401 sin auth = esperando OAuth, verificado 28-ago) |

**Tools (8):** `create_app_from_prompt` (con app_stack: react_website, mobile_app, data_visualization, 3d_game...), `search_apps`, `resolve_app_by_name`, `list_apps`, `ask_question` (preguntar al Agent sin modificar), `update_app_using_prompt`, `publish_app`, `get_publish_status`.

## Estado en IstarClaw

- ✅ **Agregado a `opencode.json`** (mcp.replit, remote, enabled) — backup: `opencode.json.bak-mcp-replit`
- ⏳ **PENDIENTE: autenticación OAuth** (requiere tu interacción):
  1. Abrir opencode → ejecutar `/mcp` (o dejar que opencode detecte el server al conectar)
  2. Seleccionar `replit` → Authenticate → login Replit → Allow
  3. Probar: *"List my recently updated Replit projects"*
- Si no tenés cuenta: el **free tier alcanza** (créditos diarios de agent + 1 proyecto live)

## Uso en el ecosystem Istar

| Flujo | Cómo |
|-------|------|
| Prototipo rápido desde IstarCode | "Crea una app en Replit que haga X" → `create_app_from_prompt` → URL publicada |
| Inspección sin modificar | `ask_question` sobre un app existente |
| Iterar MVP | `update_app_using_prompt` + `publish_app` + `get_publish_status` |
| Complemento de IstarCode | Base44/Replit para MVPs desechables; IstarCode para código real. Con MCP, Replit pasa a ser una tool más del agente |

## Notas

- Con builds/DB alineados (handoff 2026-08-28) no hay conflicto: Replit vive en su cloud, opencode solo lo controla vía MCP.
- Alternativa comunidad existe (NOVA-3951/Replit-MCP vía GraphQL) — no instalada; el oficial la tapa.
- Replit también consume MCP servers (los apps de Replit pueden conectar a nuestros servers) — bidireccional, no usado por ahora.
