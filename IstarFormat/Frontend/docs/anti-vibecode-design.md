# Anti-Vibecode Design Guide — Istar

> **Fuentes:** checklist viral 30 razones + Rottoways (8 patrones técnicos) + Fountain Institute (7 signs) + DesignPixil (40+ SaaS) + DEV/audit Inithouse (47 controles, score promedio 31/100) + The Crit (design language en prompts)
> **Verificado:** 2026-09-04

## La tesis (respaldada por todas las fuentes)

El problema NO son items estéticos aislados. Es **convergencia estructural**: todos los modelos entrenaron en el mismo corpus (shadcn/ui, templates Vercel top, Tailwind docs, marketing pages YC 2022-2024) → el output converge al promedio del corpus. RLHF lo refuerza: evaluadores puntúan "safe" > "interesante" → el modelo aprende median output. Cambiar de tool (Lovable→Cursor→Claude Code) NO ayuda: el patrón es el LLM, no la tool.

**La única solución con evidencia:** design system con constraints explícitos. Rottoways: 6 reglas eliminan ~60% del problema sin otros cambios.

## Los 30 puntos del checklist viral — veredicto por grupos

### Grupo A: Señales REALES (patrón corpus confirmado por ≥2 fuentes)

| # | Item | Evidencia |
|---|------|-----------|
| 1,4,20,22,29 | harsh gradients / rainbow / purple-black / radial orbs / neon | Rottoways #1 (purple-blue gradient hero), Fountain #4 ("Times New Roman del AI design"), Fountain #1 (5-6 neones compitiendo) |
| 6,17 | 3 feature cards / 3 pricing tiers | Rottoways #2 (`grid-cols-3 gap-6`), checkmark bullets = Rottoways #6 (Lucide checks en círculos tintados — viene del ejemplo Pricing de shadcn) |
| 2,24 | lucide icons / sparkle icons | Default de iconografía sin sistema propio (Fountain #3 emojis aplica igual: evitar decisiones de iconografía) |
| 13 | bento grids | Default de layout "premium" del corpus |
| 10 | inter/geist/space grotesk | Rottoways #3 (Inter weight 700 para display), The Crit Fix #1 |
| 23 | dot grids | Fondo decorativo default del corpus |
| 11,12 | colored left stripe / fake testimonials | Fountain #6 (stripe multicolor sin lógica), Rottoways #8 (5-star rows = theater sin ratings reales) |
| 14 | terminal window | Decoración "developer" default |
| 16 | checkmark bullets | Rottoways #6 |
| 15 | "it's not x, it's y" | Ritmo de copy ChatGPT (DEV/humanon: estructuras de frase repetidas del prompt) |

### Grupo B: Ruido — populares ≠ prueba de IA (usar con cuidado)

| # | Item | Por qué es ruido |
|---|------|------------------|
| 3 | pure white background | Millones de sitios humanos lo usan; no discrimina |
| 7 | emojis | Mal gusto ≠ IA. En microcopy con tono pueden funcionar (Fountain #3 lo matiza) |
| 8 | liquid glass | Tendencia Apple 2024-25, usada por humanos también |
| 9 | em dashes | Estilo de escritura, no de código. Los LLMs los usan, los humanos también |
| 19 | soft corner radius | Default Tailwind/shadcn, no es tell por sí solo |
| 25 | animated arrows | Micro-interacción legítima |
| 28 | hover animations | Esperado en UI moderna |
| 30 | basic pastel colors | Paleta común humana también |

**Regla:** ningún item aislado prueba nada. El diagnóstico es por **cluster**: 5+ del Grupo A juntos = convergencia de corpus = casi seguro sin revisión humana.

### Grupo C: Los que FALTAN en el checklist viral (y los datos dicen que importan MÁS)

Del audit Inithouse (47 controles, score promedio 31/100) y DEV:

1. **SEO invisible** (el fallo #1 reportado): CSR sin pre-render, meta duplicados, múltiples H1, sin canonical/structured data → sitios hermosos con **cero indexación**
2. **Accesibilidad ~30-40/100**: `outline:none` sin reemplazo, sin labels, contraste bajo — los resets CSS de IA quitan focus rings y nunca los devuelven
3. **Performance ~45 Lighthouse**: imágenes sin comprimir, bundles >2MB, sin lazy loading
4. **Seguridad**: API keys en el bundle, sin CSP, localStorage con tokens, RLS sin testear
5. **UX flows rotos**: happy path OK, edge cases/empty states/errores ausentes ("something went wrong" y nada más)
6. **Copy genérico**: "Submit", "Dashboard", "A powerful tool for..." — cada palabra sin trabajo que hacer

## Las 6 reglas anti-convergencia (Rottoways, aplicar en prompts)

1. Una typeface display + una body. Display weight **500 máximo**. Body 400.
2. Tres accent colors, tres apariciones cada uno. Nueve momentos de acento por página.
3. **No multi-stop gradients.** Sólidos + un radial accent por sección como máximo.
4. **No three-card grids.** Layouts asimétricos: un primario + secundarios.
5. Padding vertical de sección **160px mínimo**.
6. Botones blanco-sobre-oscuro o oscuro-sobre-blanco. Sin gradient buttons. Sin icon-with-arrow.

## Workflow Istar anti-vibecode (nuevo)

```
1. IDENTIDAD primero (/spec o grill-me): personalidad, usuario, 1 acción por pantalla,
   2-3 sitios de referencia admirados → decisiones ANTES del código
2. CONSTRAINTS en el prompt: pegar las 6 reglas + tokens del proyecto
   (1 font display/1 body, paleta cerrada, layouts asimétricos)
3. IMPLEMENTAR con skills motion/Rive/Spline (no defaults del modelo)
4. REVIEW con impeccable (critique+polish) + web-design-guidelines (a11y)
5. AUDIT invisible: SEO (meta/canonical/OG/SSR) + Lighthouse 85+ + CSP/headers
   + security checklist 20 controles + Strix
```

## Integración con skills existentes

- `impeccable` (critique/polish/distill/quieter) → pasos 4-5 visuales
- `web-design-guidelines` (Vercel) → a11y compliance
- `apple-design` + `animation-vocabulary` → motion con criterio
- `grill-me` → paso 1 (afilar identidad antes de construir)
- `/spec` → formalizar identidad + constraints en SPEC.md
- `reviewer` → sumar check de convergencia (grep: `grid-cols-3`, `from-.*-via-`, `Inter.*700`, `lucide.*check`)
