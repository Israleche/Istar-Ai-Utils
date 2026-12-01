# IstarCloud — UI/UX Architecture

Rediseño 2026-09-10. Principio rector: **la IA manda, el backend es la fuente de verdad, nada finge existir**.

## 1. Qué se rediseñó y qué no

| Superficie | Decisión | Razón |
|---|---|---|
| **Panel** (`src/web/index.html` → `api.istarcloud.uk/app/`) | Reestructura completa de IA | 9 vistas con 4 dedicadas a dispositivos, sin Home, nombres de backend (`Distribución`, `Mesh`) |
| **Portal** (`portal/` → `istarcloud.uk`) | Sin cambios funcionales | Ya hace lo correcto: gatea a login, muestra estado real, enlaza al panel si hay sesión. Solo se documenta |
| **Estética** | Intacta | El ADN visual (dark-first, Fraunces/Plex Mono, oklch, 12px) funciona; el problema era estructura, no piel |

## 2. Modelo mental objetivo

```
IstarCloud = tu casa digital privada
├── Home        ¿todo bien? ¿qué necesita atención?
├── AI          hablar con IstarClaw (capacidad de primera clase)
├── Devices     tus máquinas (lista · grupos · añadir · todos)
├── Services    tu ecosistema (estado + abrir)
├── Activity    qué pasó (tareas · enrolamientos)
├── Automations qué trabaja solo (jobs · schedules · runs)
├── People      tu gente (admin)
└── Settings    tu cuenta + actualizaciones + sistema
```

Regla: **un ítem de nav = un concepto de usuario**, nunca un módulo Python. `fleet.py`/`accounts.py`/`device_flow.py` no existen en el vocabulario de la UI.

## 3. Decisiones de IA (con causa)

| Decisión | Causa |
|---|---|
| Home nuevo como vista inicial | El panel abría en "Mesh" sin responder "¿todo bien?" |
| 4 vistas de dispositivos → 1 hub Devices con sub-tabs | Dispositivos/Casas/Añadir/Todos son facetas del mismo concepto |
| Perfil+Distribución+Sistema → 1 hub Settings con sub-tabs | Todo es "configurar/controlar", separado por rol (admin-only) |
| Agente → AI con copy de producto | "El cerebro del mesh" exponía arquitectura; la IA es el asistente |
| Usuarios → People | Lenguaje de hogar, no de empresa |
| Services nuevo (probes en vivo) | El portal ya probaba servicios; el panel —la herramienta diaria— no los mostraba |
| Activity nuevo (tasks + tokens) | Los datos existían (`/api/tasks`, `/enroll/tokens`) sin superficie |
| Automations nuevo + `GET /api/jobs` | Los 2 cron jobs existían sin UI; el endpoint expone definiciones + última ejecución real (sin controles falsos: no hay run-now porque el scheduler es otro contenedor) |
| **Sin vista Files** | El backend no tiene endpoints de archivos. Se documenta como FUTURO, no se finge |
| Hash-routing preservado y reforzado | Ya existía (`#mesh`); se añadió listener `hashchange` (atrás/adelante funcionaban a medias) + respeto del hash en login |

## 4. Jerarquía visual aplicada

- **Primario**: saludo + atención + acciones (Home arriba; botón primario por vista).
- **Secundario**: estados, contadores, links de navegación.
- **Terciario**: puertos, versiones, IDs, instrucciones técnicas (Settings→Sistema, detalles colapsados).
- Infraestructura (Oracle/aarch64/puertos) vive SOLO en Settings→Sistema y en el portal (sección infra) — nunca en Home.

## 5. Estados por vista (todos implementados)

| Vista | loading | empty | error | offline/degraded |
|---|---|---|---|---|
| Home | "Cargando…" | "Todo en orden" / "Sin tareas todavía" | tarjeta de error | atención por dispositivo |
| AI | — (chat persistente) | mensaje de bienvenida | toast de error de envío | — |
| Devices | "Cargando…" heredado | listas vacías existentes | toast | dot amarillo/gris por last_seen |
| Services | "Sondeando…" | n/a (catálogo fijo) | tarjeta caída + reintentar | dot rojo + "caído" |
| Activity | "Cargando…" | "Sin actividad todavía…" | mensaje inline | — |
| Automations | "Cargando…" | "Sin automatizaciones" | mensaje inline | "Sin registro" honesto |
| People/Settings | existentes | existentes | existentes (toast) | — |

## 6. Lo que se encontró y corrigió de paso (validado en navegador)

1. `--bg` sin definir en dark mode → botones primarios e inputs ilegibles (16 usos). Fix de 1 línea.
2. Deep-links rotos: `showShell()` ignoraba el hash. Ahora lo respeta si la vista existe.
3. Sin `hashchange`: atrás/adelante no navegaban. Añadido.
4. Dos H1 idénticos ("El cerebro." en AI y Sistema) → diferenciados.
5. Link redundante "Ir a Registrar nodo" → reemplazado por sub-tabs.

## 7. Deuda UI restante (no bloqueante)

- Login del panel y `login.html` del portal duplican copy/estilos (unificar a futuro).
- `view-dist`/`view-sistema` conservan densidad alta (tablas densas, aceptable para admin).
- Sin tests frontend automatizados (validación manual con Playwright esta vez).
- Light mode del panel existe pero no se auditó a fondo (tokens definidos, smoke pendiente).
