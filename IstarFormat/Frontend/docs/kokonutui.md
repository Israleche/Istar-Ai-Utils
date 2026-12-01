# KokonutUI (kokonutui.com) — Componentes UI React/Tailwind

> Registrado: 2026-08-28 · Fuente: kokonutui.com + registry oficial · 100% free & open source

## Qué es

Colección de **100+ componentes UI** (registry verifica 51 en `/r/registry.json`, el resto en páginas/pro) construidos con **Next.js + React + Tailwind CSS v4 + Motion (framer-motion) + shadcn**. Del mismo ecosistema que shadcn/ui: el código **se copia a tu proyecto** (no es dependencia npm — "own your code, no black boxes"). 1.8k+ stars GitHub. Autor: Dorian Baffier.

## Especialidad

Componentes con **animaciones pulidas**: shape-hero, ai-text-loading (streaming), shimmer-text, smooth-drawer, card-flip, command-button, action-search-bar, ai-input-search, carousel-cards, file-upload... Ideal para landing pages y dashboards con estética premium.

## Instalación (en un proyecto React/Next + Tailwind v4 + shadcn)

```bash
# Requisitos previos del proyecto: Tailwind v4, components.json (shadcn init)
npx shadcn@latest add @kokonutui/<nombre>
# ej: npx shadcn@latest add @kokonutui/shape-hero
```

Registry JSON verificado: `https://kokonutui.com/r/registry.json` (curl OK, 51 items base).

## Estado en IstarClaw: REGISTRADO, no instalado

**Por qué no se instala hoy:** no existe proyecto React/Next en el repo (portal es HTML estático, dashboards del agent son vanilla JS + PySide6). KokonutUI no es un paquete — requiere host React + Tailwind v4 + `components.json`.

**Cuándo instalarlo:** al crear el primer dashboard/portal React (p.ej. modernización del dashboard del agent, o cualquier proyecto nuevo en `suite/`). En ese momento: `npx shadcn@latest init` + añadir componentes kokonutui deseados.

## Elección de stack UI (regla del repo)

| Contexto | Usar |
|----------|------|
| Dashboard React/Next con componentes animados premium | **KokonutUI** (copy-in, código propio) |
| Solo 1-2 componentes sueltos sin shadcn | Anime.js/GSAP + CSS propios |
| Portal estático vanilla | Stack de animación instalado (rive/lenis/anime/gsap) |
| Tabla/forms complejos | shadcn/ui base + kokonutui para lo visual |

## Notas

- Tier Pro (kokonutui.pro) existe con templates completos — el open source cubre la mayoría de componentes sueltos.
- Combinable con el stack de animación ya instalado (GSAP/Anime.js) dentro de los componentes.
