---
name: kokonutui-components
description: 'Use KokonutUI (100+ free React/Tailwind v4/Motion components, copy-in through the shadcn CLI) when building or modernizing React/Next dashboards, landings and apps in the Istar ecosystem. Use when the project is React/Next with Tailwind and you need premium animated components (heroes, AI loading states, drawers, search bars, cards). Not for static HTML portals.'
metadata:
  opencode/autoinvoke: false
---

# KokonutUI Components

100+ componentes UI gratis/open-source (Next.js + React + Tailwind v4 + Motion + shadcn). Código copy-in — sin dependencia npm. Doc: `docs/herramientas/kokonutui.md`.

## Estado en IstarClaw

REGISTRADO, no instalado — no hay proyecto React host en el repo todavía. Instalar al crear el primer dashboard React.

## Instalación (dentro de un proyecto con Tailwind v4 + shadcn)

```bash
npx shadcn@latest init                      # si el proyecto aún no tiene components.json
npx shadcn@latest add @kokonutui/<nombre>   # ej: shape-hero, ai-text-loading
```

Registry verificado: `https://kokonutui.com/r/registry.json` (51 items base).

## Componentes destacados

| Componente | Uso |
|------------|-----|
| `shape-hero` | Heroes animados para landings |
| `ai-text-loading` / `ai-input-search` | UIs de chat/IA (streaming, búsqueda) |
| `shimmer-text` | Textos con brillo para métricas |
| `smooth-drawer` / `card-flip` | Interacciones premium |
| `command-button` / `action-search-bar` | Dashboards estilo cmdk |
| `file-upload` / `carousel-cards` / `currency-transfer` | Formularios y flujos |

## Workflow en un proyecto nuevo React

1. Scaffold (Next/Vite) + Tailwind v4 + `shadcn init`
2. Añadir kokonutui por componente según necesidad (cada uno trae sus deps Motion/shadcn wireadas)
3. Animaciones extra finas dentro de los componentes: usar GSAP/Anime.js ya instalados (`skills: gsap-integration`, `animejs-integration`)
4. Código queda en el repo — customizar libre (es la filosofía del proyecto)

## Decisión rápida

- Dashboard React premium → kokonutui + shadcn
- Sin React → stack animación vanilla ya instalado
- ¿Duda entre kokonutui pro vs free? El free cubre componentes sueltos; pro son templates completos.
