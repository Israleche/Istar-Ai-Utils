---
title: ENCYCLOPEDIA_STACK — Stack Tecnológico IstarClaw
description: Stack completo IstarClaw auditado (server, portal, manager, LLM, Docker, packaging). Leer por sección (§1-§12), no entero.
version: 1.0.0
load-when: al replicar una capa del stack IstarClaw; para setup rápido usar Stack-IstarClaw.md
---

# ENCYCLOPEDIA_STACK — Stack Tecnológico IstarClaw

> **Referencia histórica, no fuente de arquitectura vigente.** Contiene
> decisiones y versiones retiradas (incluidos Electron/PySide6). Para el estado
> local actual consulta `Stack-IstarClaw.md` y el `AGENTS.md`/manifests del
> checkout objetivo. No ejecutar recetas de VPS de este documento.

> **Versión 1.0 — 2026-08-31** · Companion de `ENCYCLOPEDIA_TUI.md`
> Documenta **todas** las tecnologías, librerías, servicios y patrones de desarrollo usados en **IstarClaw** (portal + app + server + infra). Diseñado para que cualquier agente (humano o IA) pueda replicar el stack sin leer el código fuente.
>
> Fuente auditada: `S:\Proyectos\IstarClaw` — `src/`, `manager/`, `portal/`, `registry/`, `omniroute/`, `scripts/`, `pyproject.toml`, `requirements.txt`, `package.json`, `Dockerfile`, `docker-compose.yml`, `ARCHITECTURE.md`, `AGENTS.md`.

---

## Cómo usar este documento

| Si quieres... | Ve a... |
|---------------|---------|
| Entender la arquitectura global en 1 diagrama | §1 Visión General |
| Replicar el backend 24/7 | §2 Server (`src/`) |
| Entender el gateway multi-LLM | §3 LLM & Modelos |
| Replicar el portal web | §4 Portal (`portal/`) |
| Replicar la app de escritorio Windows | §5 Manager + Agent (`manager/`) |
| Entender animaciones del portal | §6 Librerías de Animación |
| Replicar la infra VPS / deploy | §7 Infra & Deploy |
| Replicar tooling de calidad | §8 Tooling & Calidad |
| Entender persistencia | §9 Persistencia |
| Replicar packaging .exe | §10 Packaging |
| Entender el registry de agentes free | §11 Registry |
| Crear skills como en IstarClaw | §12 Skills & Plugins |

> **Regla de oro Istar Format:** los archivos de ejemplo **siempre ganan** sobre best-practices genéricas. Este documento documenta el stack *real*, no el aspiracional.

---

## 1 — Visión General

### 1.1 Diagrama de 3 capas

```
                    ┌─────────────────────┐
                    │       USUARIO       │
                    │ laptop · PC · móvil │
                    └──────────┬──────────┘
                               │
              ┌────────────────┼────────────────┐
              ▼                ▼                ▼
     ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
     │ src/ (server)│ │manager/agent │ │ registry/ KB │
     │  VPS 24/7    │ │ Windows 11   │ │ free AI deps │
     │ FastAPI:6767 │ │ CLI+GUI:8900 │ │ Node validate│
     └──────┬───────┘ └──────┬───────┘ └──────┬───────┘
            └────────────────┼────────────────┘
                             ▼
                   ┌──────────────────┐
                   │  LLM providers   │
                   │ OpenRouter → Groq│
                   │ Cerebras → Gemini│
                   │ NVIDIA NIM       │
                   └──────────────────┘
```

### 1.2 Stack por capa (resumen 1-línea)

| Capa | Directorio | Runtime | Puerto | Tech principal |
|------|-----------|---------|--------|---------------|
| Server 24/7 | `src/` | Python 3.12 · Docker · Ubuntu 24.04 aarch64 | 6767 (127.0.0.1) | FastAPI + Uvicorn + SQLite + APScheduler + httpx |
| Manager (app local) | `manager/` | Python 3.12 · Windows-only | 8900 | FastAPI + PySide6 + Typer + Rich + Supervisor |
| AI Agent | `manager/agent/` | Integrado en Manager (`/agent`) | 8900 `/agent` | 82 tools · 9 dominios · Skills SKILL.md |
| Portal | `portal/` | Nginx :6790 · HTML/CSS/JS nativo | 6790 | GSAP + Lenis + Rive + Motion + Anime.js |
| Registry | `registry/` | Node.js >=18 | — | Ajv + Cheerio + node-fetch |
| OmniRoute | `omniroute/` | Node.js (Next.js) | 20128 | 291 providers · RTK+Caveman |
| Pterodactyl | VPS :80 | PHP-FPM | 80 | Game servers (Minecraft :25566 TCP directo) |

---

## 2 — Server 24/7 (`src/`)

> **Ubicación:** `S:\Proyectos\IstarClaw\src\` · **Deploy:** 3 contenedores Docker (`app`/`worker`/`scheduler`) · **Docs:** `ARCHITECTURE.md`

### 2.1 Dependencias Python (server core) — `requirements.txt`

| Paquete | Versión mínima | Uso en IstarClaw | Archivo |
|---------|---------------|------------------|---------|
| `fastapi` | >=0.115.0 | Framework API REST + docs OpenAPI | `src/main.py`, `manager/api.py` |
| `uvicorn` | >=0.32.0 | Servidor ASGI (único server) | `run.py`, `Dockerfile` |
| `pydantic` | >=2.10.0 | Validación request/response (BaseModel) | `src/main.py` |
| `httpx` | >=0.28.0 | Cliente HTTP async (LLM calls) | `src/llm.py`, `src/openrouter.py` |
| `httpx2` | >=2.0.0 | Fork httpx para TestClient sin warnings | `tests/` |
| `python-dotenv` | >=1.0.1 | Carga `.env` desde `/opt/agent/.env` → `./.env` → `<repo>/.env` | `src/config.py` |
| `tenacity` | >=8.5.0 | Retry backoff exponencial (429/503) | `src/openrouter.py` |
| `apscheduler` | >=3.10.0 | Scheduler: backup 03:00, resumen 23:00 | `src/scheduler.py` |
| `jinja2` | >=3.1.0 | Templates panel web | `src/panel/` |
| `webauthn` | >=2.4.0 | Passkey / WebAuthn | `src/passkey.py` |
| `authlib` | >=1.3.0 | OAuth Google | `src/oauth_google.py` |
| `cryptography` | >=42.0.0 | Cifrado / keys | `src/enroll/` |
| `python-multipart` | — | Upload archivos (FormData) | `src/main.py` |

### 2.2 Módulos `src/` (qué hace cada archivo)

| Módulo | Responsabilidad | Endpoints / Funciones clave |
|--------|----------------|-----------------------------|
| `src/main.py` | API FastAPI principal | `GET /health`, `POST /api/chat`, `POST /api/chat/stream` (SSE), `GET /api/history`, `GET/POST /api/tasks`, `POST /api/decisions`, `POST /api/exec` (sandbox), `POST /v1/chat/completions` (OpenAI-compat) |
| `src/llm.py` | Cliente LLM unificado (2 niveles fallback) | `chat(task_type, messages)`, `stream_chat()`, `resolve_models()`, cache `_DEAD`/`_RATE_LIMITED` |
| `src/openrouter.py` | Cliente OpenRouter puro | Escalera por tarea (_POOLS), _GLOBAL_POOL, retry tenacity, reasoning_effort |
| `src/config.py` | Config central (Settings dataclass frozen) | `Settings` con keys de todos los providers, modelos por tarea, `provider_fallback_order` |
| `src/db.py` | SQLite — schema auto-creado | Tablas: `conversations`, `tasks`, `decisions`, `files_meta`, `summaries` |
| `src/memory.py` | Capa memoria sobre `db.py` | `save_message()`, `list_conversation()`, `create_task()`, `log_decision()` |
| `src/auth.py` | Auth estándar | `require_token` (Bearer / X-Panel-Token / cookie), modo dev si no hay `PANEL_TOKEN` |
| `src/accounts.py` | Multi-usuario | `ensure_bootstrap_admin()`, roles admin/user/guest, `MAX_USERS=10` |
| `src/worker.py` | Worker loop 5s | Cola `tasks` (kind: `shell` acotado, `reason`) |
| `src/scheduler.py` | APScheduler | `backup.sh` 03:00, resumen 23:00 |
| `src/sandbox.py` | Terminal acotado | `run_sandboxed(cmd, cwd, timeout)` — whitelist, sin shell injection |
| `src/panel/` | Panel web estático | `panel/index.html` + `panel/static/{app.js, style.css}` montado en `/app` |

### 2.3 Imports — gotcha crítico

```python
# ✅ Correcto (top-level, sys.path incluye src/):
from config import settings
from auth import require_token
from llm import chat

# ❌ Incorrecto:
from src.config import settings  # falla en Docker/pytest
```

> `run.py` inyecta `src/` en `sys.path`; `pytest.ini` → `pythonpath = src .`; `Dockerfile` copia `src/*.py` a `/app` y pone `PYTHONPATH=/app`.

### 2.4 CORS

Sin wildcard: `allow_credentials=True` con `"*"` es inválido. Orígenes en `CORS_ORIGINS` env (default `localhost` + `127.0.0.1` + `:6767`).

---

## 3 — LLM & Modelos (multi-provider)

### 3.1 Estrategia de fallback (2 niveles)

```
Nivel 1 (dentro de OpenRouter):  favorito de config → pool por tarea → pool global
    ↕ si OpenRouter falla (404 masivo / 402 / rate-limit sostenido)
Nivel 2 (entre providers):  OpenRouter → Groq → Cerebras → Gemini → NVIDIA NIM
    (sigue PROVIDER_FALLBACK_ORDER, solo providers con key en .env)
```

Cache en-proceso: `404 → _DEAD` (permanente hasta reinicio), `429/503/timeout → _RATE_LIMITED` (TTL 60s).

### 3.2 Modelos por tarea (OpenRouter Tier 1 — solo `:free`) — verificados LIVE 2026-08-12/14

| Tarea | Favorito (`MODEL_*` en .env) | Pool de fallback (orden) |
|-------|-------------------------------|--------------------------|
| `chat` | `nvidia/nemotron-3-ultra-550b-a55b:free` (550B, ctx 1M) | super-120b → gpt-oss-20b → north-mini-code → gemma-4-31b → laguna-xs-2.1 → nano-9b |
| `code` | `poolside/laguna-xs-2.1:free` | north-mini-code → lightning-30b → gpt-oss-20b → super-120b → ultra-550b → laguna-s-2.1 → nano-9b |
| `reason` | `nvidia/nemotron-3-ultra-550b-a55b:free` | super-120b → gpt-oss-20b → north-mini-code → gemma-4-31b → laguna-xs-2.1 → nano-9b |
| `search` | `openai/gpt-oss-20b:free` | nano-9b → super-120b → gpt-oss-20b → north-mini-code |
| `light` | `nvidia/nemotron-nano-9b-v2:free` | lfm-2.5-2.6b → nano-12b-vl → lightning → gpt-oss-20b → laguna-xs-2.1 → super-120b |
| `vision` | `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | nano-12b-vl → gemma-4-31b → gemma-4-26b → omni-30b → super-120b |

**Modelos deprecados (404 confirmado — NUNCA usar):** `tencent/hy3:free`, `nvidia/nemotron-3-nano-30b-a3b:free`, `poolside/laguna-m.1:free`, `laguna-xs2:free`.

### 3.3 Providers de fallback

| Provider | Env key | Base URL | Modelo default |
|----------|---------|----------|----------------|
| `openrouter` | `OPENROUTER_API_KEY` (+ `TIER0`) | `https://openrouter.ai/api/v1` | ver tabla por tarea |
| `groq` | `GROQ_API_KEY` | `https://api.groq.com/openai/v1` | `llama-3.3-70b-versatile` |
| `cerebras` | `CEREBRAS_API_KEY` | `https://api.cerebras.ai/v1` | `gemma-4-31b` |
| `gemini` | `GEMINI_API_KEY` | `https://generativelanguage.googleapis.com/v1beta` | `gemini-2.5-flash` |
| `nvidia` | `NVIDIA_NIM_KEY_PRIMARY/FALLBACK1/2` (3 keys) | `https://integrate.api.nvidia.com/v1` | `z-ai/glm-5.2` |

Escalera NIM (8 modelos): `glm-5.2 → deepseek-v4-flash → inkling → minimax-m3 → step-3.7 → lightning-30b → super-120b → nano-30b`. Omite `ultra-550b` en NIM (timeout >120s).

### 3.4 `reasoning_effort` — solo estos modelos lo soportan

```
nvidia/nemotron-3-ultra-550b-a55b:free  → [high, medium]
nvidia/nemotron-3-super-120b-a12b:free  → [medium, low]
openai/gpt-oss-20b:free                 → [high, medium, low] (mandatory)
+ prefijos z-ai/glm*, deepseek*, qwen3* (por si se configuran como favoritos NIM)
```

---

## 4 — Portal Web (`portal/`)

> **Servido por:** nginx :6790 en VPS, deploy `scp → /tmp → sudo mv /var/www/portal/` · **Tipo:** landing multi-file nativa (sin framework SPA)

### 4.1 Archivos

| Archivo | Rol |
|---------|-----|
| `portal/index.html` | Landing: hero + bento (servicios) + status page (uptime 30d) + Minecraft + infra + footer + palette Ctrl+K |
| `portal/styles.css` | Design system v5 "editorial bank" (ver §4.3) |
| `portal/app.js` | Runtime JS nativo (ver §4.4) |
| `portal/login.html` | Login dedicado |
| `portal/manifest.webmanifest` | PWA manifest |
| `portal/assets/logo.svg` | Logo |
| `portal/assets/icons/{google,github,apple}.svg` | Iconos OAuth |
| `portal/assets/rive/{vehicles,off_road_car}.riv` | Assets Rive demo |

### 4.2 HTML — secciones

```
#top (hero: kicker + title + sub + CTA + stats + console live)
#servicios (bento: api / omni / sync / panel — probe + spark canvas)
#estado (status-board: uptime-bars por servicio, localStorage 30d)
#minecraft (mc-card + consola Pterodactyl)
#admin-cta (hidden, solo admin → api.istarcloud.uk/app/)
#infra (Internet → Cloudflare → VPS → branches + chips 0 puertos públicos)
footer + palette (dialog Ctrl+K)
```

Head: `preconnect` a `api/omni/sync/pterodactyl` + `fonts.googleapis.com`, `dns-prefetch` a `api.mcstatus.io`, `theme-color #08090a`.

### 4.3 CSS — Design System v5 ("editorial bank" híbrido Griffin)

| Token | Valor | Uso |
|-------|-------|-----|
| `--font` | `Segoe UI Variable Text / Inter / system-ui` | Body sans |
| `--serif` | `Fraunces / Iowan Old Style / Georgia` | Display titles |
| `--mono` | `IBM Plex Mono / Cascadia Code` | Kicker, labels, code |
| `--bg` | `#0f0e0c` (dark, `.light` → cream/stone) | Fondo |
| `--accent` | `oklch(0.76 0.1 175)` (teal) | Acento |
| `--r` | `12px` | Radius cards |
| Features CSS 2026 | `oklch()`, `color-mix(in oklab, ...)`, `@property`, `color-scheme` | — |
| Fuentes Google | `Fraunces:ital,opsz,wght@0,9..144,300..600` + `IBM Plex Mono:400,500` | — |

Fondo: `aurora` (3 blobs) + `grid-lines` + `grain` + `progress` bar.

### 4.4 JS Runtime (`portal/app.js`)

| Feature | Implementación |
|---------|---------------|
| Health engine | `fetch` con `mode: cors` (api) / `no-cors` (omni/sync/panel, opaque), `AbortSignal.timeout(6000)`, `localStorage HIST_KEY=istarcloud-hist-v1`, `MAX_POINTS=48`, cap 2400 (~30d) |
| Sparklines | `<canvas class="spark" data-spark>` 88×22 |
| Uptime bars | `div.uptime-bars[data-bars]` × 30d |
| Command palette | `Ctrl+K` / `#palette-btn` — `dialog palette` con `input#palette-input` + `ul#palette-list`, nav ↑↓ + Enter + Esc |
| Theme | `View Transitions API` — toggle `#theme-btn` (moon/sun SVG), `html.light` |
| Scroll | `Lenis` (`portal/demos/lenis.min.js`) |
| Animaciones | `GSAP` (ScrollTrigger, SplitText) (`portal/demos/gsap*.js`) |
| Rive | `@rive-app/canvas` (`portal/demos/rive.js` + `.riv`) |
| Minecraft live | `api.mcstatus.io` → `#mc-card #mc-players / #mc-version` |
| Login gate | `#portal-gate` fullscreen — usuario/pass + passkey + Google OAuth + registro con `istarclaw.key` |

### 4.5 Demos (`portal/demos/`)

| Demo | Archivo | Librería |
|------|---------|----------|
| GSAP | `gsap-demo.html` + `gsap.min.js` + `gsap-ScrollTrigger/SplitText/ScrollSmoother` | GSAP 3.15 |
| Lenis | `lenis-rive-demo.html` + `lenis.min.js` | Lenis 1.3.26 |
| Rive | `rive-demo.html` + `rive.js` | @rive-app/canvas 2.41 |
| Motion | `motion-demo.html` + `motion.js` | Motion 13.1 |
| Anime.js | `animejs-demo.html` + `anime.min.js` | Anime.js 4.5 |

---

## 5 — Manager + Agent (`manager/`)

> **Windows-only** — no entra en Docker · **Puerto:** 8900 · **Entry:** `manager/launcher.py` (GUI) / `manager/main.py` (CLI Typer)

### 5.1 Dependencias Python (Manager + Agent)

| Paquete | Versión | Uso |
|---------|---------|-----|
| `typer` | >=0.15.0 | CLI Manager y Agent |
| `rich` | >=13.9.0 | Output coloreado / tablas CLI |
| `PyPDF2` | >=3.0.0 | Lectura PDF (knowledge) |
| `pdfplumber` | >=0.11.0 | Extracción texto PDF avanzada |
| `PyYAML` | >=6.0.1 | Parse SKILL.md frontmatter |
| `PySide6` | >=6.6.0 | GUI nativa (Manager exe) |
| `pystray` | >=0.19.0 | System tray icon |
| `Pillow` | >=10.0.0 | Iconos tray |

### 5.2 CLI del Manager (`manager/main.py` — Typer)

```
manager status [name]       → estado de servicios
manager start [name]        → arrancar servicio(s)
manager stop [name]         → detener servicio(s)
manager restart [name]      → reiniciar servicio(s)
manager boot [--monitor]    → arranca todo + health-check cada 15s
manager down                → detiene todo + monitoreo
manager serve [--port]      → API REST :8900
manager monitor [interval]  → health-check loop
manager events [limit]      → últimos eventos
manager telemetry           → métricas (tokens, requests, cost)
manager quit                → POST /shutdown
```

### 5.3 Servicios supervisados (`manager/services/`)

| Servicio | Archivo | Puerto / URL | Comportamiento |
|----------|---------|--------------|----------------|
| `agent` | `services/agent.py` | `:8900 /agent/health` (built-in in-process) | No arranca proceso externo; running si `GET /agent/health` responde |
| `omniroute` | `services/omniroute.py` | `:20128` | OmniRoute AI Gateway |
| `opencode_web` | `services/opencode_web.py` | `:3150` (rango 3150–3160, proxy `opencode.localhost` vía Caddy) | OpenCode web |
| `caddy` | `services/caddy.py` | — | Caddy reverse proxy (`opencode.localhost → 127.0.0.1:3150`) |
| `vps_tunnel` | `services/vps_tunnel.py` | — | Túnel VPS (`C:\temp\tunnel-ollama-persistente.bat`) |
| `base.py` | `services/base.py` | — | Clase base `Service` + `ServiceStatus` |

Supervisor: `manager/supervisor.py` — `start_monitoring(interval)` health-check loop. Estado: `manager/state.py`.

### 5.4 AI Agent integrado (`manager/agent/`)

Fusión 2026-08-16: `app/` → `manager/agent` (sub-app FastAPI en `/agent` del mismo proceso :8900).

| Módulo | Rol |
|--------|-----|
| `main.py` | CLI Typer+Rich: `chat`, `ask`, `serve`, `status`, `tools`, `history`, `routine`, `models`, `setup`, `config`, `usage`, `perf`, `test_connection`, `select_model`, `voice`, `learnings`, `feedback` |
| `agent.py` | Orquestador: plan → ejecución tools → respuesta |
| `planner/` | Descompone solicitud en `PlanStep` (ToolRegistry + SecurityManager) |
| `tools/` | Core MCP-style: `BaseTool`, `ToolRegistry`, `ToolSchema`, `Permission` (READ/WRITE/DELETE/EXECUTE/NETWORK/SYSTEM) |
| `agents/` | 9 dominios, 82 tools nativas: `files`(18) · `windows`(18) · `developer`(14) · `knowledge`(6) · `research`(6) · `automation`(5) · `clipboard`(5) · `network`(6) · `self`(4) |
| `llm_client.py` | Cliente LLM local multi-provider (mismo `.env`) |
| `api/` | API REST montada en `/agent`: `/agent/chat`, `/agent/chat/stream` (SSE), `/agent/status`, `/agent/tools`, `/agent/history`, `/agent/agents`, `/agent/skills`, `/agent/plugins`, `/agent/feedback`, `/agent/usage`, `/agent/performance`, `/agent/memory`, `/agent/config`, `/agent/ui/theme`, `/agent/notifications`, `/agent/plan/preview` + dashboard `/agent/` |
| `web/` | Dashboard web vanilla (`dashboard.html` + `dashboard.js/css`, vendors `marked`, `purify`, `highlight`, `lenis`) |
| `skills/` | Skills SKILL.md con frontmatter YAML, triggers, versionado `SKILL_vN.md` |
| `plugins.py` | Plugins dinámicos desde `~/.ai-agent/plugins/` (`plugin.json` + `tools.py`), trust levels, hot reload |

Total: **85 tools** (82 nativas + 3 plugins media).

### 5.5 GUI del Manager (`manager/gui/`)

| Archivo | Rol |
|---------|-----|
| `gui/app.py` | App PySide6 principal |
| `gui/webview_app.py` | WebView (sin PySide6, usa pywebview/WebView2) |
| `gui/components.py` | Componentes reutilizables |
| `gui/theme.py` | Tema light/dark |
| `web/templates/dashboard.html` | Template dashboard |
| `web/static/{dashboard.js, dashboard.css}` | JS/CSS dashboard |
| `web/static/vendor/{marked, purify, highlight, lenis}.min.js` | Vendors |

> `manager.spec` excluye `PySide6` del bundle si no está instalado → usa `pywebview/WebView2` → exe ~50MB vs 200MB+.

### 5.6 Scripts Windows (`scripts/windows-agent/`)

| Script | Rol |
|--------|-----|
| `istarclaw.ps1` | Control ligero Manager local |
| `istarclaw-launcher.ps1` | TUI fallback/config v4.7.0: menú IstarClaw / OpenCode / OmniRoute / diagnóstico / DB |
| `crear-acceso-escritorio.ps1` | Acceso directo escritorio |
| `build-instalar-manager.ps1` | Build + instala Manager exe |
| `opencode/restart-opencode.ps1` | Reinicia OpenCode |

---

## 6 — Librerías de Animación & UI

> Instaladas en `package.json` raíz + vendoreadas en `portal/demos/` y `manager/web/static/vendor/`

### 6.1 Tabla de decisión (cuándo usar cada una)

| Librería | Versión | Uso recomendado | No usar para |
|----------|---------|-----------------|--------------|
| **GSAP** | 3.15 | Scroll storytelling, pinning, SplitText, Flip layout, scrub | Micro-interacciones simples (usa CSS/Motion) |
| **Lenis** | 1.3.26 | Smooth scroll global, anchors, sync con GSAP ScrollTrigger | Scroll nativo suficiente |
| **Rive** | @rive-app/canvas 2.41 | Animaciones interactivas con estados (spinners, toggles, .riv) | Ilustraciones estáticas |
| **Motion** | 13.1 | React: layout animations, AnimatePresence, gestos, springs | HTML estático (usa GSAP) |
| **Anime.js** | 4.5 | Micro-interacciones, timelines, text scramble, SVG morphing | Scroll heavy (usa GSAP) |
| **Marked** | vendoreado | Markdown → HTML en dashboard chat | — |
| **DOMPurify** | vendoreado | Sanitizar HTML de markdown | — |
| **highlight.js** | vendoreado | Syntax highlight en dashboard | — |

### 6.2 Setup por librería

**GSAP (ESM):**
```js
import gsap from "gsap";
import ScrollTrigger from "gsap/ScrollTrigger";
import SplitText from "gsap/SplitText";
gsap.registerPlugin(ScrollTrigger, SplitText);
```

**Lenis (vanilla):**
```js
import Lenis from "lenis";
const lenis = new Lenis({ autoRaf: true });
```

**Rive (canvas):**
```js
import { Rive } from "@rive-app/canvas";
new Rive({ src: "/assets/rive/vehicles.riv", canvas, autoplay: true, stateMachines: "State Machine 1" });
```

**Motion (React):**
```jsx
import { motion, AnimatePresence } from "motion";
<motion.div initial={{opacity:0}} animate={{opacity:1}} transition={{type:"spring"}} />
```

Demos de referencia: `portal/demos/gsap-demo.html`, `lenis-rive-demo.html`, `rive-demo.html`, `motion-demo.html`, `animejs-demo.html`.

---

## 7 — Infra & Deploy

### 7.1 VPS (Oracle Cloud)

| Item | Valor |
|------|-------|
| Proveedor | Oracle Cloud (aarch64) |
| OS | Ubuntu 24.04 |
| IP | `144.24.4.9` |
| SSH | `ubuntu@144.24.4.9` · key `C:\temp\vps-oblivion-openssh.key` |
| Puertos públicos | **0** (todo vía Cloudflare Tunnel) |
| Túnel | `istarclaw-vps` (remotely-managed vía API, `cloudflared-istarclaw.service`) |
| Rutas túnel | `istarcloud.uk → :6790` (portal) · `api → :6767` · `omni → :20128` · `sync → :8384` · `pterodactyl → :80` |
| Minecraft | Pterodactyl (yolks `java_25`) puerto **25566 TCP directo** (no por túnel) |
| OmniRoute VPS | Imagen prebuilt `diegosouzapw/omniroute:latest` (arm64) + redis en `/opt/omniroute` |

### 7.2 Docker (server)

**Dockerfile** — multi-stage `python:3.12-slim`:
```dockerfile
FROM python:3.12-slim AS build
COPY requirements.txt .
RUN pip install --prefix=/install -r requirements.txt
FROM python:3.12-slim
COPY --from=build /install /usr/local
COPY src/*.py ./
COPY src/panel/ ./panel/
COPY src/web/ ./web/
COPY src/enroll/ ./enroll/
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/app
EXPOSE 6767
CMD ["sh", "-c", "python -m uvicorn main:app --host 0.0.0.0 --port 6767"]
```

**docker-compose.yml** — 3 servicios misma imagen:

| Servicio | container_name | command | Volúmenes |
|----------|---------------|---------|-----------|
| `app` | `agente-app-1` | `uvicorn main:app :6767` | workspaces, logs, data, scripts, .env:ro |
| `worker` | `agente-worker-1` | `python worker.py` | workspaces, logs, data, .env:ro |
| `scheduler` | `agente-scheduler-1` | `python scheduler.py` | workspaces, logs, data, scripts, .env:ro |

Red: `agente-net` (bridge) · Puerto `127.0.0.1:6767:6767` · `restart: unless-stopped`.

```bash
docker compose build && docker compose up -d
docker compose logs -f app
```

### 7.3 Deploy

`deploy_vps.bat` (Windows) hace `scp` de `src/`, compose, Dockerfile, requirements, pytest.ini, `run.py`, `agent/scripts/*.sh` a `/opt/agent/` y ejecuta `scripts/deploy-vps.sh`.

**Gotchas:** SSH desde UniSon puede necesitar ProtonVPN (Fortinet). Si `sshd` no responde tras builds pesados = OOM thrashing → `docker builder prune -af`.

### 7.4 Config & Secrets

| Item | Detalle |
|------|---------|
| `.env` (raíz) | Fuente única: OpenRouter (2 tiers), Groq, Cerebras, Gemini, NVIDIA NIM (3 keys), Syncthing. En `.gitignore`. |
| `credentials/Conexiones.md` | Referencia credenciales (SSH mesh, VPS, Syncthing) |
| `src/config.py` | Carga `.env` desde `/opt/agent/.env` → `./.env` → `<repo>/.env` |
| `PANEL_TOKEN` | Sin él → `require_token` devuelve `"dev"` (solo dev) |
| Puerto 6767 | Solo `127.0.0.1` — no exponer público |

### 7.5 Portal deploy

```bash
scp -r portal/* ubuntu@144.24.4.9:/tmp/portal/
ssh ubuntu@144.24.4.9 "sudo mv /tmp/portal/* /var/www/portal/ && sudo systemctl reload nginx"
```

---

## 8 — Tooling & Calidad

### 8.1 `pyproject.toml` (ruff + mypy)

```toml
[tool.ruff]
target-version = "py312"
line-length = 120
src = ["src", "app", "manager", "tests"]
[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B", "BLE"]
ignore = ["E501", "B008"]
[tool.mypy]
python_version = "3.12"
disallow_untyped_defs = true  # src.* y manager.*
```

Uso: `ruff check src app manager tests` · `mypy src manager`

### 8.2 Tests

```
pytest                              # 146 tests
pytest tests/test_agent.py          # solo server
pytest tests/manager                # solo agent local
npm test / npm run test:server / test:app  # atajos package.json
```

`pytest.ini`: `pythonpath = src .` · `httpx2` evita `StarletteDeprecationWarning`.

### 8.3 Package.json raíz

```json
{
  "name": "istarclaw", "version": "2.0.0",
  "scripts": {
    "test": "pytest",
    "validate:registry": "npm --prefix registry run validate"
  },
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

### 8.4 Comandos útiles

```bash
pytest                                    # 146 tests
python run.py                             # server :6767
./run_api.ps1                             # wrapper Windows con .env
python -m manager.agent.main chat         # CLI agent
python -m manager.main                    # Manager GUI+API :8900
npm --prefix registry run validate        # valida registry
```

---

## 9 — Persistencia

| Store | Path | Engine | Schema |
|-------|------|--------|--------|
| Server DB | `DB_PATH` (`/opt/agent/data/agent.db`) | SQLite (`src/db.py`) | `conversations(id, session_id, role, content)`, `tasks(id, status, payload, result)`, `decisions(id, summary, rationale)`, `files_meta`, `summaries` |
| Agent local | `~/.ai-agent/` | JSON + JSONL | `config.json`, `memory/` (4 capas), `skills/`, `feedback.jsonl`, `routine.json`, `usage/`, `logs/`, `plugins/` |
| Portal health | `localStorage HIST_KEY=istarcloud-hist-v1` | Browser | `[{t, ok, ms}]` por servicio, MAX 48 (~24h), cap 2400 (~30d), p50 latency |

---

## 10 — Packaging (.exe)

### 10.1 Manager (`manager.spec` — PyInstaller onedir)

```
Entry:  manager/launcher.py
Output: dist/IstarClaw/  (onedir: exe + _internal — arranque instantáneo)
Datas:  manager/web, manager/agent/web, manager/agent/skills, skills/
Hidden imports: uvicorn.logging, uvicorn.loops.*, uvicorn.protocols.*, winreg
Excludes: tkinter, PySide6, matplotlib, numpy, PIL, webview, clr → pywebview/WebView2 → ~50MB vs 200MB+
Icon: manager/web/static/tray.ico
Build: pyinstaller manager.spec --noconfirm
```

### 10.2 Otros specs

| Spec | Entry | Notas |
|------|-------|-------|
| `IstarClawSetup.spec` | — | Installer |
| `IstarClawNodeAgent.spec` | `node-agent/main.py` | Node agent (console=True, upx=True) |

---

## 11 — Registry (`registry/`)

> KB de agentes free AI — Node >=18

```json
{
  "name": "istar-freeai",
  "scripts": {
    "validate": "node scripts/validation/validate-agents.js",
    "collect": "node scripts/collection/collect-sources.js"
  },
  "dependencies": { "ajv": "^8.20.0" },
  "devDependencies": { "cheerio": "^1.0.0", "node-fetch": "^3.3.2" }
}
```

Validación con `Ajv` (JSON Schema), scraping con `cheerio` + `node-fetch`. Catálogo en `registry/AGENTS.md`.

**OmniRoute** (`omniroute/`): Gateway 291 providers, RTK+Caveman, imagen `diegosouzapw/omniroute:latest` (arm64).

---

## 12 — Skills & Plugins

### 12.1 Skills (`skills/` + `manager/agent/skills/`)

| Directorio | Contenido |
|-----------|-----------|
| `skills/` (raíz) | `backup_proyectos`, `instalar_dev_env`, `limpiar_temporales`, `monitorar_espacio`, `optimizar_inicio`, `organizar_descargas`, `organizar_escritorio`, `resumen_reunion` |
| `manager/agent/skills/` | Skills del agent (SKILL.md con frontmatter YAML, triggers, versionado `SKILL_vN.md`) |

Formato `SKILL.md`:
```yaml
---
name: nombre-skill
description: "Qué hace - trigger keywords"
version: 1.0
---
# Instrucciones markdown...
```

### 12.2 Plugins (`~/.ai-agent/plugins/`)

Cargador `manager/agent/plugins.py`: `plugin.json` + `tools.py`, trust levels, hot reload → 3 tools media extra (total 85).

### 12.3 Suite (`suite/`)

Snapshot de 6 repos hermanos (239 archivos):

| Carpeta | Origen |
|---------|--------|
| `Istar-FreeAI/` | `S:/Proyectos/Istar-FreeAI` |
| `istar-code-agent/` | `S:/Proyectos/Istar-Code-Agent` |
| `istar-kilocode-setup/` | `S:/Proyectos/Istar-Kilocode-Setup` |
| `Istar-vscode-setup/` | `S:/Proyectos/Istar-VSCode-Setup` |
| `Istar-Aider-Installer/` | `S:/Proyectos/Istar-Aider-Installer` |
| `vscode-copilot-byok/` | `S:/Proyectos/VSCode-Copilot-BYOK` |

---

## 13 — Convenciones de Código (resumen)

| Área | Convención |
|------|-----------|
| Python | 3.12 · line-length 120 · strict mypy para `src.*`/`manager.*` · dataclass frozen para Settings · no retries a modelos 404 |
| PowerShell | `[CmdletBinding()]`, verbos aprobados, `$ErrorActionPreference="Stop"`, PascalCase funcs, 4 espacios, `Set-Content -Encoding UTF8` |
| JS portal | Nativo sin bundler, `use strict`, ESM donde `type: module` |
| Markdown | Tablas sobre prosa, diffs sobre archivos completos |
| Git | Conventional Commits `<type>(<scope>): <subject>` ≤72 chars, `git status` + `diff --cached` antes de commit |

---

## 14 — Directorios Clave (mapa rápido)

```
src/               Server 24/7 (FastAPI, SQLite, LLM, auth, worker, scheduler)
manager/           Manager Windows (GUI PySide6 + API :8900 + supervisor)
  agent/           AI Agent (82 tools, 9 dominios, skills, planner)
  services/        Servicios (agent/omniroute/opencode/caddy/tunnel)
  gui/             GUI nativa
  web/             Dashboard web
portal/            Landing istarcloud.uk (HTML/CSS/JS + demos)
  demos/           GSAP / Lenis / Rive / Motion / Anime.js demos
  assets/          logo.svg + icons + .riv
registry/          KB agentes free (Node validate, Ajv)
omniroute/         AI Gateway 291 providers
skills/            Skills globales
suite/             Snapshot 6 repos hermanos
scripts/           Lanzadores + mantenimiento + model-debug
agent/             Runtime server (db, logs, workspaces)
tests/             146 tests
```

---

## 15 — Checklist para replicar el stack

- [ ] Python 3.12 + `pip install -r requirements.txt`
- [ ] Node >=18 + `npm install` (gsap, lenis, @rive-app/*, motion, animejs, playwright)
- [ ] `.env` con `OPENROUTER_API_KEY` + fallbacks (`GROQ/CEREBRAS/GEMINI/NVIDIA_NIM_KEY_*`) + `PANEL_TOKEN`
- [ ] `DB_PATH` SQLite + `WORKSPACES_DIR` + `LOGS_DIR`
- [ ] Docker + `docker compose build && up -d` (si VPS)
- [ ] Cloudflare Tunnel + nginx :6790 para portal
- [ ] Caddy para `opencode.localhost → 127.0.0.1:3150`
- [ ] PyInstaller `manager.spec` para exe

---

## 16 — Referencias

| Doc | Path |
|-----|------|
| Arquitectura real | `S:\Proyectos\IstarClaw\ARCHITECTURE.md` |
| Reglas globales | `S:\Proyectos\IstarClaw\AGENTS.md` |
| Config server | `S:\Proyectos\IstarClaw\src\config.py` |
| Escalera modelos | `S:\Proyectos\IstarClaw\src\openrouter.py` |
| Cliente LLM | `S:\Proyectos\IstarClaw\src\llm.py` |
| API server | `S:\Proyectos\IstarClaw\src\main.py` |
| Manager CLI | `S:\Proyectos\IstarClaw\manager\main.py` |
| Servicios | `S:\Proyectos\IstarClaw\manager\services\*.py` |
| Portal | `S:\Proyectos\IstarClaw\portal\{index.html, styles.css, app.js}` |
| Dockerfile / Compose | `S:\Proyectos\IstarClaw\{Dockerfile, docker-compose.yml}` |
| Tooling | `S:\Proyectos\IstarClaw\pyproject.toml`, `pytest.ini` |

---

*Generado 2026-08-31 — auditoría directa del repo IstarClaw. Para formato TUI ver `ENCYCLOPEDIA_TUI.md`; para formato de código ver `Code Format Standards.md` + `.kilorules`.*
