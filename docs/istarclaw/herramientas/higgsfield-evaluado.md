# Higgsfield AI — generación multimedia para agentes (ACTIVO desde 2026-09-04)

> **Verificado:** 2026-09-04 · higgsfield.ai + /es/mcp · 30+ modelos (Sora 2, Kling 3.0, Veo 3.1, Seedance 2.5, Nano Banana Pro, Flux, GPT Image 2, Soul)

## Qué es

Suite creativa con IA famosa: imágenes hasta 4K, videos hasta 15s cinematográficos, personajes consistentes (Soul training), Genjutsu (motion transfer), 3D Jutsu (prompt→mundo 3D), upscale 4K, face swap. 4.5M generaciones/día.

## Integración con agentes (MCP remoto)

- **URL:** `https://mcp.higgsfield.ai/mcp` (Streamable HTTP)
- **Auth:** login con cuenta Higgsfield (OAuth en el cliente, **sin API key**)
- **Costo:** consume créditos de tu plan Higgsfield (los del plan actual sirven vía agente)
- **Compatibles:** Claude, Claude Code, OpenClaw, Hermes, NemoClaw, cualquier cliente MCP
- **Skills listas:** ad-multiplier, editorial-motion-graphics, UGC, website-building, stickman, faceless, product-review

## Por qué vale para Istar (cuando haya cuenta)

Generación de **assets reales para proyectos**: OG images, mockups de producto, hero videos, avatares consistentes, motion graphics — desde el agente, sin salir del flujo. Complementa Spline (3D interactivo) con 2D/video generativo.

## Activación (1 minuto, cuando el usuario tenga cuenta)

```json
"higgsfield": {
  "type": "remote",
  "url": "https://mcp.higgsfield.ai/mcp",
  "enabled": true,
  "oauth": {}
}
```

Luego `opencode mcp auth higgsfield` (flujo OAuth en browser) o login desde la sesión. Verificar con `opencode mcp list` → `✓ higgsfield connected`.


## UPDATE 2026-09-04: MCP ACTIVO ✅

- Agregado a `opencode.json` como MCP remoto `higgsfield` (OAuth, sin API key)
- Auth completada via `opencode mcp auth higgsfield` (Clerk OAuth en browser)
- **101 tools verificadas en vivo**: generate_image/video/audio (_batch), upscale_image/video, generate_3d, motion_control, animation_actions, outpaint, remove_background, reframe, dubbing, voice_change, create_voice, shorts_studio_*, marketing_studio_v2_*, tiktok_*, scene_builder_3d_* (Python scene scripting!), sandbox_exec, apps_*, create_website/deploy_website, video_analysis_*, virality_predictor, models_explore, balance, jobs_wait
- Reiniciar OpenCode → tools `higgsfield_*` nativas
