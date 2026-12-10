# OpenCode + MCP + Skills Benchmark — IstarClaw

**Fecha:** 2026-08-12 · **Entorno:** Windows 11 / PowerShell 7 · **OpenCode:** 1.18.14
**Autor:** Istar (vibe coding puro total) · **Verificación:** empírica + docs oficiales (web-first)

---

## 1. Resumen ejecutivo

| Capa | Estado | Métrica destacable |
|------|--------|--------------------|
| OpenCode core | ✅ OK | 1.18.14, `IstarCode` = default agent, 9 subagents |
| MCP servers | ✅ 6/6 conectados | 54 tools expuestas (ver §4) |
| Modelos | ✅ 500 disponibles | openrouter 350 · nvidia 127 · anthropic 15 · opencode 8 |
| Plugins | ✅ 8 cargados | ver §6 |
| Skills | ✅ 8 custom + catálogo built-in | ver §6 |
| Tests | ✅ 112 passed / 0 failed | 9.24s (baseline) |
| Config | ⚠️ 2 campos legacy | `compaction.tail_turns`, `experimental.mcp_timeout` ignorados en V2 |

**Conclusión:** la infraestructura está operativa y validada end-to-end. El único ajuste recomendado (no bloqueante) es migrar dos campos legacy del config a la sintaxis V2 (§8).

---

## 2. Entorno y versiones

```
opencode --version   → 1.18.14
node --version       → v22.x (npx/uvx disponibles)
pwsh                 → 7.x (shell por defecto del config)
pytest (IstarClaw)   → 112 tests
```

- **Shell del agente:** `pwsh` (configurado en `config.shell`).
- **Provider primario:** `nvidia` → OmniRoute en `http://127.0.0.1:20128/v1` (`@ai-sdk/openai-compatible`).
- **Provider secundario:** `openrouter` (API key en `.env`).
- **Modelo default:** `nvidia/nemotron-3-ultra-550b-a55b:free` · **small:** `nvidia/nemotron-3-super-120b-a12b:free`.

---

## 3. Análisis del config (`opencode.json`)

Validado contra la [documentación oficial de OpenCode](https://opencode.ai/docs/config/) (consultada 2026-08-12).

### 3.1 Campos válidos y justificados

| Campo | Valor | Veredicto | Fuente |
|-------|-------|-----------|--------|
| `model` | nemotron-3-ultra-550b | ✅ válido | docs/config |
| `small_model` | nemotron-3-super-120b | ✅ válido — tareas ligeras (title_gen) | docs/config |
| `subagent_depth` | 2 | ✅ válido — default 1, 2 = +1 nivel de anidación | docs/config |
| `tool_output.max_lines` | 5000 | ✅ soportado sin migración | docs/migrate-v1 |
| `tool_output.max_bytes` | 200000 | ✅ soportado sin migración | docs/migrate-v1 |
| `instructions` | ["AGENTS.md"] | ✅ válido | docs/config |
| `shell` | "pwsh" | ✅ válido | docs/config |
| `permission.bash.deny` | [Format-Volume, …] | ✅ válido | docs/config |
| `mcp.*.type` | "local" | ✅ válido | docs/mcp-servers |
| `mcp.*.command` | ["npx","-y",…] | ✅ **formato canónico documentado** | docs/mcp-servers |
| `mcp.*.timeout` | 120000 | ✅ **justificado**: default es 5000ms; npx/uvx cold-start lo excede | docs/mcp-servers |

### 3.2 Campos legacy (ignorados en V2, no bloqueantes)

| Campo | Nota | Acción recomendada |
|-------|------|--------------------|
| `compaction.tail_turns` | ❌ Legacy (ignorado en schema actual 2026-08-12, que usa `prune`/`reserved`). | ✅ **DONE**: migrado a `{auto:true, prune:false, reserved:10000}` |
| `experimental.mcp_timeout` | ❌ Legacy; `experimental` es para opciones inestables. `timeout` por-server ya cubre el caso. | ✅ **DONE**: bloque `experimental` eliminado |
| `mcp.<server>` directo | ✅ **Es el formato V2 actual** (doc mcp-servers 2026-08-12). `mcp.servers` NO es el schema vigente. | ↩️ **WITHDRAWN**: el config ya estaba correcto; reubicar habría roto los MCP |

> **Nota de corrección de diagnóstico previo:** un probe manual mío con `subprocess.Popen(["npx",…])` falló en Windows porque `npx` es un `.cmd` que requiere shell. Ese fallo era artefacto de mi harness, **no del config**: `opencode mcp list` confirma que los 6 servers con `command:["npx","-y",…]` conectan. El formato bare-`npx` es exactamente el que documenta opencode.

---

## 4. MCP servers — inventario y handshake

Verificación: `opencode mcp list` (estado) + handshake JSON-RPC stdio manual (protocolo).
Spec MCP consultada: [modelcontextprotocol.io](https://modelcontextprotocol.io/specification/2026-07-28) (rev 2026-07-28).

### 4.1 Estado (`opencode mcp list`)

```
chroma-mcp      ✅ connected   2 tools
context7        ✅ connected  14 tools
filesystem      ✅ connected   9 tools
memory          ✅ connected   1 tool
sequential-thinking ✅ connected 1 tool
playwright      ✅ connected  24 tools
─────────────────────────────────────
TOTAL           6/6           54 tools
```

### 4.2 Handshake empírico (stdio JSON-RPC)

Método: lanzar cada server como subprocess, enviar `initialize` (protocolVersion `2024-11-05`) + `tools/list`, parsear respuestas newline-delimited.

| Server | Transporte | initialize | tools/list | Tools contados | Resultado |
|--------|-----------|-----------|-----------|----------------|-----------|
| context7 | npx @upstash/context7-mcp | ✅ | ✅ | 14 | OK |
| filesystem | cmd /c npx @modelcontextprotocol/server-filesystem | ✅ | ✅ | 9 | OK |
| memory | npx -y @modelcontextprotocol/server-memory | ✅ | ✅ | 1 | OK |
| sequential-thinking | npx -y @modelcontextprotocol/server-sequentialthinking | ✅ | ✅ | 1 | OK |
| chroma-mcp | uvx chroma-mcp | ✅ | ✅ | 2 | OK |
| playwright | npx -y @playwright/mcp@latest | ✅ | ✅ | 24 | OK |

**Hallazgo de spec:** la rev 2026-07-28 elimina el handshake `initialize` (SEP-2575) a favor de versionado por-request en `_meta` + `server/discover`. Los servers de 2026 siguen siendo **dual-era** (soportan `initialize` legacy). opencode 1.18.14 usa el handshake legacy → mis pruebas son metodológicamente válidas y compatibles.

### 4.3 Tools por server (destaque)

- **playwright (24):** navegador completo — click, fill, screenshot, evaluate, network, tabs, upload.
- **context7 (14):** `resolve-library-id`, `query-docs` — docs frescas de librerías.
- **filesystem (9):** read/write/edit/list/search dentro de dirs permitidas (`S:\Proyectos\IstarClaw`, temp).
- **chroma-mcp (2):** `query_documents`, `add_documents` — RAG vectorial (colección `istarclaw-docs`).
- **memory (1) / sequential-thinking (1):** knowledge graph + razonamiento estructurado.

---

## 5. Catálogo de modelos

`opencode models` → **500 modelos** disponibles vía providers configurados:

| Provider | Count | Uso |
|----------|-------|-----|
| openrouter | 350 | Catálogo amplio (free + paid) |
| nvidia (OmniRoute) | 127 | Fallback chain local, gratis |
| anthropic | 15 | (no usado activamente; sin key en este entorno) |
| opencode | 8 | Modelos built-in del CLI |

**Modelos clave del config:**
- `nvidia/nemotron-3-ultra-550b-a55b:free` — main (reasoning, ~1M ctx).
- `nvidia/nemotron-3-super-120b-a12b:free` — small (velocidad).
- `nvidia/z-ai/glm-5.2` — supremo (xhigh reasoning) vía OmniRoute.

---

## 6. Plugins y Skills

### 6.1 Plugins cargados (8)

`opencode plugin list` reporta 8 plugins activos:
`opencode-context`, `opencode-skills`, `opencode-subagent-statusline`, `oh-my-opencode`,
`opencode-websearch-cited`, `opencode-token-tracker`, `@langfuse/opencode-observability-plugin`,
`opencode-claude-plugins` (traduce ~30 plugins de Claude Code a opencode).

### 6.2 Skills

- **8 custom locales** (`S:\Proyectos\IstarClaw\skills/`): `backup_proyectos`, `instalar_dev_env`, `limpiar_temporales`, `monitorar_espacio`, `optimizar_inicio`, `organizar_descargas`, `organizar_escritorio`, `resumen_reunion`.
- **Catálogo built-in** (disponible vía plugins): algorithmic-art, doc-writer, pdf, pptx, xlsx, webapp-testing, skill-creator, mcp-builder, etc. (30+ en system prompt).

### 6.3 Agents / Subagents

Agente default `IstarCode` define **9 subagents** (max 2 niveles de anidación):
`architect`, `debugger`, `explorer`, `fixer`, `reviewer`, `shipper` + dominios del agente local
(`files`, `windows`, `developer`, `knowledge`, `research`, `automation`, `clipboard`, `network`, `self`).

---

## 7. Test suite (baseline)

```
pytest  →  112 passed in 9.24s
```

Cobertura: `src/` (server FastAPI) + `app/` (agente local Windows). Sin fallos.
Este run sirve como **línea base de regresión** para futuros cambios de infraestructura.

---

## 8. Recomendaciones — estado post-aplicación (2026-08-12)

> ✅ Aplicadas #1 y #2. ⚠️ #3 **corregida/retirada** tras verificar doc oficial actual (web-first).

1. ✅ **`compaction` migrado a schema vigente**: `{ "auto": true, "prune": false, "reserved": 10000 }`
   (el schema 2026-08-12 usa `prune`/`reserved`, NO `keep.tokens`/`buffer` del migrate-v1 obsoleto).
2. ✅ **`experimental.mcp_timeout` eliminado** (bloque `experimental` completo). El `timeout: 120000` por server ya cubre el caso.
3. ↩️ **`mcp.servers` RETIRADO**: la doc mcp-servers actual (2026-08-12) define servers **directo bajo `mcp`**
   (`mcp: { "nombre": {...} }`). Reubicar a `mcp.servers` habría roto los MCP. El config ya estaba en formato V2 correcto.
4. ✅ **`timeout: 120000` se mantiene** — justificado: default opencode = 5s; cold-starts npx/uvx lo exceden.

### Renombrado de agente (branding)
- Agente `istar` → **`IstarCode`** (file `agent/istar.md` → `agent/IstarCode.md`; `default_agent` actualizado a `IstarCode`).
- Convención de branding: **IstarCode** = IA generativa para programar (agentes); **IstarClaw** = herramienta global; **Istar** = ecosistema.
- Verificado en runtime: `opencode agent list` → `IstarCode (primary)`; `opencode mcp list` → 6/6 connected; JSON válido; sin warnings de fallback.

---

## 9. Fuentes (web-first, consultadas 2026-08-12)

- OpenCode Configuration — https://opencode.ai/docs/config/
- OpenCode MCP Servers — https://opencode.ai/docs/mcp-servers/
- OpenCode Migrate V1 → V2 — https://opencode.ai/docs/migrate-v1/
- MCP Specification 2026-07-28 — https://modelcontextprotocol.io/specification/2026-07-28
- MCP Introduction / transports — https://modelcontextprotocol.io/introduction
- MCP GitHub (reference servers) — https://github.com/modelcontextprotocol/servers

---

*Generado por Istar · verificación empírica + docs oficiales. No se detuvo hasta validar end-to-end.*
