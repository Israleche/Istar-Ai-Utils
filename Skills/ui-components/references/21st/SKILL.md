---
name: 21st-ui
description: 'Search, read and install premium React/shadcn components from 21st.dev (12,000+ pieces from 700+ design engineers: Aceternity, Magic UI, Origin UI, Kokonut and others) with the 21st CLI. Use for animated heroes, pricing tables, shaders, or anything kokonutui and skiper-ui do not cover. Covers search, code reading, install through the shadcn CLI and free-tier limits.'
metadata:
  opencode/autoinvoke: false
---

# 21st.dev — catálogo vivo de 12K+ componentes (CLI integrado)

Registry de componentes React+Tailwind (formato shadcn): el código se copia a tu repo y es tuyo para editar. CLI unificado `@21st-dev/cli` (binario `21st`), instalado en esta máquina; sustituye a los antiguos `@21st-dev/registry` y `@21st-dev/magic`. Comprueba sesión y cuota con `21st whoami` y `21st usage`.

## Comandos esenciales

```bash
21st find "<query>" --limit 5           # buscar (nombre actual; `search` es alias antiguo)
21st find "<query>" --type component   # filtrar: component | theme | template
21st find "<query>" --context auto     # ranking basado en el Design Context del proyecto
21st find <id>                        # ver código + demo de un componente (`get` es alias antiguo)
21st theme <id>                       # CSS de un theme (gratis)
21st logo "<query>"                   # logos SVG de marca (gratis, sin login)
21st usage [--json]                    # tier y cuota diaria restante
```

## Instalar un componente

```bash
21st add <user>/<slug>        # instala vía shadcn en el proyecto actual
21st add <user>/<slug> --print # solo imprime el comando shadcn
21st add @<registry>          # instala todo un registry shadcn indexado (gratis, sin login)
```

`21st add` ejecuta por debajo `npx shadcn@latest add` contra `https://21st.dev/r/<user>/<slug>`.
Los items públicos también se instalan con shadcn directo, sin el CLI de 21st:

```bash
npx shadcn add "https://21st.dev/r/<user>/<slug>?api_key=$API_KEY_21ST"
```

- **Comillas dobles siempre**: la URL lleva `&` y `$API_KEY_21ST` solo expande dentro de `"..."`;
  con comillas simples la key se envía literal y el registry responde 401.
- API key: `https://21st.dev/settings/api-keys`, en `API_KEY_21ST` o `TWENTYFIRST_TOKEN`.
  Orden de credenciales: `--token`/`--api-key` → `TWENTYFIRST_TOKEN` → `API_KEY_21ST` → sesión guardada de `21st login`.
- En un repo, pinea el CLI (`@21st-dev/cli@<versión>`) en vez de usar `@latest`; los items del
  registry no tienen versión, el commit es la versión.

## Límites del free tier

- `find <id>` (antes `get`) consume la cuota diaria de código: busca y decide ANTES de pedir el código;
  el número restante lo da `21st usage`.
- Búsqueda, themes y logos: gratis e ilimitados.
- `21st generate` (AI sketch) y templates premium requieren créditos con IA activada:
  **no usar sin consultar al usuario**. Sin IA, adapta el código del catálogo localmente.

## Jerarquía de librerías UI (ecosystem Istar)

| Necesitas | Usar |
|-----------|------|
| Base de diseño + primitivas | shadcn/ui (`references/shadcn/SKILL.md`) |
| UI de apps/chat IA, componentes animados generales | KokonutUI (`references/kokonutui/SKILL.md`) |
| Micro-interacciones de altísimo detalle | Skiper UI (`references/skiper/SKILL.md`) |
| **Buscar en 12K+ de 700 autores** (cuando las anteriores no cubran) | **21st CLI** (esta referencia) |

Flujo típico: `21st find` → `21st find <id>` para leer el código → instalar vía shadcn CLI (o copy-in) → verificar en browser.

## Gotchas

- `find` consume cuota diaria al pedir código: buscar y decidir ANTES.
- Los componentes asumen Tailwind + `cn()` + convenciones shadcn (igual que Skiper).
- El id de búsqueda es distinto del slug de instalación: `find <id>` usa el id del search, el install usa `<user>/<slug>`.
- Tras instalar, lee el archivo: imports hardcodeados, iconos de otra librería y deps no declaradas son comunes.
