# Freebuff — agente de coding 100% gratis (financiado por ads)

> **Fuente:** freebuff.com · ex-Codebuff (`github.com/CodebuffAI/codebuff`) · 368K+ devs
> **Verificado:** 2026-09-03

## Qué es

Suite de herramientas de coding con IA **100% gratuita**, financiada con anuncios de texto (no suscripción, no API key, no tarjeta). Posicionamiento directo como alternativa $0 a OpenCode ($120/yr), Cursor ($720), Claude Code ($1,200) y Devin ($2,400).

## Productos

| Producto | Qué es | Equivalente de pago al que reemplaza |
|----------|--------|--------------------------------------|
| **CLI** | `npm install -g freebuff` → corre en el terminal del proyecto | OpenCode, Codex, Claude Code |
| **Desktop** | App (macOS/Windows/Linux) que corre **agentes en paralelo, cada uno en su propio workspace** | Cursor, OpenCode desktop |
| **Web** | Builder de apps por prompt con hosting agéntico gestionado (URL propia) | Lovable, Bolt.new, Base44, Replit |
| **Cloud** | IDE cloud con sandbox real sobre cualquier repo de GitHub (editor + terminal + preview) | Devin, Factory, Cursor Cloud |
| **Chat** | Chat con research profundo | Perplexity, ChatGPT Plus |

## Modelos free que expone

- **MiniMax M3** (el default del CLI)
- **DeepSeek V4 Flash** — 6 horas free *por día* (desde ago 2026)
- **GPT 5.6 Luna** — 100% free (jul 2026)

⚠️ **No es un proveedor de API**: no se puede enchufar a OmniRoute ni usar como fallback programático. Es un agente cerrado (harness propio), útil como herramienta interactiva, no como backend.

## Por qué importa para IstarClaw

### 1. Tier de emergencia cuando TODO lo free se agota
Nuestra escalera es GLM Plan → Zen free → NIM/OmniRoute. Si un día están todas agotadas/rotas, Freebuff CLI es un **quinto entorno independiente** (infra distinta, modelos distintos) para seguir trabajando gratis. Ver `docs/model-inventory.md`.

### 2. Patrón: agentes paralelos en workspaces aislados
El feature estrella de Freebuff Desktop (N agentes en paralelo, cada uno en su workspace) replica el patrón **git worktrees** que ya documentamos para OpenCode/Claude Code. Confirmación externa de que el patrón es el estándar 2026 para paralelizar coding. En OpenCode: worktree por agente + subagentes para investigación (ver `docs/opencode/`).

### 3. Comparativa de mercado (para `registry/` y decisiones)
La tabla de precios de su landing es un snapshot útil del costo real del mercado de agentes en 2026: de $120/yr (OpenCode BYOK) a $2,400/yr (Devin). Útil cuando se evalúe si conviene pagar algo.

## Cautelas

- **Financiado por ads**: el modelo de negocio implica datos de uso; leer la privacy policy antes de pasarle código propietario sensible (misma cautela que Zen free).
- **Limited mode**: existe un modo limitado no documentado en detalle — esperar rate limits por país/hora.
- **Modelos compartidos con nuestro stack**: MiniMax M3 ya está en nuestro provider NIM; DeepSeek V4 en Zen. Freebuff no aporta modelos nuevos, aporta **otra puerta gratuita** a los mismos.

## Cuándo usarlo

- Probar ideas sin gastar cuota del GLM Plan ni de los free tiers.
- Trabajo paralelo multi-workspace cuando OpenCode no esté disponible.
- Referencia de arquitectura multi-producto (un core → CLI/Desktop/Web/Cloud/Chat) para `istarclaw-app-arquitectura.md`.
