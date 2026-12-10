# Cal.com + Firecrawl — evaluados 2026-09-04

## Cal.com — scheduling open source (NO integrado, documentado)

**Qué es:** alternativa open source a Calendly (AGPL, self-hostable con Docker). Free tier individual muy generoso: unlimited event types, Stripe payments, workflows, webhooks, 100+ integraciones. Teams $12/u/mo, Orgs $28.

**Por qué no se integra a OpenCode:** requiere cuenta personal del usuario + no expone tool calls útiles para el agente (es una app de scheduling, no una herramienta de desarrollo). Su valor es como *producto para startups*, no como capacidad del agente.

**Dónde encaja:** startup stack (scheduling $0) — documentado en `startup-stack-2026.md` como alternativa a Calendly. Si algún proyecto necesita booking embebido: Cal.com Atoms/Embed + API.

## Firecrawl — context API para agentes (skill instalada, MCP pendiente de key)

**Qué es:** API de search/scrape/interact/crawl para agentes (176.5K⭐ open source, YC). 150K empresas (Apple, Canva, Lovable, Zapier). Free: 1,000 créditos/mes sin tarjeta (1 crédito = 1 página scrapeada; search = 2/10 resultados; interact = 2/minuto browser).

**Por qué SÍ mejora OpenCode:** es exactamente la capa "web → contexto limpio" que usan los agentes top:
- scrape con JS rendering + markdown limpio (**93% menos tokens** que HTML crudo)
- search (pregunta → contenido completo, sin 2 pasos)
- interact (click/type/navigate en páginas con login/paginación)
- extract con JSON schema (datos estructurados sin parsing)
- Capta screenshots, PDFs, DOCX

**Estado:** skill `firecrawl` instalada con comandos CLI/SDK. **Pendiente:** API key free (signup sin tarjeta en firecrawl.dev) → entonces agrego el MCP oficial + `FIRECRAWL_API_KEY` en env.

**Jerarquía web del ecosistema (actualizada):**
```
Búsqueda rápida          → websearch nativo (gratis, ilimitado)
Fetch simple             → webfetch nativo / web-reader Z.ai
Scrape JS-heavy/anti-bot → Firecrawl (1K créditos/mes)   ← NUEVO (con key)
Browser interactivo      → playwright MCP (local, gratis)
Research profundo        → istarsearch (multi-fuente)
```
