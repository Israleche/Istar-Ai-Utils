---
title: Stack IstarClaw — Quick Reference
description: Resumen copiable del stack IstarClaw en 30 segundos (deps, modelos, portal, Docker). Detalle en ENCYCLOPEDIA_STACK.md.
version: 1.0.0
load-when: setup rápido del stack sin leer la enciclopedia completa
---

# Stack IstarClaw — Quick Reference

> **Companion resumido de `ENCYCLOPEDIA_STACK.md`** — versión para copiar/pegar directo.
> Ubicación: raíz del repo (`Stack-IstarClaw.md`).

---

## Stack en 30 segundos

| Capa | Tech | Puerto | Comando para levantar |
|------|------|--------|-----------------------|
| **Server** | FastAPI + Uvicorn + SQLite + APScheduler (`src/`) | 6767 | `python run.py` / `docker compose up -d` |
| **Manager** | FastAPI + PySide6 + Typer + Rich (`manager/`) | 8900 | `python -m manager.main` |
| **Agent** | 82 tools (9 dominios) + Skills SKILL.md (`manager/agent/`) | 8900 `/agent` | `python -m manager.agent.main chat` |
| **Portal** | HTML/CSS/JS nativo + GSAP/Lenis/Rive/Motion/Anime.js (`portal/`) | 6790 (nginx) | `scp portal/* → /var/www/portal/` |
| **Registry** | Node 18 + Ajv + Cheerio (`registry/`) | — | `npm --prefix registry run validate` |
| **Gateway** | OmniRoute 291 providers (`omniroute/`) | 20128 | `diegosouzapw/omniroute:latest` (arm64) |

---

## Dependencias — copiar/pegar

### Python (`requirements.txt`)

```
fastapi>=0.115.0
uvicorn>=0.32.0
pydantic>=2.10.0
httpx>=0.28.0
python-dotenv>=1.0.1
tenacity>=8.5.0
apscheduler>=3.10.0
jinja2>=3.1.0
webauthn>=2.4.0
authlib>=1.3.0
cryptography>=42.0.0
typer>=0.15.0
rich>=13.9.0
PyYAML>=6.0.1
PySide6>=6.6.0
pystray>=0.19.0
Pillow>=10.0.0
pytest>=8.0.0
pytest-asyncio>=0.24.0
```

### Node (`package.json` raíz)

```json
{
  "dependencies": {
    "@rive-app/canvas": "^2.41.0",
    "gsap": "^3.15.0",
    "lenis": "^1.3.26",
    "motion": "^13.1.1",
    "animejs": "^4.5.0",
    "playwright": "^1.61.1"
  }
}
```

---

## Modelos LLM (ver `src/openrouter.py` + `src/config.py`)

```
PROVIDER_FALLBACK_ORDER=openrouter,groq,cerebras,gemini,nvidia

Favoritos por tarea (.env):
  MODEL_CHAT=nvidia/nemotron-3-ultra-550b-a55b:free
  MODEL_CODE=poolside/laguna-xs-2.1:free
  MODEL_REASON=nvidia/nemotron-3-ultra-550b-a55b:free
  MODEL_SEARCH=openai/gpt-oss-20b:free
  MODEL_LIGHT=nvidia/nemotron-nano-9b-v2:free
  MODEL_VISION=nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free
```

Fallback = favorito → pool por tarea → pool global → si OpenRouter cae → Groq → Cerebras → Gemini → NIM (8 modelos, 3 keys rotadas).

---

## Portal — Design System v5

```css
--font: "Segoe UI Variable Text", Inter, system-ui;
--serif: "Fraunces", Georgia;
--mono: "IBM Plex Mono", Cascadia Code;
--bg: #0f0e0c;  --accent: oklch(0.76 0.1 175);  --r: 12px;
/* Features: oklch(), color-mix(in oklab), @property, color-scheme: dark light */
```

JS: `fetch` health (cors/no-cors) → `localStorage HIST_KEY=istarcloud-hist-v1` → `<canvas class="spark">` + `div.uptime-bars` + `Ctrl+K` palette + `View Transitions` theme + `Lenis` + `GSAP ScrollTrigger/SplitText` + `Rive`.

---

## Docker (server)

```dockerfile
FROM python:3.12-slim AS build
RUN pip install --prefix=/install -r requirements.txt
FROM python:3.12-slim
COPY --from=build /install /usr/local
COPY src/*.py ./  # + panel/, web/, enroll/
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/app
EXPOSE 6767
CMD ["sh", "-c", "python -m uvicorn main:app --host 0.0.0.0 --port 6767"]
```

`docker-compose.yml`: 3 servicios misma imagen (`app`/`worker`/`scheduler`), red `agente-net`, `127.0.0.1:6767:6767`, `restart: unless-stopped`.

---

## Ver doc completa

→ `ENCYCLOPEDIA_STACK.md` (16 secciones, 32KB, 146 tests, 291 providers, 85 tools, 16 referencias)
