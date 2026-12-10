# Computer use open source — alternativas a Claude computer_toolset

> **Verificado:** 2026-09-03 · Alternativas MIT/open source al path premium de Claude API (Docker/Xvfb)

## Comparativa

| Proyecto | Stars/Licencia | Plataforma | Cómo ve la UI | Modelos | Estado |
|----------|---------------|------------|---------------|---------|--------|
| **UFO² / UFO³** (Microsoft) | 9.6K · MIT | **Windows nativo** (+Linux/Android en UFO³) | **UIA + Win32 + WinCOM (árbol de accesibilidad) híbrido con visión** — no solo píxeles | OpenAI, Azure, **Qwen, Gemini, Claude, cualquier endpoint openai-compatible** → OpenRouter/OmniRoute/GLM sirven | UFO² **LTS estable**; UFO³ Galaxy (multi-dispositivo, DAG) activo |
| **Agent TARS / UI-TARS-desktop** (ByteDance) | open source | Desktop app + CLI + Web (mac/win/linux) | VLM sobre screenshots (modelo UI-TARS open weights o BYO) | UI-TARS-1.5/2 open weights, o modelos propios | Activo; "primera GUI agent open source que iguala/supera Claude Computer Use y Operator" |
| **Open Interpreter** (OS mode) | open source | Cross | Código + screenshots | Multi (incl. local) | Maduro |
| **Self-Operating Computer** (OthersideAI) | open source | Cross | Screenshots + PyAutoGUI | Multi (incl. local) | Simple |
| **Agent S / S2** (Simular) | open source | Cross | ACI (Agent-Computer Interface) estructurada | Multi | Research-grade fuerte |
| Claude computer_toolset | cerrado (API pagada) | Docker Linux sandbox | Screenshots | Solo Claude | Referencia premium |

## Recomendación para Istar: **UFO²**

Por qué gana para este setup:
1. **Windows nativo** (tu OS) sin Docker ni Xvfb.
2. **Árbol UIA > píxeles**: lee la jerarquía de controles de Windows (nombres, tipos, estados) — más confiable que OCR sobre screenshots para clicks precisos. La visión se usa de apoyo (hybrid detection).
3. **Hybrid GUI + API**: cuando hay path sin GUI, lo usa directo (misma jerarquía que nuestra skill computer-use).
4. **Speculative multi-action**: batch de acciones predichas → 51% menos llamadas LLM (misma idea que los batch actions de Claude).
5. **Compatible con modelos free**: API_TYPE openai-compatible → apuntar a OmniRoute (`127.0.0.1:20128/v1`) o OpenRouter y usar GLM/Nemotron gratis.
6. MIT, LTS, de Microsoft Research (paper arXiv 2504.14603).

## Instalación UFO² (cuando se quiera activar)

```bash
git clone https://github.com/microsoft/UFO
cd UFO
pip install -r requirements.txt
copy config\ufo\agents.yaml.template config\ufo\agents.yaml
# Editar agents.yaml: API_TYPE "openai", API_BASE "http://127.0.0.1:20128/v1" (OmniRoute)
#   API_KEY {OMNIROUTE_API_KEY}, API_MODEL "nvidia/nemotron-3-ultra-550b-a55b" (visión incluida)
python -m ufo --task "abre la calculadora y suma 2+3"
```

## Relación con las herramientas ya integradas

| Capa | Herramienta | Cuándo |
|------|-------------|--------|
| Web | playwright MCP (istarauto) | Tareas de browser |
| Desktop nativo — preciso | **UFO²** (UIA tree) | Apps Win32/Electron con controles accesibles |
| Desktop nativo — screenshots | skill `computer-use` (pwsh+zai-vision) | Apps sin árbol UIA (canvas, juegos, remotos) |
| Premium sandbox | Claude computer_toolset | Máxima precisión, entorno aislado, pago |
