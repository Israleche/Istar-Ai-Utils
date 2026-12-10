> **INCIDENTE DE SEGURIDAD 2026-11-16** — VPS [host] ([ip]) **comprometida desde 2026-10-29** (admin atacante creado 2026-10-29T11:27Z vía API key robada; OS sustituido 2026-11-08); tenancy OCI [tenant-id] comprometido; instancia **STOPPED 2026-11-16T01:37Z** (acción del dueño). Toda credencial que pasó por la VPS se considera **comprometida** hasta rotación total. **Túnel Cloudflare `[host]` destruido** (último avistamiento 2026-11-08T15:01:32Z). `[host]` lo sirve ya un **Worker estático `[host]`** (apex+www, HTTP 200, aviso de incidente visible). `[host]` (los demás subdominios) siguen apuntando al túnel caído (respaldo DNS 2026-11-16 en `[host]\.oci-backups\incident-2026-11-16\evidence\dns-[host]-backup-2026-11-16.json`). Volumen original (200 GB) + backup `forensic-[host]-2026-11-16` intactos bajo retención; recuperación bloqueada por cuota (decisiones de $0; ver `docs/incident-oci-2026-11/16-zero-cost-recovery-blocker.md`); SR [serial] (sin enviar). Documentación del incidente: `docs/incident-oci-2026-11/`. **NO sondar ni reconectar la VPS. NO reutilizar credenciales del VPS ni del archivo de entorno comprometido.**

# Índice de documentación — docs/

Direccion de producto confirmada y preguntas abiertas: [PRODUCT-DIRECTION-2026-10-22.md](PRODUCT-DIRECTION-2026-10-22.md).

## Estado vigente — 2026-10-28

Cliente en curso: [versión 0.3.2 — servicios, Syncthing y diagnóstico](client/RELEASE-0.3.2.md).

| Documento | Contenido |
|---|---|
| [ACCESS-RESET-2026-10-28.md](ACCESS-RESET-2026-10-28.md) | reinicio de cuentas y enrolamientos solicitado por el dueño; clave inicial nueva y estado final comprobado |
| [VPS-STATE-2026-10-28.md](VPS-STATE-2026-10-28.md) | estado comprobado después de la limpieza, imágenes divergentes, crecimiento y pendientes |
| [SYNC-POLICY-2026-10-28.md](SYNC-POLICY-2026-10-28.md) | réplica selectiva, PC↔PC, selección manual y decisiones de retención abiertas |
| [ARCHITECTURE.md](ARCHITECTURE.md) | arquitectura Tauri vigente y límites de implementación |
| [OPERATIONS.md](OPERATIONS.md) | arranque, salud, logs, backups y recuperación |
| [audits/SERVICES-2026-10-28.md](audits/SERVICES-2026-10-28.md) | correcciones del cliente, verificaciones locales y migraciones pendientes |
| [audits/INTEGRATIONS-2026-10-28.md](audits/INTEGRATIONS-2026-10-28.md) | evaluación de las investigaciones aportadas y servicios que conviene conservar o aplazar |
| [vps-handoff-codex-2026-10-28.md](vps-handoff-codex-2026-10-28.md) | informe histórico de la otra sesión, con revisión posterior enlazada |

## Inicio local y carpetas

[Accesos para probar y mapa del repositorio](../EMPIEZA-AQUI.md). [Registro de movimientos](reorganization-2026-10-22.json).


Documentación del entorno local de desarrollo (OpenCode + OmniRoute en Windows) y del agente local IstarClaw.

> **Contexto canónico**: [`PROJECT_CONTEXT.md`](PROJECT_CONTEXT.md) — leer antes de modificar arquitectura, frontend, backend, cliente, infra, sync, auth o docs. IstarClaw = cliente/dispositivo · IstarCloud = control plane.

## Cliente IstarClaw (app de dispositivo) → [`docs/client/`](client/)

| Documento | Contenido |
|-----------|-----------|
| [`client/AUDIT_REPORT.md`](client/AUDIT_REPORT.md) | Auditoría del cliente 2026-09-10: hallazgos, fixes, deuda |
| [`client/PRODUCT.md`](client/PRODUCT.md) | Qué es IstarClaw vs IstarCloud + alcance real |
| [`client/ARCHITECTURE.md`](client/ARCHITECTURE.md) | Tauri, auxiliares headless, credenciales y límites de implementación |
| [`client/INSTALLATION.md`](client/INSTALLATION.md) | Instalación, requisitos, desinstalación, reparación |
| [`client/ENROLLMENT.md`](client/ENROLLMENT.md) | Identidad, 3 vías de enrolamiento, credenciales |
| [`client/MODULES.md`](client/MODULES.md) | Contrato de módulos + inventario real |
| [`client/SYNC.md`](client/SYNC.md) | Framework de sincronización (diseño) |
| [`client/OPENCODE.md`](client/OPENCODE.md) | Integración OpenCode por categorías (diseño) |
| [`client/SSH.md`](client/SSH.md) | Módulo SSH opcional (diseño + reglas duras) |
| [`client/SECURITY.md`](client/SECURITY.md) | Postura Electron, hallazgos, almacén de secretos |
| [`client/OPERATIONS.md`](client/OPERATIONS.md) | Build, arranque, logs, updates |
| [`client/RELEASES.md`](client/RELEASES.md) | Proceso reproducible, publicar builds, compatibilidad |
| [`client/TROUBLESHOOTING.md`](client/TROUBLESHOOTING.md) | Tabla de fallos comunes |
| [`client/GENERAL_DEVELOPMENT_REPORT.md`](client/GENERAL_DEVELOPMENT_REPORT.md) | Reporte fase beta: qué cambió, qué es real, qué falta |

## Auditoría 2026-09 — documentos canónicos del proyecto

| Documento | Contenido |
|-----------|-----------|
| [`AUDIT_REPORT.md`](AUDIT_REPORT.md) | Reporte final de la super-auditoría: resumen, problemas, matriz de riesgo, roadmap |
| [`PROJECT_OVERVIEW.md`](PROJECT_OVERVIEW.md) | Definición del producto: qué es y qué NO es IstarClaw |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | Arquitectura real verificada: dos planos, flujos, auth, red |
| [`decisions/`](decisions/) | ADRs: monolito modular (0001), SQLite (0002), LLM compartido (0003), clientes desktop (0004), auth 3 niveles (0005), identidad dispositivo (0006), DPAPI split (0007), update SHA-256 (0008), sesión desktop (0009), compat warn-only (0010), motor Syncthing (0011), updater Tauri firmado (0012) |
| [`CONCEPTS.md`](CONCEPTS.md) | Vocabulario oficial + definición de DONE por componente |
| [`REPOSITORY_STRUCTURE.md`](REPOSITORY_STRUCTURE.md) | Mapa del repo + inventario de componentes con estado y acción |
| [`ROADMAP.md`](ROADMAP.md) | Fases NOW/NEXT/LATER/SOMEDAY con criterios de salida |
| [`MIGRATION_PLAN.md`](MIGRATION_PLAN.md) | 8 migraciones incrementales CURRENT→TARGET |
| [`TECHNICAL_DEBT.md`](TECHNICAL_DEBT.md) | Deuda estructural/código/docs/infra/testing/seguridad |
| [`SECURITY.md`](SECURITY.md) | Hallazgos clasificados + superficie + controles |
| [`TESTING.md`](TESTING.md) | Qué cubren los 179 tests, huecos y estrategia |
| [`DEVELOPMENT.md`](DEVELOPMENT.md) | Setup, comandos, reglas de código |
| [`DEPLOYMENT.md`](DEPLOYMENT.md) | Topología VPS + deploy + nodos + rollback |
| [`OPERATIONS.md`](OPERATIONS.md) | Runbook: salud, logs, backup, restore, errores comunes |

## Migración Tauri (2026-09, en curso)

| Documento | Contenido |
|-----------|-----------|
| [`tauri-migration-audit.md`](tauri-migration-audit.md) | Audit Stage 0–1 + avance verificado por stages (con §13 de evidencia) |
| [`platform-architecture-decision.md`](platform-architecture-decision.md) | Decisión Tauri 2 + React (candidatos, arquitectura, riesgos) |
| [`electron-api-inventory.md`](electron-api-inventory.md) | Inventario Electron→Tauri (89 matches, 22 canales IPC, clasificación A–H) |
| [`tauri-parity-matrix.md`](tauri-parity-matrix.md) | Paridad Electron↔Tauri por canal (bugs encontrados y fixes) |
| [`tauri-research.md`](tauri-research.md) + [`tauri-storage-migration.md`](tauri-storage-migration.md) | Research Tauri 2 + migración de storage/DPAPI |

## Web propia (IstarCloud): portal, login, panel y Player

| Documento | Contenido |
|-----------|-----------|
| [`WEB-AUDIT-FIXES.md`](WEB-AUDIT-FIXES.md) | Correcciones del 20 de octubre: cabeceras, CSP, estado observado, privacidad, cliente y verificación fechada |
| [`WEB-REDESIGN-PLAN.md`](WEB-REDESIGN-PLAN.md) | Plan del rediseño web: objetivo, inventario de superficies, decisión de stack (HTML/CSS/JS sin framework), fases F0–F7, riesgos y criterios de aceptación |
| [`WEB-DESIGN-SYSTEM.md`](WEB-DESIGN-SYSTEM.md) | **Normativo**: tokens claro/oscuro con ratios WCAG AA, paleta pastel, tipografía Manrope/IBM Plex Mono, sincronización `portal/ds.css` ↔ `src/web/ds.css` |
| [`WEB-REDESIGN-PROGRESS.md`](WEB-REDESIGN-PROGRESS.md) | Estado por fase, entregables y deuda resuelta/verificada |
| [`WEB-REDESIGN-VALIDATION.md`](WEB-REDESIGN-VALIDATION.md) | Evidencia medida con Playwright, comandos de reproducción, lecciones y resultado de `pytest` |
| [`DESIGN_SYSTEM.md`](DESIGN_SYSTEM.md) | Puntero histórico al sistema v2.0 |

> Los tokens viven en `portal/ds.css` (canónico); la copia del panel (`src/web/ds.css`) se sincroniza con `scripts/sync-web-ds.ps1` (`-Check` como gate).

## Docs por dispositivo → [`devices/`](../devices/)

Documentación por nodo/servicio que participa en la arquitectura IstarClaw. Los perfiles personales Android y el trabajo de APK/Wear OS se migraron a `S:\Proyectos\Istardroid`; el soporte Android/Tauri de la app sigue en `app-desktop/`.

| Dispositivo | Carpeta | Rol |
|-------------|---------|-----|
| **VPS [host]** (hub Oracle) | [`devices/vps-[host]/`](../devices/vps-[host]/) | Server 24/7 (`src/` :6767), malla SSH, Syncthing introducer, Docker |
| **IsraPC** (Windows) | [`devices/israpc/`](../devices/israpc/) | Nodo principal: Manager local (:8900), túnel reverso :2222, Syncthing |
| **IsraLT** (ThinkPad X13s ARM64) | [`devices/isralt/`](../devices/isralt/) | Laptop ARM64: Manager, túnel reverso :2223, Syncthing |

> **Redes:** topología de redes y qué conlleva cada una → [`networks/`](../networks/).

> Ver también: `credentials/Conexiones.md` (malla SSH + claves + Syncthing).

## Entorno local: OpenCode + OmniRoute → [`docs/opencode/`](opencode/)

| Documento | Contenido |
|-----------|-----------|
| [`architecture.md`](opencode/architecture.md) | Objetivo, componentes, configuración actual y alcance del sistema |
| [`launcher.md`](opencode/launcher.md) | Script launcher, modos de uso, comandos rápidos, recuperación ante caídas |
| [`opencode-web.md`](opencode/opencode-web.md) | Configuración, WorkingDirectory, URL pública estable, MCP servers |
| [`omniroute.md`](opencode/omniroute.md) | Backend local, endpoint, comando de arranque y estado actual |
| [`database.md`](opencode/database.md) | Ruta, tamaño, backups, migración realizada y exportación offline |
| [`proxy-solution.md`](opencode/proxy-solution.md) | Solución permanente con Caddy y dominio `opencode.localhost` |
| [`setup-permanente.md`](opencode/setup-permanente.md) | Auto-inicio, verificación post-reinicio y troubleshooting permanente |
| [`diagnostics.md`](opencode/diagnostics.md) | Hallazgos, errores observados, bugs upstream resueltos, workarounds |
| [`state.md`](opencode/state.md) | Estado actual verificado por componente |
| [`reporte-opencode-omniroute.md`](opencode/reporte-opencode-omniroute.md) | Documento histórico unificado completo |
| [`CHANGELOG.md`](opencode/CHANGELOG.md) | Cambios de documentación organizados por fecha |

### Benchmark / limpieza de config

| Documento | Contenido |
|-----------|-----------|
| [`benchmark/opencode-config-models-cleanup-2026-08-13.md`](benchmark/opencode-config-models-cleanup-2026-08-13.md) | Limpieza de modelos del config (477→22), whitelist, retirada de Lyria, filtro `visible()` |
| [`benchmark/opencode-mcp-skills-2026-08-12.md`](benchmark/opencode-mcp-skills-2026-08-12.md) | Auditoría de MCP servers y skills |

## Agente local IstarClaw (manager/agent/) → [`docs/agente-local/`](agente-local/)

| Documento | Contenido |
|-----------|-----------|
| [`arquitectura-agente-local.md`](agente-local/arquitectura-agente-local.md) | Arquitectura completa: módulos, sistema de tools, seguridad, memoria, skills, plugins, rutina, voz, métricas |
| [`api-rest.md`](agente-local/api-rest.md) | Referencia de la API REST local (puerto 8900, prefijo `/agent`): endpoints, bodies, ejemplos |
| [`guia-de-uso-agente-local.md`](agente-local/guia-de-uso-agente-local.md) | Guía de uso del agente local Windows (CLI + GUI + dashboard web) |
| [`seguridad-agente-local.md`](agente-local/seguridad-agente-local.md) | Modelo de seguridad real, clasificación de riesgo por herramienta, plugins |
| [`checklist-tecnico.md`](agente-local/checklist-tecnico.md) | Checklist técnico: modelos `:free`, puertos, verificación |

## Herramientas

| Documento | Contenido |
|-----------|-----------|
| [`herramientas/rive.md`](herramientas/rive.md) | Rive (rive.app): motor de animaciones interactivas — editor, State Machines, runtimes multiplataforma y aplicación en el ecosystem Istar (dashboards, Manager, móvil) |
| [`herramientas/lenis.md`](herramientas/lenis.md) | Lenis (lenis.dev): smooth scroll <5kb para web — install, patrones vanilla/React, demo integrada con Rive en portal/demos |
| [`herramientas/manus.md`](herramientas/manus.md) | Manus (manus.im): agente de acción SaaS — capacidades, API REST, evaluación de integración (referencia, no instalado) |
| [`herramientas/animejs.md`](herramientas/animejs.md) | Anime.js v4: motor de animación JS modular — install, módulos, patrones ESM/UMD, tabla de elección vs Rive/Lenis, demo en portal/demos |
| [`herramientas/casos-reales.md`](herramientas/casos-reales.md) | Análisis de sitios reales en producción con Rive (Intercom), Lenis (7 sitios: Aardvark, Pellmell, Foudre...) y Anime.js — patrones extraídos y lecciones absorbidas |
| [`herramientas/gsap.md`](herramientas/gsap.md) | GSAP 3.15: plataforma de animación profesional (100% gratis, todos los plugins) — install, plugins clave, patrones ScrollTrigger, tabla de decisión del stack de animación |
| [`herramientas/kokonutui.md`](herramientas/kokonutui.md) | KokonutUI: 100+ componentes React/Tailwind v4/Motion gratis (copy-in vía shadcn CLI) — registrado para futuros dashboards React (no instalado: sin host React en el repo) |
| [`herramientas/motion.md`](herramientas/motion.md) | Motion (ex-Framer Motion) 13.1: animación híbrida WAAPI/ScrollTimeline para React, vanilla y Vue — install, patrones springs/inView/scroll, tabla de decisión vs GSAP/Anime.js |
| [`herramientas/base44.md`](herramientas/base44.md) | Base44 (Wix): plataforma vibecoding full-stack SaaS — capacidades, evaluación, técnicas absorbidas y puente de prototipado vía GitHub (no instalable) |
| [`herramientas/replit.md`](herramientas/replit.md) | Replit: cloud IDE + Agent 4 — **MCP activo OAuth hecho** (8 tools), prototipado del agente |
| [`herramientas/monday.md`](herramientas/monday.md) | Monday.com: MCP oficial hosted **activado 90 tools** (Bearer token en .env + user env) |
| [`herramientas/github-kagi-mcp.md`](herramientas/github-kagi-mcp.md) | GitHub MCP oficial **44 tools** (PAT fine-grained [account-id], falta agregar IstarClaw al PAT) + Kagi cancelado (de pago) |
| [`herramientas/vibe-coding-stack-2026.md`](herramientas/vibe-coding-stack-2026.md) | **Stack vibe coding 2026** — síntesis 10 builders, ranking, comparativa y workflow v0→Lovable→opencode (Lovable/v0 OAuth pendiente) |
| [`herramientas/README.md`](herramientas/README.md) | **Índice del stack** — animación + vibe MCPs + gestión (17 MCPs techo) |

## Repos hermanos integrados

| Documento | Contenido |
|-----------|-----------|
| [`istar-cross-files.md`](istar-cross-files.md) | Malla de sincronización Syncthing: nodos verificados, puertos, setup, estado actual |
| [`istar-code-kernel-v5.0.md`](istar-code-kernel-v5.0.md) | Kernel del agente Istar Code v5.0 (ancestro del sistema de instrucciones actual) |

## Cómo navegar

- **Entorno local**: empezar por `docs/opencode/architecture.md`; `docs/opencode/state.md` para estado actual; `docs/opencode/setup-permanente.md` para auto-inicio/recuperación; `docs/opencode/diagnostics.md` para resolver problemas.
- **Agente local**: `docs/agente-local/guia-de-uso-agente-local.md` para uso diario; `docs/agente-local/arquitectura-agente-local.md` para el detalle técnico; `docs/agente-local/api-rest.md` para la API REST; `docs/agente-local/seguridad-agente-local.md` para el modelo de riesgo.
