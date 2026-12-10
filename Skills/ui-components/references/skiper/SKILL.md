---
name: skiper-ui
description: 'Use Skiper UI (skiper-ui.com) - 106+ unusually crafted components for shadcn/ui (Tailwind + Next.js + Motion.dev + GSAP) - when building or polishing React/Next dashboards, landings and apps in the Istar ecosystem. Use for premium animated components, skiper, Devouring-Details-style interactions (hover reveals, image cursor trails, dynamic island, token swaps) or anything kokonutui does not cover. Distributed through the official shadcn CLI.'
metadata:
  opencode/autoinvoke: false
---

# Skiper UI — Un-common Components para shadcn/ui

106+ componentes de altísimo detalle (filosofía Devouring Details de Rauno). Stack: Tailwind, Next.js, Motion.dev, GSAP, lucide-react. Freemium: varios free, Premium $129 one-time (sin suscripción).

## Instalar (CLI oficial shadcn — componentes FREE)

```bash
npx shadcn add @skiper-ui/skiper40
# -> crea src/components/ui/skiper-ui/skiper40.tsx (un archivo por componente, sin deps extra)
```

## Pro (licencia $129)

1. `.env.local`: `SKIPER_LICENSE_KEY=...` (de Polar)
2. `components.json`:
```json
{ "registries": { "@skiper-ui": {
    "url": "https://skiper-ui.com/r/{name}.json",
    "headers": { "Authorization": "Bearer ${SKIPER_LICENSE_KEY}" } } } }
```
3. `npx shadcn add @skiper-ui/skiper20` — nunca loguear ni commitear la license key.

## Dependencias (setup manual si el proyecto no las tiene)

```bash
pnpm add clsx framer-motion lucide-react tailwind-merge
# opcionales según componente: gsap, react-use-measure
```

`lib/utils.ts` necesita `cn()` = twMerge(clsx(...)).

## Catálogo (los destacados)

Dynamic island, Vercel Tooltip, image cursor trail, image reveal on scroll, hover members, drag & scroll, token swap (Aave), sign-in con micro-detalles, bento cards animadas, sliders con contadores. Ver todo: skiper-ui.com/components (símbolo $ = Premium).

## Decisión de librería (ecosystem Istar)

| Necesitas | Usa |
|-----------|-----|
| Componentes animados premium generales, heroes, AI loading, search bars | **kokonutui** (skill `kokonutui-components`, 100+ free) |
| Interacciones de altísimo detalle "un-common" (cursor trails, micro-physics, reveals) | **Skiper UI** (esta skill) |
| Base de sistema de diseño + primitives | **shadcn/ui** (skill `shadcn`) |

No son excluyentes: conviven en el mismo proyecto (ambos son archivos sueltos estilo shadcn).

## Reglas

- **Atribución**: la versión free exige atribución a Skiper UI; Pro no. Verificar con el usuario si el proyecto es comercial.
- Un componente = un archivo `.tsx` — copia directa, editable sin pelearte con una librería.
- Los componentes usan Motion.dev (framer-motion nuevo): ya cubierto por skill `motion-react-animations` para patrones avanzados.
- Verificación: V6 — el componente se ve y anima bien en browser (IstarAuto/playwright snapshot).
