# Manus (manus.im) — Agente de acción / task execution

> Registrado: 2026-08-26 · Fuente: manus.im + docs API + reviews 2026 · Verificación web-first

## Qué es

"Action engine": agente AI de propósito general que **ejecuta tareas completas** (no solo responde). Tiene acceso a computadora virtual: planifica, navega la web, usa tools, escribe código, y entrega resultados finales (informes, slides, sitios webs, análisis de datos). Modelo Manus 1.6 (Lite en free tier).

## Capacidades principales

| Capacidad | Detalle |
|-----------|---------|
| Ejecución asíncrona | Lanzas la tarea, trabaja en su VM cloud aunque cierres sesión (killer feature vs Cursor/Lovable) |
| Wide Research | Paraleliza investigación masiva multi-fuente |
| Browser operator | Opera navegador real (login, clicks, scrapes) |
| Outputs | Slides, websites, imágenes, música, informes, análisis |
| Integraciones | Mail Manus, Slack, mobile/desktop apps, **API REST** |
| Pricing | Free 300 créditos/día · Standard $20/mo 4.000 créditos · planes superiores; cobro por tarea consumida |

## Manus API (lo relevante para Istar)

REST para embeber al agente completo programáticamente:
- Enviar tareas → Manus planifica/ejecuta/usar tools → recibe resultados (files, URLs).
- Gestión de archivos adjuntos a tareas.
- Docs: <https://manus.im/docs/integrations/manus-api>

## Evaluación de integración con IstarClaw

| Vía | Veredicto | Razón |
|-----|-----------|-------|
| MCP server oficial | ❌ No existe estable a la fecha | No hay server público verificado — no añadir sin handshake JSON-RPC |
| Tool del agente local (`manager/agent/tools`) | ⏸️ Diferido | Requiere `MANUS_API_KEY` (de pago por créditos); solo si Isra consigue key |
| Skill opencode | ❌ Innecesario | IstarCode YA hace lo mismo localmente (ejecución autónoma + tools + verificación V1-V6); delegar a Manus sería coste sin ganancia |
| **Referencia documental** | ✅ Esta doc | Patrón de producto útil para comparar arquitectura del agente IstarClaw (async jobs, créditos, wide research paralelo) |

## Ideas importables al agente IstarClaw

1. **Wide Research pattern**: sub-tareas de investigación lanzadas en paralelo a subagentes — ya parcialmente cubierto por delegación paralela de IstarCode; validar subir concurrencia.
2. **Async job model**: tareas largas como jobs persistidos (IstarClaw server ya tiene worker/scheduler — modelo similar).
3. **Entrega de outputs como artefactos** (URL a archivo generado) vs texto en chat.

## Conclusión (ACTUALIZADA 2026-08-26)

Según criterio de Isra (absorber tools agénticas), las técnicas de Manus se absorben — ver análisis completo e implementación en **`docs/agente-local/patrones-manus.md`**:

| Absorbido | Dónde |
|-----------|-------|
| Wide Research (paralelo + síntesis) | ✅ Tool `wide_research` nueva en agente local (`manager/agent/agents/research/`) + skill opencode `wide-research` |
| Outputs como artefactos | ✅ Informes markdown en `~/.ai-agent/artifacts/<fecha>/` |
| Browser operator | Ya cubierto (Playwright MCP) |
| Async jobs | Diferido (infra existente cubre) |
| Créditos/sesiones/canales | Ya cubiertos o no aplican |

**Fix colateral:** parser DDG Lite mejorado (decodifica redirects `uddg=`, filtra ads/trackers, dedup por dominio) — beneficia a todos los tools de research.
