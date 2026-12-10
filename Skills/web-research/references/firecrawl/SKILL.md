---
name: firecrawl
description: >
  Use Firecrawl (search/scrape/interact/crawl) to extract clean LLM-ready data from the web when webfetch or playwright fall short (JS-heavy, anti-bot, structured content). Use when asked to scrape a hard site, extract data into a JSON schema, crawl a whole site, or interact with pages (login/pagination). The hosted MCP is enabled keyless with reduced limits; set FIRECRAWL_API_KEY to raise them to 1,000 credits/month. Covers the CLI, Python/Node SDK and the MCP endpoint.
---

# Firecrawl — context API para agentes

Search + scrape + interact + crawl con JS rendering y markdown limpio (93% menos tokens que HTML). Free: 1,000 créditos/mes sin tarjeta (1 crédito = 1 página; search = 2/10 resultados).

## Estado actual

El MCP `firecrawl` está activo y **sin API key** (tier hosted keyless: límites reducidos). Funciona para scrape puntual; para volúmenes sube la key.

## Setup (opcional, con API key)

```bash
# API key en firecrawl.dev (signup free, sin tarjeta) → env de usuario:
FIRECRAWL_API_KEY=fc-xxx
# Reinicia la app después: el valor se lee al arrancar el proceso.
```

## CLI esencial

```bash
firecrawl scrape https://ejemplo.com --format markdown
firecrawl search "query" --limit 5
firecrawl crawl https://ejemplo.com --depth 2 --limit 50
firecrawl interact https://ejemplo.com  # click/type/navigate con prompts
```

## SDK Python

```python
from firecrawl import Firecrawl
app = Firecrawl(api_key="fc-YOUR_API_KEY")
app.scrape('https://ejemplo.com')                          # markdown limpio
app.search("query", limit=5)                               # pregunta → contenido
app.scrape(url, formats=[{"type":"json","schema":{...}}]) # datos estructurados
r = app.scrape("https://amazon.com"); app.interact(r.metadata["scrapeId"], prompt="Search 'keyboard'")
```

## Cuándo usar vs herramientas existentes

| Caso | Herramienta |
|------|-------------|
| Búsqueda rápida / fetch simple | websearch / webfetch nativo (gratis) |
| Página JS-heavy o anti-bot que falla en webfetch | **Firecrawl scrape** |
| Datos estructurados (precios, listings, contactos) | **Firecrawl extract con schema** |
| Sitio completo | **Firecrawl crawl** |
| Interacción (login, paginación, formularios) | **Firecrawl interact** o playwright local |
| Browser local gratis sin límites | playwright MCP |

## Reglas

- Solo URLs públicas o con autorización (nunca credenciales en prompts de interact).
- 1,000 créditos/mes free: scrape simple primero, interact (2/min) solo cuando sea necesario.
- MCP oficial disponible para Cursor/Claude/Windsurf — agregar a opencode.json cuando haya key.

