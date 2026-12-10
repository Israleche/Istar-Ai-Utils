---
name: mcp-curator
description: 'Discover, evaluate and configure the best MCP servers for autonomous coding. Maintains a curated registry of 50+ servers by category, with health checks, ratings and automatic installation.'
---

# MCP Curator

Skill para descubrir, evaluar y gestionar MCP (Model Context Protocol) servers que potencian el coding autónomo.

## Registry Curado por Categoría

### 🏆 CODING AGENTS (Top 10)
| Server | Descripción | Calidad | Mantenimiento | Instalación |
|--------|-------------|---------|---------------|-------------|
| `reposkein` | GraphRAG determinístico, git-native, zero-infra | A | A | `uvx mcp-reposkein` |
| `orangepro` | Genera tests de integración que corren | A | A | `npx -y @orangepro/mcp` |
| `argent` | iOS Simulators / Android Emulators | A | A | `uvx argent-mcp` |
| `bernstein` | Orquesta multi-agent declarativo | A | A | `uvx bernstein` |
| `repowise` | 5 capas inteligencia: deps, git, docs, ADRs, health | A | A | `uvx repowise` |
| `patchwarden` | Plan-and-execute seguro con allow-list | A | A | `uvx patchwarden` |
| `autoevolve` | Optimización evolutiva de código | A | B | `uvx autoevolve` |
| `ai-loop-library` | 63+ bounded work loops verificables | A | A | `uvx ailooplibrary` |
| `covalent-bond` | Pair programming P2P encriptado | A | B | `uvx covalent-bond` |
| `modelbound` | Valida/lint skills cross-IDE | A | C | `uvx modelbound` |

### 🔍 CODE ANALYSIS (Top 10)
| Server | Descripción | Calidad | Instalación |
|--------|-------------|---------|-------------|
| `zeropath` | SAST, secrets, patches via natural language | B | `npx -y @zeropath/mcp` |
| `reflex` | Instant code-aware local search | A | `npx -y @reflex-search/mcp` |
| `argot` | Guardrails: checks agent code vs repo patterns | A | `uvx argot` |
| `cocoindex-code` | AST-based embedded code search | A | `uvx cocoindex-code` |
| `mcp-reposkein` | GraphRAG determinístico (ver arriba) | A | `uvx mcp-reposkein` |
| `shareworker/code-review` | Code review determinístico sin LLM | A | `npx -y @shareworker/code-review-mcp` |
| `qwed-mcp` | Verificación simbólica (SymPy, Z3) | B | `uvx qwed-mcp` |
| `chromia-lsp` | LSP para Rell (hover, completions, diagnostics) | B | `uvx chromia-lsp-mcp` |
| `phpcodearcheology` | PHP static analysis 60+ métricas | A | `uvx phpcodearcheology` |
| `evm-agent-toolkit` | Smart contract dev: security, gas, simulation | A | `uvx evm-agent-toolkit` |

### 🧠 KNOWLEDGE & MEMORY (Top 10)
| Server | Descripción | Calidad | Instalación |
|--------|-------------|---------|-------------|
| `docmancer` | Unifica memoria Claude/Codex/Cursor en Markdown tree | A | `uvx docmancer` |
| `lore` | Hybrid recall (vector + full-text + KG), bi-temporal | B | `uvx lore-mcp` |
| `seamless` | Shared memory local-first, Go binary, markdown files | A | `uvx seamless` |
| `amber` | Persistent memory, hybrid search, auto-topics | A | `uvx amber` |
| `mem0` | Cloud persistent memory for coding preferences | A | `uvx mem0-mcp` |
| `rmbr` | Embedded memory + retrieval, multi-agent access | A | `uvx rmbr` |
| `june-mcp` | Knowledge graph for agent memory | C | `uvx june-mcp` |
| `graphite-mcp` | Financial knowledge graph | A | `uvx graphite-mcp` |
| `logicmem` | Persistent memory + reasoning + audit trail | B | `uvx logicmem` |
| `a2cr` | Agent handoffs con encrypted checkpoints | B | `uvx a2cr` |

### 📚 RAG SYSTEMS (Top 10)
| Server | Descripción | Calidad | Instalación |
|--------|-------------|---------|-------------|
| `needle` | Document management + Claude-powered search | D | `uvx needle-mcp` |
| `enconvert` | File convert, web render, RAG chunks, monitoring | A | `uvx enconvert` |
| `mcp-reposkein` | GraphRAG sobre repo (ver Code Analysis) | A | `uvx mcp-reposkein` |
| `codebase-agent` | Lightweight RAG pipeline, reduce tokens | A | `uvx codebase-agent-mcp` |
| `chroma-mcp` | Chroma embedding database | D | `uvx chroma-mcp` |
| `kagi-mcp` | Real-time web search via Kagi | B | `uvx kagimcp` |
| `redis-mcp` | Natural language Redis management | A | `uvx mcp-redis` |
| `keenable-mcp` | Web search + page retrieval | B | `uvx keenable-mcp` |
| `sec-filings` | SEC EDGAR filings for equity research | A | `uvx sec-filings-mcp` |
| `byteask` | Source-grounded evidence for embedded dev | B | `uvx byteask` |

### 🤖 AUTONOMOUS AGENTS (Top 5)
| Server | Descripción | Calidad | Instalación |
|--------|-------------|---------|-------------|
| `martin-loop` | Runtime governance: spend caps, safety gates | A | `uvx martin-loop` |
| `autoevolve` | Evolutionary optimization (ver Coding Agents) | A | `uvx autoevolve` |
| `ai-loop-library` | 63+ bounded loops (ver Coding Agents) | A | `uvx ailooplibrary` |
| `ejentum-mcp` | 4 cognitive harnesses: reasoning, code, anti-deception, memory | C | `uvx ejentum-mcp` |
| `ozbridge` | Bridge Warp Oz to any IDE/MCP client | A | `uvx ozbridge` |

## Health Check Matrix

```bash
# Verificar servidor MCP
mcp_health_check() {
    local server=$1
    local transport=${2:-stdio}
    
    case $transport in
        stdio)
            timeout 10 npx -y $server --help 2>&1 | head -5
            ;;
        http)
            curl -s -o /dev/null -w "%{http_code}" $server/health
            ;;
        sse)
            curl -s -N -H "Accept: text/event-stream" $server/sse | head -3
            ;;
    esac
}
```

## Auto-Instalación por Perfil

### Perfil: "coding-autonomo" (Recomendado)
```bash
# Core memory + code analysis
uvx docmancer
uvx mcp-reposkein
uvx orangepro
uvx argot
uvx reflex

# Autonomous workflows
uvx martin-loop
uvx patchwarden
uvx ai-loop-library

# RAG + Search
uvx enconvert
uvx kagi-mcp
```

### Perfil: "full-stack" (Todo)
```bash
# Agregar a coding-autonomo:
uvx argent           # Mobile
uvx bernstein        # Multi-agent
uvx repowise         # Deep analysis
uvx zeropath         # Security
uvx cocoindex-code   # AST search
uvx lore             # Advanced memory
uvx seamless         # Shared memory
uvx autoevolve       # Evolution
uvx covalent-bond    # Pair programming
```

## Configuración en OmniRoute/opencode

```json
{
  "mcpServers": {
    "docmancer": { "command": "uvx", "args": ["docmancer"] },
    "reposkein": { "command": "uvx", "args": ["mcp-reposkein"] },
    "orangepro": { "command": "npx", "args": ["-y", "@orangepro/mcp"] },
    "argot": { "command": "uvx", "args": ["argot"] },
    "reflex": { "command": "npx", "args": ["-y", "@reflex-search/mcp"] },
    "martin-loop": { "command": "uvx", "args": ["martin-loop"] },
    "patchwarden": { "command": "uvx", "args": ["patchwarden"] },
    "ai-loop-library": { "command": "uvx", "args": ["ailooplibrary"] },
    "enconvert": { "command": "uvx", "args": ["enconvert"] },
    "kagi-mcp": { "command": "uvx", "args": ["kagimcp"] }
  }
}
```

## Comandos Disponibles

- `mcp:discover <category>` - Listar top servers por categoría
- `mcp:install <server>` - Instalar y configurar server
- `mcp:install-profile <profile>` - Instalar perfil completo
- `mcp:health-check` - Verificar todos los servers instalados
- `mcp:update-registry` - Actualizar registry desde Glama/GitHub
- `mcp:show-config` - Mostrar configuración MCP actual
- `mcp:recommend <task>` - Recomendar servers para tarea específica
