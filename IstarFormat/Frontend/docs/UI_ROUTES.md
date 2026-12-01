# IstarCloud — UI Routes

Estado real 2026-09-10. Dos aplicaciones separadas con propósitos distintos.

## 1. Portal público (`istarcloud.uk`, nginx :6790 ← `portal/`)

| Ruta | Qué es | Acceso |
|---|---|---|
| `/` | Landing: hero + servicios (bento) + estado/uptime + Minecraft + infra + footer. Si NO hay sesión → redirige a `/login.html` | público (pero gatea) |
| `/login.html` | Login + passkey + Google + registro con invite key | público |
| `/manifest.webmanifest`, `/assets/*`, `/demos/*` | PWA + assets + demos de vendors (GSAP/Lenis/Rive) | público |

Comportamiento de sesión (`app.js`): con sesión, el botón "Entrar" pasa a "Panel" → `https://api.istarcloud.uk/app/`; con rol admin se muestra el CTA de administración.

## 2. Panel privado (`api.istarcloud.uk/app/`, FastAPI StaticFiles ← `src/web/index.html`)

SPA de un archivo con hash-routing (`#vista`, persistido en `localStorage` + `hashchange` listener).

| Hash | Nav | Vista | Rol | Fuente de datos |
|---|---|---|---|---|
| `#home` | Home (inicial) | Saludo, atención, stats, reciente, acciones | todos | `/health`, `/devices`, `/api/tasks` |
| `#agente` | AI | Chat SSE + nueva conversación | member+ | `/api/chat/stream`, `/api/history` |
| `#mesh` | Devices | Dispositivos (hub) | user+ | `/houses`, `/devices` |
| `#casas` | Devices › Casas | Grupos + Google Home ID | user+ | `/houses` |
| `#nodos` | Devices › Añadir | Device flow + descarga cliente | user+ | `/device/*`, `/api/updates/check` |
| `#nodos-admin` | Devices › Todos | Tokens + todos los dispositivos | user+ (tokens propios) | `/enroll/tokens`, `/devices` |
| `#services` | Services | 5 servicios con probes en vivo | todos | `/health` + probes navegador |
| `#activity` | Activity | Timeline tareas + enrolamientos | todos | `/api/tasks`, `/enroll/tokens` |
| `#automations` | Automations | 2 jobs + última ejecución | todos | `/api/jobs` |
| `#usuarios` | People | Tabla, roles, zona peligrosa | **admin** | `/auth/users` |
| `#perfil` | Settings | Sesión + perfil + contraseña | todos | `/auth/me` |
| `#dist` | Settings › Actualizaciones | Publicar builds + tabla | **admin** | `/api/updates/*` |
| `#sistema` | Settings › Sistema | Salud + terminal sandbox + OCI/VPS | **admin** | `/health`, `/api/exec`, `/api/oci/host` |

Reglas de routing:
- Hash desconocido → se ignora (queda la vista actual); sin hash → Home.
- `admin-only` oculta nav/sub-tabs por rol (`body.is-admin`); las APIs re-validan rol en servidor.
- Las URLs reflejan **dominios de producto** (`#devices` no existe como hash porque el hub es `#mesh`... excepción histórica documentada: el id interno `mesh` se conserva para no romper hashes guardados; el usuario solo ve "Devices").

## 3. Rutas que NO existen (a propósito)

- `/files`, `/files/*` — sin backend. No se crean hasta que existan endpoints.
- `/fleet`, `/accounts`, `/device_flow`, `/oauth_google` — módulos Python, no conceptos de usuario.
- `/admin` global — la admin vive integrada por rol, no en silo.
