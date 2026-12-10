---
name: 21st-ui
description: 'Search, read and install premium React/shadcn components from 21st.dev (12,000+ pieces from 700+ design engineers: Aceternity, Magic UI, Origin UI, Kokonut and others) with the logged-in 21st CLI. Use for animated heroes, pricing tables, shaders, or anything kokonutui and skiper-ui do not cover. Covers search, code reading, install through the shadcn CLI and free-tier limits.'
metadata:
  opencode/autoinvoke: false
---

# 21st.dev — catálogo vivo de 12K+ componentes (CLI integrado)

Registry de componentes React+Tailwind (formato shadcn): código copiado a tu repo, tuyo para editar. **CLI `21st` ya instalado y logueado (israleche, free tier).**

## Comandos esenciales

```bash
21st search "<query>" --limit 5        # buscar componentes/themes/templates
21st search "hero" --type component --free   # solo free
21st get <id>                          # ver el código completo del componente
21st theme <id>                        # CSS de un theme
21st usage                             # cuota restante del día
```

## Instalar un componente

Cada componente da su comando shadcn (requiere API key de 21st.dev/settings/api-keys en env `API_KEY_21ST`):

```bash
npx shadcn@latest add "https://21st.dev/r/<author>/<slug>?api_key=$API_KEY_21ST"
```

Sin API key: `21st get <id>` muestra el código y se copia a mano al proyecto (vía skill copy-in normal).

## Límites del free tier

- **2 descargas de código/día** (get). Búsqueda y logos: ilimitados y sin login.
- `21st generate` (AI sketch) y templates premium: requieren créditos — **no usar sin consultar al usuario**.

## Jerarquía de librerías UI (ecosystem Istar)

| Necesitas | Usar |
|-----------|------|
| Base de diseño + primitivas | shadcn/ui (skill `shadcn`) |
| Componentes animados generales | kokonutui (skill `kokonutui-components`) |
| Micro-interacciones de altísimo detalle | Skiper UI (skill `skiper-ui`) |
| **Buscar en 12K+ de 700 autores** (cuando las anteriores no cubran) | **21st CLI** (esta skill) |

Flujo típico: `21st search` → `21st get` para leer el código → instalar via shadcn CLI (o copy-in) → verificar V6 en browser.

## Gotchas

- `21st get` consume cuota diaria (2/día) — buscar y decidir ANTES de hacer get.
- Los componentes asumen Tailwind + cn() helper + shadcn conventions (igual que skiper).
- El id de búsqueda es distinto del slug de instalación: `get` usa el id del search, el install usa el slug del propio componente.
