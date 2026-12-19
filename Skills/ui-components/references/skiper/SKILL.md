---
name: skiper-ui
description: 'Use Skiper UI (skiper-ui.com) - 106+ unusually crafted components for shadcn/ui (Tailwind + Next.js + Motion.dev + GSAP) - when building or polishing React/Next dashboards, landings and apps in the Istar ecosystem. Use for premium animated components, skiper, Devouring-Details-style interactions (hover reveals, image cursor trails, dynamic island, token swaps) or anything kokonutui does not cover. Distributed through the official shadcn CLI.'
metadata:
  opencode/autoinvoke: false
---

# Skiper UI — Un-common Components para shadcn/ui

106+ componentes de altísimo detalle (filosofía Devouring Details de Rauno). Stack: Tailwind, Next.js, Motion.dev, GSAP, lucide-react. Freemium: parte free, parte Pro. Pro es pago único: Premium $129; Exclusive $549 añade Figma y templates de web completa (sin suscripción).

## Instalar (CLI oficial shadcn)

```bash
npx shadcn add @skiper-ui/skiper40
# -> crea un .tsx bajo el alias ui del proyecto (p. ej. src/components/ui/skiper-ui/)
#    un archivo por componente, sin deps extra propias
```

El registry `@skiper-ui` gratuito se resuelve solo (el CLI lo añade a `components.json` al usarlo). La ruta final depende del alias `ui` del proyecto.

## Pro (licencia $129)

1. `.env.local`: `SKIPER_LICENSE_KEY=...` (la emite Polar).
2. `components.json`:
```json
{ "registries": { "@skiper-ui": {
    "url": "https://skiper-ui.com/r/{name}.json",
    "headers": { "Authorization": "Bearer ${SKIPER_LICENSE_KEY}" } } } }
```
3. `npx shadcn add @skiper-ui/skiper20` — nunca loguear ni commitear la license key.

Sin key, el registry Pro responde 401: el `@skiper-ui` por defecto solo sirve los free.

## Dependencias (setup manual si el proyecto no las tiene)

```bash
pnpm add clsx framer-motion lucide-react tailwind-merge
# opcionales según componente: gsap, react-use-measure, lenis, media-chrome
```

`lib/utils.ts` necesita `cn()` = twMerge(clsx(...)).

**Revisa `package.json` después de instalar**: las entradas del registry no siempre declaran todas las deps que el archivo importa (rompen el build de Next hasta añadirlas).

## Catálogo (los destacados)

Dynamic island, Vercel Tooltip, image cursor trail, image reveal on scroll, hover members, drag & scroll, token swap (Aave), sign-in con micro-detalles, bento cards animadas, sliders con contadores, text roll navigation. Ver todo: skiper-ui.com/components (símbolo $ = Premium).

## Decisión de librería (ecosystem Istar)

| Necesitas | Usa |
|-----------|-----|
| Componentes animados premium generales, heroes, AI loading, search bars | **KokonutUI** (`references/kokonutui/SKILL.md`) |
| Interacciones de altísimo detalle "un-common" (cursor trails, micro-physics, reveals) | **Skiper UI** (esta referencia) |
| Base de sistema de diseño + primitives | **shadcn/ui** (`references/shadcn/SKILL.md`) |

No son excluyentes: conviven en el mismo proyecto (ambos son archivos sueltos estilo shadcn).

## Reglas

- **Atribución**: la versión free exige atribución a Skiper UI; Pro no. Verificar con el usuario si el proyecto es comercial.
- Un componente = un archivo `.tsx` — copia directa, editable sin pelearte con una librería.
- Los componentes usan Motion.dev (framer-motion nuevo): para patrones avanzados ver `motion`/skill de animación del proyecto.
- **Motion**: el soporte de reduced-motion es desigual; añade `useReducedMotion` y guardas tú mismo antes de shippear.
- **a11y**: verifica keyboard, focus visible y labels como cualquier componente copiado.
- Verificación: el componente se ve y anima bien en browser (snapshot de Playwright si hay webapp-testing).

---

Provenance: skiper-ui.com/docs/quick-start, /docs/pro-access, /pricing, fetched 2026-12-18.
