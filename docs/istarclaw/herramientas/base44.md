# Base44 (base44.com) — Plataforma vibecoding full-stack (Wix)

> Registrado: 2026-08-28 · Fuente: base44.com + TechCrunch + reviews 2026 · SaaS de pago, NO instalable

## Qué es

Plataforma de **vibe coding full-stack** adquirida por Wix ($80M, 2025). Describe una idea en lenguaje natural → genera **app funcional completa**: backend + storage + auth + pagos + hosting + integraciones incluidos. Desde jun-2026 tiene **modelo propio** (busca independizarse de frontier models). Free tier + planes $16-160/mes por créditos.

## Capacidades

| Capacidad | Detalle |
|-----------|---------|
| Apps/Sitios/Juegos/Herramientas | Generación full-stack conversacional |
| **Superagentes** | Agentes 24/7 conectados a tus tools (inbox, calendario) que ejecutan flujos mientras duermes |
| Integraciones 1-click | Slack, Gmail, Calendar, Notion, HubSpot, Salesforce + API externa |
| Pagos nativos | Cobra directamente desde la plataforma |
| SEO/GEO panel | Scan + mejoras priorizadas aplicadas por IA (Google, ChatGPT, Gemini) |
| Generación de video | Describe → video para heroes/onboarding |
| Rediseño con preview | Opciones de diseño con vista previa ANTES de aplicar |
| Design tokens globales | Colores/fuentes definidos 1 lugar → toda la app |
| GitHub integration | Plan Builder $40/mo — **export/exportable de código** |

## Evaluación de integración con IstarClaw

| Vía | Veredicto |
|-----|-----------|
| Instalación/tool del repo | ❌ SaaS cerrado, sin API de construcción pública, sin MCP — nada que instalar |
| Solapa con IstarCode | Parcial: Base44 es constructor no-code (otro público); IstarCode es agente de código profesional |
| **Puente real** | ⚡ Plan Builder incluye GitHub: prototipos rápidos en Base44 → export a repo → refinamiento con IstarCode. Útil para MVPs desechables sin gastar tiempo del agente |

## Técnicas absorbidas al diseño de IstarClaw (criterio absorción)

1. **Rediseño con preview antes de aplicar** → aplicar al dashboard del agent: cambios de UI propuestos con preview, no ciegos.
2. **Design tokens globales** (colores/fuentes en 1 lugar) → ya alineado con el patrón de themes; formalizar tokens si el dashboard crece.
3. **Superagentes (agente que actúa sobre tools mientras duermes)** → ya existente: `routine.py` + scheduler + worker VPS son exactamente ese modelo.
4. **SEO/GEO scan con acciones priorizadas por IA** → patrón importable para el portal istarcloud.uk (auditoría → lista priorizada → aplicar).
5. **Créditos/planificación por fases** → no absorber (SaaS); IstarClaw ya tiene usage.py.

## Conclusión

Registrado como **referencia de producto + puente de prototipado**. Si algún día creás una cuenta (free tier alcanza para probar), el flujo valioso es: MVP en Base44 → GitHub → pulido en IstarCode. Sin cuenta/API key no hay nada más que hacer acá.
