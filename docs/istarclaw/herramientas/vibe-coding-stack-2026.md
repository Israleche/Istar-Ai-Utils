# Vibe Coding Stack 2026 — Estado IstarClaw

> Sintesis web-first 28-ago-2026 · Fuentes: choosely.ai, FrenchyDigital, Taskade, Inithouse, v0/bolt/lovable/replit docs oficiales
> Criterio Istar: como equipo técnico con **opencode como IDE principal**, los vibe builders son *complementos de prototipado*, no reemplazos.

## TL;DR para IstarClaw

| Necesidad | Herramienta recomendada | Estado en IstarClaw |
|-----------|-------------------------|---------------------|
| App full-stack pulida (SaaS real) | **Lovable** | ✅ **MCP instalado** `mcp.lovable.dev` (OAuth, free tier) |
| Prototipo full-stack rápido desde cero | **Replit** | ✅ **MCP activo** (OAuth hecho) |
| UI pixel-perfect (React/Tailwind) | **v0 by Vercel** | ✅ **MCP instalado** `v0.app/api/mcp` (OAuth, free $5/mes) |
| App React/Next genérica rápida | **Bolt.new** | 📋 Evaluado — **sin MCP oficial** (StackBlitz WebContainer, token-based, free 1M tokens/mes) |
| Código real a largo plazo | **opencode** (actual) + opcional **Cursor/Windsurf** | ✅ opencode es el core; Cursor es alternativa, no complemento |
| No-code visual puro | **Bubble** | ❌ No aplica a equipo técnico |

**Ranking senior-engineering (Frenchy Digital, 2026, composite calidad/handoff):** Lovable 9.4 > Cursor 9.2 > Windsurf 8.9 > Bolt 8.6 > v0 8.4 > Replit 7.8 > Base44 7.6 > a0.dev 7.5 (mobile) > Bubble 7.0

## Qué ya instalamos / evaluamos en esta sesión

| Herramienta | Veredicto | Detalle |
|-------------|-----------|---------|
| **Replit MCP** | ✅ Instalado + OAuth | `replit-mcp.com/server/mcp` (8 tools: create/update/publish apps). Free tier daily credits. |
| **Lovable MCP** | ✅ **Instalado ahora** | `mcp.lovable.dev` (Streamable HTTP, OAuth discovery 200 — scopes `projects:read/write/create`, `workspaces:read/write`). Todos los planes (free incluido, créditos aplican). Tools: `create_project`, `send_message`, `get_project`, `deploy_project`, `list_projects`, `get_diff`... |
| **Monday MCP** | ✅ Instalado + token (90 tools) | Work management — no es vibe builder pero completa el loop tarea→código |
| **GitHub MCP** | ✅ Instalado + PAT fine-grained (44 tools) | `github-mcp-server` local ARM64 (`repos,issues,pull_requests`) |
| **Base44** | 📋 Evaluado — no instalable | Wix-owned, sin MCP/API, puente via GitHub export (plan Builder $40) |
| **Manus** | 📋 Evaluado + absorbido | Patrones Wide Research / async jobs absorbidos a `wide-research` skill+tool |
| **v0** | ✅ **Instalado 28-ago** | `v0.app/api/mcp` (Streamable HTTP, OAuth, 401 sin auth = vivo). UI specialist, free $5/mes. Complemento de Lovable para UI pura |
| **Bolt.new** | 📋 Evaluado — sin MCP | WebContainer en browser, multi-framework (Vue/Svelte/Next), **único con React Native/Expo mobile**, 1M tokens free/mes. Sin MCP → no instalable directo; uso via web |

## Comparativa rápida (vibe builders puros)

| Dimensión | Lovable | Bolt | v0 | Replit | Base44 |
|-----------|---------|------|----|--------|--------|
| Best for | Full-stack web pulido + Supabase | Prototipo ultra-rápido + mobile | UI React pura | All-in-one + aprender | Internal tools rápido |
| Stack | React+TS+Supabase | Multi (elige) | Next+Tailwind | Multi | Full-stack Wix |
| Backend | ✅ nativo Supabase | ✅ Bolt Cloud | Limitado (2026+) | ✅ nativo | ✅ nativo |
| Deploy | 1-click | Netlify/Bolt Cloud | Vercel | 1-click | 1-click |
| Mobile | No | **Sí (RN/Expo)** | No | No | No |
| MCP oficial | ✅ `mcp.lovable.dev` | ❌ | ✅ `v0.app/api/mcp` | ✅ `replit-mcp.com` | ❌ |
| Free tier | ~30 créditos/mes | 1M tokens/mes | $5 | daily credits | 25 msg/mes |
| Precio pago | $25-50/mes | $25/mes (10M) | $20/mes | $17-100/mes | $16-160/mes |
| GitHub | 2-way sync | Sí | Sí | Sí | Solo Builder $40 |
| Handoff a dev senior | **Excelente (9.4)** | Medio | UI solo | Medio | Medio |

## Workflow híbrido recomendado para IstarClaw (equipo técnico)

```
Fase 1 — Descubrimiento (horas):  v0 → Lovable/Bolt → Replit
         UI en v0 → app full-stack en Lovable → alternativas rápidas en Bolt
Fase 2 — Validación (días):       Lovable/Replit deploy → feedback usuarios
Fase 3 — Producción (semanas):    opencode (IstarCode) — refactor, RLS, Stripe, hardening
                                  + GSAP/Motion/Rive para pulido visual
```

**Regla de oro (Inithouse, validada en producción):** "Lovable para construir, Cursor/opencode para graduar a producción, v0 para componentes sueltos cuando Lovable falla en UI."

## Próximos pasos — AMBOS MCP INSTALADOS, SIGUIENTE: AUTH

1. **Autenticar Lovable + v0** — en opencode: `/mcp` → `lovable` → Authenticate (OAuth Lovable) → lo mismo para `v0` (OAuth Vercel). Ambos free tier alcanzan para probar.
2. **Test Lovable (free, sin gastar):** `list_projects` / `list_workspaces` (gratis) para verificar conexión.
3. **Test v0 (free, sin gastar):** `generate_component` simple o `list_projects` para verificar.
4. **Crear primer proyecto de prueba:** `create_project initial_message="landing minimal para IstarClaw"` en Lovable **o** `create_chat` en v0 — consume créditos, avisa antes.

## Notas

- Todos los MCP instalados consumen créditos del servicio remoto en `create/send` (gratis para `list/get`). Probar con prompts cortos primero.
- Lovable Enterprise requiere habilitación manual de MCP en Settings → Security. Free/Pro/Business lo trae activo por defecto.
- Fuente del ranking: Frenchy Digital handoff data (decenas de proyectos 2025-26), no marketing.
