# Arquitectura: OpenCode + OmniRoute

Fuente canónica: `docs/index.md`

## Objetivo

Mantener operativo el flujo local de OmniRoute y OpenCode en Windows, con un launcher/health check que:

- verifique si OmniRoute responde,
- verifique si OpenCode responde,
- intente reiniciarlos si están caídos,
- registre actividad y errores en logs locales,
- mantenga el origen web estable en `opencode.localhost`,
- permita seguir usando OpenCode aunque el modo web tenga fallos transitorios.

## Componentes

| Componente | Ruta / URL | Responsabilidad |
|------------|------------|-----------------|
| Launcher | `C:\Users\isral\Desktop\IstarClaw-Launcher.ps1` | Orquestador local, health checks, auto-recuperación, TUI. |
| OpenCode CLI | `@opencode/cli` 2.0.27 (`%APPDATA%\npm\node_modules\@opencode\cli\bin\opencode.exe`) | Ejecución directa de modelos. El paquete legacy `opencode-ai` 1.19.0 sigue instalado pero ya no provee el comando `opencode`. |
| OpenCode Desktop | 2.3.2, con CLI propio en `%APPDATA%\ai.opencode.desktop\cli\2.3.2-x64\opencode-cli.exe` | UI de escritorio; usa la misma DB y la misma config que el CLI. |
| OpenCode Web | `http://opencode.localhost/` → `127.0.0.1:3150` | UI web con sesiones y adjuntos. |
| OmniRoute | `http://127.0.0.1:20128/` | Gateway local a proveedores LLM. |
| Caddy | `C:\Users\isral\AppData\Roaming\Caddy\Caddyfile` | Proxy inverso local y dominio fijo. |
| DB OpenCode | `C:\Users\isral\.local\share\opencode\opencode.db` | Persistencia de sesiones, mensajes y adjuntos. |

## Flujo de inicio

1. **Auto-inicio Windows** ejecuta el launcher en modo automático (`-Auto`).
2. El launcher inicia **Caddy** si no está corriendo.
3. El launcher inicia **OmniRoute** (`npm run dev` en el clon local de `https://github.com/diegosouzapw/OmniRoute`).
4. El launcher inicia **OpenCode web** en puerto `3150` desde `S:\Proyectos\IstarClaw`.
5. El launcher abre el navegador en `http://opencode.localhost/`.
6. El launcher monitorea los servicios cada ~30 segundos y reintenta hasta 3 veces si algo cae.

## Configuración actual

- `opencode.json` compartido entre IsraLT e IsraPC en `S:\Sync\opencode\config\` (SHA256 `e2ca7154…77d10` en ambas máquinas desde 2026-11-18). `auth.json` y `mcp-auth.json` son por máquina.
- **15 MCP servers** configurados; desactivados por defecto: android, cloudflare, github, godot-mcp, godot-mcp-toolkit, oci-jopsis, oci-oracle, playwright. Activos: chroma-mcp, context7, firecrawl, memory, sequential-thinking (fetch y filesystem también desactivados). En IsraPC, `browse` se define aparte en `C:\Users\Isra\.opencode\opencode.json` porque su binario es local de esa máquina.
- Para activar un MCP en un proyecto se necesita el objeto completo del server bajo `mcp.servers` en `<proyecto>/opencode.json`; un override parcial se descarta. En sesión se puede usar `/mcps`.
- Proveedores: nim (bloqueado por policy `provider.use`), openrouter, yuca.
- `subagent_depth: 2`, `tool_output` configurado.
- Puerto interno: `3150` (OpenCode web).
- URL pública estable: `http://opencode.localhost/`.
- Dominio local fijo: `opencode.localhost` → `127.0.0.1` en `C:\Windows\System32\drivers\etc\hosts`.

## Alcance

- Sistema local Windows, sin dependencia de WSL.
- Origen estable para OpenCode web mediante proxy inverso.
- No se fuerza login/auth por defecto.
- No se elimina ni se corrompe `opencode.db` ni datos de usuario.
- No se matan procesos ajenos a OmniRoute/OpenCode/Caddy sin confirmación explícita.
- Origen permanente: `opencode.localhost` para evitar fragmentación de `localStorage`.

## Limitaciones conocidas

- OpenCode web 1.18.x puede mostrar el sidebar vacío aunque la API devuelva sesiones. Workaround: clic en icono de servidor → proyecto en "Recent projects". En 2.x, una lista vacía al reiniciar se originó en reglas de permisos con forma antigua (`{permission,pattern,action}`); ver `diagnostics.md` §7.5.
- La DB de sesiones NO se sincroniza: `S:\Sync\.stignore` excluye `/opencode/share/opencode.db*` y `opencode.db-journal` en ambas máquinas. Si la unidad `S:` no está montada, OpenCode arranca con un perfil vacío.
- El puerto `4096` quedó con entrada TCP zombie irrecuperable sin admin + reinicio.
- OmniRoute es opcional; si no responde, el launcher lo intenta arrancar pero no bloquea el uso de OpenCode.

## Referencias

- `docs/opencode/launcher.md` — detalles del launcher.
- `docs/opencode/opencode-web.md` — configuración y URL pública.
- `docs/opencode/omniroute.md` — backend y estado.
- `docs/opencode/database.md` — datos y backups.
- `docs/opencode/proxy-solution.md` — solución permanente de origen.
- `docs/opencode/setup-permanente.md` — auto-inicio y verificación.
- `docs/opencode/diagnostics.md` — errores y bugs upstream.
- `docs/opencode/state.md` — estado actual por componente.
