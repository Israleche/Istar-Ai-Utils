# Herramientas — índice del stack IstarClaw

> Actualizado: 2026-08-28 · Stack verificado en `package.json` + `opencode.json` (17 MCPs)

## Stack de animación (6 libs + demos en `portal/demos/`)

| Lib | Versión | Estado | Demo | Skill |
|-----|---------|--------|------|-------|
| **Rive** | @rive-app/canvas 2.41 | ✅ instalado + assets .riv | `rive-demo.html` / `lenis-rive-demo.html` | `rive-integration` |
| **Lenis** | 1.3.26 | ✅ <5kb smooth scroll | `lenis-rive-demo.html` | `lenis-smooth-scroll` |
| **Anime.js** | 4.5.0 | ✅ ESM + UMD | `animejs-demo.html` | `animejs-integration` |
| **GSAP** | 3.15.0 (100% gratis) | ✅ core + ScrollTrigger/SplitText | `gsap-demo.html` | `gsap-integration` |
| **Motion** | 13.1.1 (hybrid WAAPI) | ✅ spring/inView/scroll | `motion-demo.html` | `motion-react-animations` |
| **KokonutUI** | registry 51 items | 📋 registrado (copy-in, sin host React) | — | `kokonutui-components` |

Regla de elección: Rive para interactivo vectorial, Lenis para smooth scroll puro, GSAP para scroll storytelling pro, Motion como default en React, Anime.js para casos ligeros, KokonutUI para componentes premium.

## Vibe coding (3 MCPs)

| MCP | URL | OAuth | Docs |
|-----|-----|-------|------|
| **Replit** | `replit-mcp.com/server/mcp` | ✅ hecho | `replit.md` |
| **Lovable** | `mcp.lovable.dev` | ⏳ pendiente | `vibe-coding-stack-2026.md` |
| **v0** | `v0.app/api/mcp` | ⏳ pendiente | `vibe-coding-stack-2026.md` |

Guía de auth: en opencode `/mcp` → seleccionar server → Authenticate (OAuth browser). Free tier alcanza para probar `list_projects`.

## Gestión (17 MCPs totales = techo tokens)

Ver `opencode.json` para lista completa. Activos clave: `monday` (90 tools, Bearer PAT), `github` (44 tools, fine-grained PAT), `chroma`, `context7`, `playwright`, `fetch`, `zread`, `zai-vision`, `web-search-prime`, `web-reader`, `cloudflare`.

> Nota token budget: 17 MCPs ≈ límite. Si se agrega uno nuevo, deshabilitar el menos usado (`cloudflare` o `zread` según sesión).

## Otros docs

| Doc | Qué |
|-----|-----|
| `vibe-coding-stack-2026.md` | Síntesis 10 builders + ranking + workflow v0→Lovable→opencode |
| `casos-reales.md` | 10+ sitios reales analizados (Rive/Lenis/Anime.js) |
| `base44.md` / `manus.md` | Evaluados, no instalados — técnicas absorbidas |


## Agentes free alternativos

| Herramienta | Qué es | Docs |
|-------------|--------|------|
| **Freebuff** | Agente coding 100% gratis (ads) - CLI/Desktop/Web/Cloud/Chat. MiniMax M3 + DeepSeek V4 Flash (6h/día) + GPT 5.6 Luna. Tier de emergencia cuando se agotan GLM Plan/Zen/NIM. No es API - agente cerrado | reebuff.md |


| **Amoeba** | IDE multiplayer anti-colisión para agentes (Claude Code/Codex hoy). Patrón absorbido: collision-avoidance protocol en IstarCode.md | moeba.md |


| **UFO²/UFO³** | Computer use open source (Microsoft, MIT, Windows nativo UIA) - alternativa gratis a Claude computer use | computer-use-open-source.md |

| **UFO2 + VPS** | Computer use open source (Microsoft) conectado a OmniRoute VPS [host] via tunel SSH. Setup completo | ufo-vps-setup.md |


| **Agent TARS / GUI agents** | Landscape 2026 de computer use open source - Agent TARS (ByteDance) como candidato browser-hibrido | gui-agents-2026.md |


| **Kiro / Kiro Crew (AWS)** | Evaluado, NO instalado (agente duplicado). Patrones absorbidos: property-based testing en test-engineer, spec-driven ya cubierto | kiro-evaluado.md |


| **Particles Sandbox Pattern** | Patron de prompt para generacion de codigo hot-path/WebGL (zero GC, math over logic, stability lock, security patterns) absorbido de Casberry | particles-sandbox-pattern.md |


| **Web Security Checklist** | 20 controles pre-launch validados contra OWASP (RLS, param queries, headers, cookies...) | web-security-checklist.md |


| **Startup Stack $21** | Stack viral validado contra guias 2026 + version Istar $0 (Supabase+pgvector reemplaza Pinecone, Cloudflare Pages comercial free) | startup-stack-2026.md |


| **Cal.com + Firecrawl** | Cal.com documentado (scheduling OSS, no integrable). Firecrawl: context API agentes + skill (MCP pendiente de API key free) | calcom-firecrawl.md |


| **Anti-Vibecode Design** | Analisis del checklist viral 30 razones vs evidencia (Rottoways/Fountain/DEV/Inithouse): que es senal real, que es ruido, que falta (SEO/accesibilidad) + 6 reglas anti-convergencia + workflow Istar | anti-vibecode-design.md |


| **Higgsfield AI** | Suite multimedia (30+ modelos imagen/video) con MCP remoto. PENDIENTE: requiere cuenta + creditos. Doc lista con activacion en 1 min | higgsfield-evaluado.md |
