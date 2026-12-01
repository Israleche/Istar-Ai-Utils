# Computer use / GUI agents open source — alternativas y complementos a UFO

> **Verificado:** 2026-09-04 · Complementa `computer-use-open-source.md` y `ufo-vps-setup.md`

## El ganador complementario: Agent TARS / UI-TARS-desktop (ByteDance)

**38.8K ⭐ · Apache 2.0 · Windows/Mac/Linux**

| Proyecto | Qué es | Encaje con Istar |
|----------|--------|------------------|
| **Agent TARS** (CLI + Web UI) | Agente multimodal general: GUI agent + vision + **nativo en MCP** (su kernel ES MCP). Hybrid browser agent (GUI/DOM/híbrido) | CLI headless (`npx @agent-tars/cli@latest`) → candidatos a skill cross-agent como claude-code/opencode-cli |
| **UI-TARS-desktop** | App de escritorio, GUI agent nativo local con modelo UI-TARS (open weights) o Seed-1.5/1.6-VL | App separada (no se integra a OpenCode); alternativa stand-alone cuando UFO no cubre |

Por qué vale la pena: **complementa a UFO en lo débil** — UFO es fuerte en apps nativas Windows con árbol UIA pero débil en browser/web; Agent TARS tiene **hybrid browser agent** (visual grounding + DOM + híbrido). MCP nativo = se puede montar como servidor más en opencode.json igual que ufo-computer.

## Landscape completo 2026 (cuándo usar cada uno)

| Herramienta | Tipo | Fortaleza | ¿Vale para Istar? |
|-------------|------|-----------|-------------------|
| **UFO²/UFO³** (Microsoft) | MCP + agente Windows | Apps nativas Windows vía UIA/WinCOM, híbrido GUI+API, 51% menos LLM calls | ✅ Ya integrado |
| **Agent TARS** (ByteDance) | CLI/MCP multimodal | **Browser híbrido** (GUI+DOM), MCP nativo, headless CLI | ⭐ Sí — cubre browser que UFO no |
| **UI-TARS-desktop** | App stand-alone | Modelo UI-TARS open weights, totalmente local | App aparte, sin integración agéntica |
| **Browser Use** | Librería Python | Browser puro (DOM), el estándar | Ya cubierto por playwright MCP |
| **Skyvern** | SaaS+OSS | Workflows browser en cloud | No (cubierto) |
| **Self-Operating Computer** | Framework | Multi-modelo screenshots+PyAutoGUI | Débil vs UFO/TARS |
| **Agent S3** (Simular) | Research | GUI agent genérico | Research-grade |
| **OpenAdapt** | Desktop RAG | Grabación-replay de desktop | Nicho RPA |
| **UI-TARS-1.5/2 (modelos)** | Open weights VLM | El modelo, no el agente | Opción si se quiere local |

## Estrategia recomendada (sin instalar nada nuevo hoy)

```
Web (browser real)        → playwright MCP (DOM, rápido)      ← ya integrado
Desktop nativo (UIA)      → ufo-computer MCP (UFO)            ← ya integrado
Browser complejo (visual/ → Agent TARS CLI como skill         ← candidato
  anti-bot, hybrid GUI+DOM)                                   cross-agent
Todo lo demás (canvas,    → skill computer-use (pwsh+         ← ya verificado
  juegos, remoto)           zai-vision)
```

## Instalación futura de Agent TARS (si se decide)

```bash
npm install -g @agent-tars/cli@latest   # requiere Node >= 22
agent-tars --provider openrouter --model <vision-model-free> --apiKey <key>
```

Soporta OpenRouter (tenemos key Tier1) y MCP servers — puede montar los mismos MCPs de opencode. Integración candidata: skill `tars-cli` siguiendo el patrón claude-code/opencode-cli, o MCP server headless.


> **UPDATE 2026-09-05:** Agent TARS se instalo y luego se DESINSTALO. Su "MCP nativo" es TARS consumiendo MCPs para si mismo - no expone tools a OpenCode. Regla: solo herramientas que mejoren OpenCode directamente. Reconsiderar solo si browser visual/anti-bot queda corto (instalar con --ignore-scripts + skill tars-cli patron cross-agent).
