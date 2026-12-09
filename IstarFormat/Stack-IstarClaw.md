---
title: IstarClaw — Local Stack Snapshot
description: Verified local architecture snapshot; verify the target checkout before copying commands or versions.
version: 2.0.0
load-when: inspecting the local IstarClaw architecture; not an operational VPS runbook
---

# IstarClaw — Local Stack Snapshot

> Snapshot checked against `<IstarClaw repo>` on 2026-11-25 and re-checked
> on 2026-12-06. This is a local architecture reference, not deployment
> authorization. The source repo's `AGENTS.md` documents a security incident:
> **do not reconnect to the VPS or reuse its credentials**. Read that notice
> before any operational work.

## Layers in the local checkout

| Layer | Current local implementation | Source of truth |
|---|---|---|
| Cloud API | Python 3.12 + FastAPI + SQLite; `src/`; API listens on 6767 in local/Docker configuration | `IstarClaw/AGENTS.md`, `requirements.txt`, `run.py` |
| Desktop app | Tauri 2 + Rust + React 18 + React Router + Vite 5; Tailwind 3.4; `app-desktop/` | `app-desktop/package.json`, `app-desktop/vite.renderer.config.mts` |
| Manager runtime | Python + FastAPI/Typer/Rich; headless local service manager; API 8900 | `manager/`, `IstarClaw/AGENTS.md` |
| Local AI agent | Python CLI/API mounted under manager; tools, planner, memory, skills | `manager/agent/`, `IstarClaw/AGENTS.md` |
| Web portal | Static HTML/CSS/JS under `portal/`; not a React app | `portal/index.html`, `portal/styles.css`, `portal/app.js` |
| API-served web | Static panel/setup/device pages under `src/web/` and `src/panel/` | `src/main.py`, `src/web/`, `src/panel/` |
| Registry | Node.js + Ajv; `registry/` | `registry/package.json` |
| Player | Separate web product with its own Worker and static UI | `player/`, `player/worker/` |

`OmniRoute/` is a local, gitignored checkout of a separate service (its own
project), not one of the app's architecture layers, and it is not co-deployed
with IstarClaw. Do not copy old provider counts or assume it is running.
Likewise, old descriptions of Electron and a separate PySide GUI are retired;
the product contract says the desktop UI is Tauri.

## Web layers: do not conflate them

| Surface | Purpose | Implementation |
|---|---|---|
| `portal/` | Private portal/entry surface | Static HTML/CSS/JS, own status/probe behavior |
| `src/web/` and `src/panel/` | Cloud control panel and setup/device pages | Static files served by FastAPI |
| `app-desktop/src/renderer/` | Installed client UI | React + Tailwind inside Tauri |
| `manager/agent/web/` | Optional local agent dashboard | Python/Jinja web surface |
| `player/public/` | Independent Player UI | Static browser app + Worker backend |

Current shared web tokens are in `web/shared/tokens.css`. The portal's
IstarCloud design system and synchronization contract are documented in the
source project's `docs/WEB-DESIGN-SYSTEM.md`; see `Web/LOCAL-RESOURCES.md` for
what was extracted and for a documented token/doc mismatch.

## Safe local checks

Commands are local-only and assume dependencies are already installed:

```powershell
pytest
npm --prefix registry run validate
npm --prefix app-desktop run typecheck
npm --prefix app-desktop test
```

Do not treat these commands as evidence of a cloud deployment. Do not copy
private environment/configuration files, credential files, production
hostnames, or deployment scripts into examples. For exact package ranges, read
the manifests in the target checkout.

## Related references

- `ENCYCLOPEDIA_STACK.md` — older broad stack encyclopedia; verify every
  architecture claim against current IstarClaw sources before reuse.
- `Web/LOCAL-RESOURCES.md` — local web source inventory and copy boundaries.
- `Web/MCP-TOOLS.md` — current host-provided docs/search/browser workflow.
- `Proyectos-Web-de-Ejemplo/` — safe, static local UI examples.
