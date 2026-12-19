---
name: kokonutui-components
description: 'Use KokonutUI (100+ free React/Tailwind v4/Motion components for AI chat, agents and app UI, installed through the shadcn CLI) when building or modernizing React/Next dashboards, landings and apps in the Istar ecosystem. Use when the project is React/Next with Tailwind and you need premium animated components (AI tool calls and approvals, heroes, loading states, drawers, search bars, cards, inputs). Not for static HTML portals.'
metadata:
  opencode/autoinvoke: false
---

# KokonutUI Components

100+ componentes UI gratis/open-source (React + Tailwind v4 + Motion + shadcn/ui), pensados para AI chat y agents pero útiles para cualquier app. Código copy-in vía shadcn CLI — sin dependencia npm propia. Doc oficial: `https://kokonutui.com/docs` (también `llms.txt` para agentes).

KokonutUI es un registry de shadcn, no un framework aparte. El free es MIT; **Kokonut UI Pro** es un producto pago aparte en `https://kokonutui.pro`.

## Instalación (proyecto con Tailwind v4 + shadcn)

1. Si no hay `components.json`:

   ```bash
   npx shadcn@latest init
   ```

2. Añade el namespace al `components.json`:

   ```json
   {
     "registries": {
       "@kokonutui": "https://kokonutui.com/r/{name}.json"
     }
   }
   ```

3. Instala el helper `cn`:

   ```bash
   npx shadcn@latest add https://kokonutui.com/r/utils.json
   ```

4. Añade componentes por nombre:

   ```bash
   npx shadcn@latest add @kokonutui/particle-button
   npx shadcn@latest add @kokonutui/ai-tool-approval
   ```

   El CLI escribe en `components/kokonutui/` e instala lo que cada uno declare
   (lucide-react, primitivas shadcn, `motion`).

- Monorepo: añade `-c ./apps/www` (o el workspace correcto).
- Sin tocar `components.json`: `npx shadcn@latest add kokonut-labs/kokonutui/<nombre>`
  (registry del repo GitHub).
- Registry index: `https://kokonutui.com/r/registry.json` (cuenta de items cambia con cada release; consúltalo, no lo fijes).

## Componentes destacados (verificados en docs 2026-12)

| Componente | Uso |
|------------|-----|
| `particle-button` | Botón con partículas al click |
| `slide-to-confirm`, `hold-button` | Acciones con fricción intencional |
| `card-flip`, `currency-transfer` | Cards/interacciones premium |
| `shape-hero`, `background-paths`, `dot-field` | Heroes y fondos animados para landings |
| `ai-input-search`, `ai-prompt` | Inputs de chat/IA |
| `ai-loading`, `ai-tool-calls`, `ai-tool-approval` | Estados y aprobación de tool calls |
| `ai-citations`, `ai-context-meter`, `ai-diff-review` | Citas, contexto y revisión de diffs en chat |

Categorías completas: AI, Buttons, Cards, Inputs (más backgrounds y efectos). El catálogo se mueve rápido; busca el nombre actual en la web.

## Workflow en un proyecto nuevo React

1. Scaffold (Next/Vite) + Tailwind v4 + `shadcn init`.
2. Añade el registry `@kokonutui` y el `utils.json` una sola vez.
3. Instala por componente según necesidad; cada uno trae sus deps Motion/shadcn.
4. Animaciones extra: usa `motion` (ya es dep de KokonutUI) o el stack de animación del proyecto.
5. El código queda en el repo — personalizar libre (es la filosofía del proyecto).
6. Verifica keyboard, focus y `prefers-reduced-motion` antes de dar el componente por hecho.

## Decisión rápida

- Dashboard/chat React premium → KokonutUI + shadcn
- Interacción "un-common" de altísimo detalle → Skiper UI (`references/skiper/SKILL.md`)
- Algo que ninguna cubre → 21st.dev (`references/21st/SKILL.md`)
- Sin React → stack de animación vanilla del proyecto
- ¿Free o Pro? El free cubre componentes sueltos; Pro añade más componentes, secciones y templates completos.

---

Provenance: kokonutui.com/docs, /docs/agents, GitHub README kokonut-labs/kokonutui, fetched 2026-12-18.
