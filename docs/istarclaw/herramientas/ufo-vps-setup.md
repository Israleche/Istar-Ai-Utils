# UFO² + OmniRoute VPS — setup Istar

> **Estado:** instalado y configurado · **Verificado:** 2026-09-03
> Repo: `S:\Proyectos\UFO` (clone de `github.com/microsoft/UFO`, depth 1)
> Venv: `S:\Proyectos\UFO\.venv` (Python 3.11 via `uv` — el repo soporta 3.10/3.11)

## Arquitectura

```
UFO² (esta PC: S:\Proyectos\UFO, .venv py3.11)
  └─ API_BASE → http://[ip]:20129/v1/chat/completions
       └─ túnel SSH (auto-reconnect) → VPS [host] [ip]:20128
            └─ OmniRoute (docker, v16.2) → rutas auto/*, aug/*, oc/*, ddgw/*, tllm/*
```

- **Puerto directo 20128 bloqueado por el firewall de Oracle** (correcto): solo se accede vía SSH.
- **Túnel persistente**: script `~/.config/opencode/scripts/omniroute-vps-tunnel.ps1` (loop con reconexión) + `.cmd` en carpeta Startup (arranca al loguearte). Verificado 200 OK.

## Config (`config/ufo/agents.yaml`)

Generado desde `agents.yaml.template` con:
- `API_BASE: "http://[ip]:20129/v1/chat/completions"` (4 secciones: HOST, APP, BACKUP, EVALUATION)
- `API_MODEL: "auto/best-vision"`
- `API_KEY: "omniroute-vps"` (el gateway VPS no exige auth real; si algún día la exige, conseguir la key del OmniRoute)
- `stream: false` → el VPS devuelve `chat.completion` JSON (sin esto devuelve SSE y clientes no-stream rompen)

## Modelos probados en el VPS (2026-09-03)

| Ruta | Resultado |
|------|-----------|
| texto → `auto/best-vision` | OK 200, rutea a `big-pickle` |
| imagen → `auto/best-vision` | Vacío (ruteó a mimo-v2.5-free, sin visión real) |
| imagen → `auto/vision`, `auto/claude-sonnet` | **429** (cuota free tier agotada — transitorio) |
| imagen → `aug/glm-5.2` | 502 (ruta caída ese día) |
| Catálogo total | **115 modelos** (auto/*, aug/*, oc/*, ddgw/*, tllm/*) — ver `docs/model-inventory.md` |

**Implicación**: UFO² corre cuando haya cuota en alguna ruta con visión (`auto/vision`, `aug/sonnet-*`, `aug/opus-*`, o el alias según estado). Las 429 son el comportamiento esperado de free tiers — por eso la escalera paralela (computer-use screenshots, Freebuff, Claude CLI) existe.

## Correr UFO²

```powershell
Set-Location S:\Proyectos\UFO
.venv\Scripts\python.exe -m ufo --task "abre la calculadora y suma 2+3"
```

⚠️ **UFO mueve el mouse y el teclado reales** — corré las primeras tareas con algo inofensivo y la pantalla visible. No corre tareas en segundo plano por diseño (controla tu sesión).

## Cambio rápido de modelo/ruta

Si una ruta está en 429/502, editar `config/ufo/agents.yaml` → `API_MODEL` (HOST y APP) a otra candidata con visión del catálogo, o apuntar `API_BASE` al gateway local (`http://[ip]:20128/v1/chat/completions`, modelos NIM: `nvidia/nemotron-nano-12b-v2-vl`) cuando el gateway local esté corriendo.

## Dependencias extra instaladas en el venv

`setuptools` (fix del error pkg_resources del install), `colorama` (faltante real del requirements), `pyyaml` (para validar configs).
