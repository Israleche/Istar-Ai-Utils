# WEB-DESIGN-SYSTEM — IstarCloud

> Sistema de diseño único para las web propias de IstarCloud (portal, login, panel SPA, Player).
> Contrato visual; los valores ejecutables se mantienen en `web/shared/tokens.css`.
> Fecha: 2026-10-21 · Versión: 2.1 (segunda revisión, implementación local)

> **Palette superseded:** live tokens are the green set in `DESIGN.md` + `web/shared/tokens.css` (decided 2026-12-08); the lavender values below are the historical v2.1 record.

## 0. Fuente única y sincronización

| Archivo | Rol | Sincronización |
|---|---|---|
| `web/shared/tokens.css` | Fuente única de tokens | `node scripts/sync-web-assets.mjs` |
| `web/shared/theme.js` | Tema compartido, claro inicial y preferencia persistida | Copias generadas en portal, panel y player |
| `portal/ds.css` | Primitivas canónicas + bloque de tokens generado | No editar manualmente el bloque delimitado de tokens |
| `src/web/ds.css`, `src/web/logo.svg` | Copias para el panel, independiente del portal | Generadas desde los recursos del portal |
| `player/public/theme.css` | Tokens generados + primitivas y alias del Player | El mismo script sincroniza los valores; conserva sus layouts propios |
| `portal/styles.css`, `portal/auth.css`, `src/web/app.css`, `player/public/browse.css`, `player/public/style.css` | Layout propio de cada superficie | Consumen tokens, nunca los redefinen |

Comprobar divergencias con `node scripts/sync-web-assets.mjs --check`. El script antiguo `sync-web-ds.ps1` solo copia el DS al panel; no sustituye la sincronización completa. El Worker incluye ahora 13 recursos, entre ellos `auth.css` y `auth.js`; construir con `node player/worker/build.mjs`. No implica desplegar.

El tema claro se establece en el HTML y en el arranque síncrono. Una preferencia guardada en `istarcloud-theme` prevalece. El runtime único actualiza etiqueta accesible y color del navegador y sincroniza pestañas del mismo origen. El almacenamiento del navegador no comparte preferencias entre subdominios.

## 1. Dirección de diseño

- **Base**: Flat UI — superficies planas, sin gradientes decorativos en componentes.
- **Textura**: Soft Glassmorphism **selectivo** — cristal solo en capas flotantes (topbar, sidebar, command palette, modales), nunca en listas densas ni en tarjetas repetidas (coste de `backdrop-filter` por frame).
- **Material Soft**: radios generosos (14–28 px), sombras amplias y difusas, pasteles lavanda/salvia/mantequilla/rosa como identidad, micro-interacciones de 120–400 ms.
- **Regla de acento**: un solo acento interactivo (lavanda profunda) + semánticos pastel. El color nunca es el único portador de información: siempre lleva texto o icono.

## 2. Paleta

### 2.1 Base pastel (identidad)

| Rol | Valor | Uso |
|---|---|---|
| Canvas | `#F2F0F5` | Fondo de página (claro) |
| Canvas soft | `#EAE7F1` | Zonas hundidas, inputs, cabeceras |
| Warm white | `#FAF9FC` | Superficie de tarjeta (claro) |
| Lavanda | `#DCD7EA` | Acento blando, chips, avatares, botón primario en oscuro |
| Salvia | `#D8E4D0` | Éxito / operativo |
| Mantequilla | `#F5EBAF` | Aviso / degradado |
| Rosa | `#EAD8DF` | Peligro / destructivo |
| Tinta | `#262735` | Texto fuerte, botón primario en claro. Fondo oscuro `#171821` con textura lavanda |
| Gris texto | `#656879` | Texto secundario (claro) |

### 2.2 Tokens semánticos (valores exactos)

```
                        CLARO (html.light)        OSCURO (:root, elegido)
--bg                    #F2F0F5                   #171821
--bg-soft               #EAE7F1                   #1C1D27
--surface-1             #FAF9FC                   #20212C
--surface-2             #FFFFFF                   #262735
--surface-3             #F4F2F8                   #2E2F3D
--glass                 rgba(250,249,252,.72)     rgba(32,33,44,.78)
--glass-strong          rgba(250,249,252,.90)     rgba(32,33,44,.92)
--line                  rgba(38,39,53,.10)        rgba(255,255,255,.10)
--line-strong           rgba(38,39,53,.18)        rgba(255,255,255,.18)
--text                  #262735                   #F0EFF5
--text-2                #656879                   #B4B4C3
--text-3                #666879                   #A3A4B7
--accent                #5F5887                   #B7ACDF
--accent-soft           mix(accent 12%, #FFF)     mix(accent 16%, transparent)
--accent-strong         mix(accent 26%, #FFF)     mix(accent 30%, transparent)
--on-accent             #FAF9FC                   #1B1A24
--primary-bg            #262735                   #DCD7EA
--primary-fg            #FAF9FC                   #1B1A24
--success               #3E6A45                   #9ACB8F
--warn                  #775A12                   #EFD98A
--danger                #96364A                   #E9A0B0
--info                  #4E5480                   #A9B6DF
```

Verificación de contraste (WCAG 2.2, ratio calculado con la fórmula de luminancia relativa):

| Par | Ratio | AA 4.5:1 |
|---|---|---|
| Texto `#262735` sobre `#F2F0F5` | **13.03** | ✓ |
| Texto 2 `#656879` sobre `#F2F0F5` | **4.87** | ✓ |
| Acento `#5F5887` sobre `#F2F0F5` | **5.74** | ✓ |
| Acento sobre tarjeta `#FAF9FC` | **6.19** | ✓ |
| Éxito `#3E6A45` sobre salvia `#D8E4D0` | **4.75** | ✓ |
| Aviso `#775A12` sobre mantequilla `#F5EBAF` | **5.34** | ✓ |
| Peligro `#96364A` sobre rosa `#EAD8DF` | **5.26** | ✓ |
| Oscuro: texto `#F0EFF5` sobre `#171821` | **15.45** | ✓ |
| Oscuro: acento `#B7ACDF` sobre `#20212C` | **7.59** | ✓ |
| Oscuro: éxito/aviso/peligro sobre `#171821` | 9.51 / 12.58 / 8.51 | ✓ |

El foco visible usa `--accent` con `outline-offset: 2px` y nunca depende solo del color.

La prueba `shared text and accent tokens meet AA contrast on canvas and cards` calcula 16 combinaciones de texto, texto secundario, terciario y acento sobre canvas y tarjeta, en ambos temas. Todas superan 4.5:1. Esta prueba no certifica el contraste de fotografías, transparencias ni de toda la interfaz.

## 3. Tipografía

| Rol | Fuente | Tamaño / peso |
|---|---|---|
| UI y display | **Manrope** (variable 400–800) → fallback `Segoe UI Variable Text`, `system-ui` | Body 14 px/1.6 · Display `clamp(34px, 5.6vw, 60px)`/1.03, peso 600–700, tracking −.02em |
| Micro-etiquetas | **IBM Plex Mono** 400/500 | 10.5–11 px, `letter-spacing .12em`, mayúsculas |
| Código | IBM Plex Mono | 11.5 px |

Alias heredados que se conservan para no romper markup existente: `--font`/`--sans` = Manrope, `--serif` = Manrope (los títulos ya no usan serif; el token queda como alias de `--font-display`), `--mono` = IBM Plex Mono.

Escala: `--fs-xs 11.5` · `--fs-sm 12.5` · `--fs-base 14` · `--fs-md 15` · `--fs-lg 17` · `--fs-xl 20` · `--fs-2xl 26`.

## 4. Superficies (3 niveles)

| Nivel | Token | Uso | Tratamiento |
|---|---|---|---|
| 1 — Canvas | `--bg` + ambiente | Página | Fondo plano + aurora pastel muy diluida (solo `radial-gradient`, sin `filter: blur`) |
| 2 — Superficie | `--surface-1` | Tarjetas, tablas, listas | Borde 1 px `--line`, radio `--r-lg`, sombra `--shadow-2` |
| 3 — Flotante | `--surface-2` / `--glass` | Modales, palette, sidebar, topbar | Glass con `backdrop-filter: blur(14px) saturate(1.2)`; radio `--r-xl`; sombra `--shadow-3` |

Reglas: nunca más de 3 niveles visibles a la vez; el glass jamás envuelve contenido con scroll interno largo.

## 5. Espaciado, radio y sombra

- Escala de espacio: 4 / 8 / 12 / 16 / 20 / 24 / 32 / 40 / 56 (`--sp-1` … `--sp-9`).
- Radios: `--r-xs 6` (chips), `--r-sm 10` (inputs, botones), `--r-md 14` (tarjetas pequeñas), `--r-lg 20` (tarjetas), `--r-xl 28` (modales, contenedores grandes), `--r-full 999` (pills).
- Sombras (claro): `--shadow-1 0 1px 2px rgba(38,39,53,.05)` · `--shadow-2 0 14px 34px -22px rgba(38,39,53,.35)` · `--shadow-3 0 34px 80px -32px rgba(38,39,53,.35)`.
- Oscuro: mismas geometrías con `rgba(0,0,0,…)`.

## 6. Componentes normativos

| Componente | Clase | Notas |
|---|---|---|
| Botón | `.btn`, `.btn.primary`, `.btn.ghost`, `.btn.danger`, `.btn.sm` | Manrope 13 px, texto de frase, mínimo 44 px (36 sm) |
| Botón fantasma | `.ghost-btn` | Mínimo 40 px de alto, borde `--line`, hover `--surface-3` |
| Chip / etiqueta | `.tag`, `.chip`, `.badge` | Pill, pastel por semántica |
| Estado | `.status`, `.dot` | `.ok .warn .down`; estáticos, con texto. Respuesta opaca = sin verificar, nunca salud confirmada |
| Tarjeta | `.card` | `--surface-1`, `--line`, `--r-lg`, hover `translateY(-2px)` + borde `--line-strong` |
| Panel de cristal | `.glass` | `--glass` + blur; solo capas flotantes |
| Input | `.field input`, `.input` | 44 px, foco con `box-shadow 0 0 0 3px var(--accent-soft)` + borde acento |
| Tabs | `.subtabs`, `.segmented` | Segmentado pill; estado activo con `--accent-soft` + texto acento |
| Tabla | `table` | Cabecera mono 10 px mayúsculas `--text-3`; filas con borde `--line`; hover `--surface-3` |
| Toast | `.toast-stack` + `.toast` | Abajo-derecha en desktop, abajo-centro en móvil; entra 260 ms `--ease-out` |
| Modal | `.modal` + `.modal-card` | Fondo `--glass-strong` + blur, `--r-xl`, Escape cierra, foco contenido y devuelto al disparador |
| Skeleton | `.skeleton` | Shimmer 1.4 s, solo cuando el layout se conoce |
| Estado vacío | `.empty` | Icono + título + acción; nunca una tarjeta en blanco |
| Estado de error | `.error-state` | Mensaje humano + botón reintentar |
| Command palette | `.palette` | `Ctrl+K`, glass, `role="dialog"`, navegación con flechas |
| Barra de uptime | `.uptime-bars span` | Verde/amarillo/rojo/sin datos; `role="img"` con `aria-label` |

## 7. Movimiento

| Uso | Duración | Easing |
|---|---|---|
| Hover / press | 120–180 ms | `--ease-soft` |
| Entrada de vista, toast, modal | 260–360 ms | `--ease-out` |
| Énfasis (switch de tema, confirmación) | 360–450 ms | `--ease-spring` |

Reglas: las entradas animan **solo `transform` y `opacity`**, una vez por elemento mediante IntersectionObserver. Todo respeta `@media (prefers-reduced-motion: reduce)` → duración `.01ms` y `scroll-behavior: auto`. Scroll nativo, cambio de tema directo, sin Lenis/GSAP ni ondas de pantalla. No hay loops decorativos; únicamente pueden animarse indicadores de carga mientras haya una operación pendiente.

## 8. Accesibilidad (WCAG 2.2 AA)

1. Contraste ≥ 4.5:1 en texto normal y ≥ 3:1 en UI/iconos (ratios de §2 verificados).
2. `:focus-visible` siempre visible: `outline: 2px solid var(--accent); outline-offset: 2px`, con `border-radius` heredado.
3. Objetivo táctil ≥ 24×24 px (los botones de tabla del panel suben a 28 px de alto útil).
4. `aria-live="polite"` en métricas y estados; `role="alert"` en errores de formulario.
5. Roles y nombres accesibles en iconos (`aria-label`), decorativos con `aria-hidden="true"`.
6. Skip-link en cada página; jerarquía de encabezados sin saltos.
7. Navegación completa por teclado: palette (flechas/Enter/Escape), modales (Escape + foco atrapado + retorno de foco), sidebar móvil (Escape + scrim).
8. `prefers-contrast: more` → bordes al 22 % y sin transparencias en texto.

## 9. Responsive

| Breakpoint | Objetivo |
|---|---|
| 360–389 | Móvil pequeño: una columna, tipografía display mínima 32 px, acciones apiladas o full-width |
| 390–767 | Móvil: bottom-safe areas, tablas con scroll horizontal, tarjetas 1 col |
| 768–1023 | Tablet: grids de 2, sidebar del panel colapsada a drawer |
| 1024–1439 | Desktop: layout completo, sidebar fija, bento de 2–3 columnas |
| 1440–1920 | Desktop ancho: portal centrado en `--content-w` (1240 px); panel con contenido hasta 1520 px y navegación lateral |

## 10. Reglas de oro

1. Ningún componente nuevo sin token: nada de hexadecimales sueltos en el CSS de superficie.
2. Un cambio de token se propaga a las tres copias en la misma sesión (checklist del plan).
3. El panel y el portal no definen colores propios: solo consumen `ds.css`.
4. El Player puede conservar el chrome del reproductor oscuro sobre el vídeo (es una decisión de producto, no una excepción de sistema): fuera del vídeo usa los mismos tokens.
5. Todo estado vacío/cargando/error existe antes de dar una vista por terminada.
