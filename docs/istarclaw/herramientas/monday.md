# Monday.com — MCP oficial (hosted)

> Registrado: 2026-08-28 · Fuente: developer.monday.com · **MCP OFICIAL verificado — ACTIVADO (2026-08-28, token verificado) hasta tener token**

## Qué es

Plataforma de work management (boards, CRM, proyectos). Expone **MCP oficial hosted** con **60+ tools** de lectura/escritura sobre su GraphQL API — es el puente para que IstarCode gestione tareas/proyectos de Monday directamente.

## Datos del server

| Propiedad | Valor |
|-----------|-------|
| URL | `https://mcp.monday.com/mcp` |
| Transport | Streamable HTTP |
| Auth | Bearer con API token personal (simple) u OAuth 2.0 |
| Endpoint verificado | ✅ 28-ago: 401 `invalid_token` sin credencial = vivo |
| Rate limit | Consume el límite diario de API del account (cuidado con workflows de muchas llamadas) |
| Seguridad | User-scoped: cada tool call ejecuta con los permisos del usuario autenticado |

## Estado en IstarClaw: ✅ ACTIVADO (2026-08-28, 90 tools verificadas)

- `opencode.json` → `mcp.monday` (remote, `enabled: true`, Bearer `{env:MONDAY_API_TOKEN}`) — verificado `tools/list` 90 tools
- `.env` → `MONDAY_API_TOKEN=eyJ...` (seteado en user env + .env)
- Verificado: `initialize` HTTP 200 + 90 tools > 60 documentadas

## Si necesitas rotar token

1. monday.com → avatar → **Developers** → **My access tokens** → Regenerate
2. Reemplazar en `.env` y variable de usuario `MONDAY_API_TOKEN` → reiniciar opencode

## Uso típico en el ecosystem Istar

| Flujo | Ejemplo |
|-------|---------|
| Gestión de tareas por voz/chat | "Creá un item en el board Proyectos con estos datos" |
| Sincro con rutina | `routine.py` + MCP → reporte diario del board en la mañana |
| Reportería | "Resumí el estado del board X y guardalo como artefacto" |

## Notas

- Sin cuenta de monday.com no hay nada más que hacer — la plataforma es de pago por equipo (hay free tier hasta 2 seats).
- Alternativa comunidad: `mondaycom/mcp` (GitHub, stdio local) — no instalada; el hosted oficial la tapa (auto-updates).
- `Api-Version` header opcional para pinear versión (`2026-07`).

