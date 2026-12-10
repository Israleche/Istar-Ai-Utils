# Configuración permanente post-reinicio

Fuente canónica: `docs/index.md`

## Estado objetivo

Al encender el equipo, sin intervención manual:

- Caddy está corriendo y sirve `http://opencode.localhost/`.
- El launcher inicia OmniRoute y OpenCode web en puerto `3150`.
- Se abre el navegador en `http://opencode.localhost/`.

## Auto-inicio configurado

### Launcher

- **Acceso directo**: `C:\Users\isral\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\IstarClaw-Launcher.lnk`
- **Target**: `C:\Users\isral\Desktop\IstarClaw-Launcher.ps1`
- **Argumentos**: `-Auto`
- **Función**: Inicia automáticamente Caddy + OmniRoute + OpenCode web al encender el equipo.

### Caddy

- **Acceso directo**: `C:\Users\isral\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\Caddy Reverse Proxy.lnk`
- **Target**: `C:\Users\isral\scoop\shims\caddy.exe`
- **Argumentos**: `start --config "C:\Users\isral\AppData\Roaming\Caddy\Caddyfile"`
- **Función**: Proxy inverso permanente `opencode.localhost` → `127.0.0.1:3150`.

### Archivo hosts

- **Ubicación**: `C:\Windows\System32\drivers\etc\hosts`
- **Entrada**: `127.0.0.1 opencode.localhost`
- **Función**: Resolución DNS local para el dominio estable.

## Verificación post-reinicio

### Script unificado (desde el launcher)

```powershell
# Verificar estado sin reparar
.\IstarClaw-Launcher.ps1 -Verify

# Verificar y reparar automáticamente
.\IstarClaw-Launcher.ps1 -Auto
```

### Verificación manual

```powershell
# Verificar Caddy
Get-Process -Name caddy

# Verificar OpenCode
Get-Process -Name opencode

# Verificar puerto 3150
netstat -ano | findstr :3150

# Verificar proxy
Invoke-WebRequest -Uri 'http://opencode.localhost/' -UseBasicParsing

# Verificar sesiones
Invoke-RestMethod -Uri 'http://opencode.localhost/api/session?limit=5000&order=desc'
```

## Troubleshooting permanente

### Si OpenCode está vacío después de reiniciar

1. Verificar que el launcher se haya ejecutado: revisar `C:\Users\isral\AppData\Local\IstarClaw\service-logs`.
2. Ejecutar verificación: `.\IstarClaw-Launcher.ps1 -Verify`.
3. Si el sidebar sigue vacío, es un bug conocido de OpenCode web. Workaround: clic en icono de servidor → proyecto en "Recent projects".

### Si Caddy no inicia

1. Verificar acceso directo en Startup.
2. Verificar archivo de configuración: `C:\Users\isral\AppData\Roaming\Caddy\Caddyfile`.
3. Iniciar manualmente: `caddy start --config 'C:\Users\isral\AppData\Roaming\Caddy\Caddyfile'`.

### Si el puerto 3150 está ocupado

1. Verificar qué proceso lo usa: `netstat -ano | findstr :3150`.
2. Detener proceso: `Stop-Process -Id <PID> -Force`.
3. Reiniciar OpenCode web desde el launcher.

### Si opencode.localhost no resuelve

1. Verificar archivo hosts: `C:\Windows\System32\drivers\etc\hosts`.
2. Debe contener: `127.0.0.1 opencode.localhost`.
3. Reiniciar Caddy: `.\IstarClaw-Launcher.ps1 -RestartWeb` o reiniciar Caddy manualmente.

### Si OmniRoute no responde

1. Verificar que el clon local de `https://github.com/diegosouzapw/OmniRoute` exista.
2. Ejecutar `.\IstarClaw-Launcher.ps1 -RestartOmni`.
3. Si persiste, ejecutar manualmente `npm run dev` en el directorio del repo.

## Archivos clave

| Archivo | Ubicación | Función |
|---------|-----------|---------|
| Launcher | `C:\Users\isral\Desktop\IstarClaw-Launcher.ps1` | Script principal unificado |
| Config OpenCode | `C:\Users\isral\.config\opencode\opencode.json` | Configuración fusionada |
| DB OpenCode | `C:\Users\isral\.local\share\opencode\opencode.db` | Base de datos |
| Caddyfile | `C:\Users\isral\AppData\Roaming\Caddy\Caddyfile` | Config proxy |
| Hosts | `C:\Windows\System32\drivers\etc\hosts` | Resolución DNS |
| Logs | `C:\Users\isral\AppData\Local\IstarClaw\service-logs\` | Logs del launcher |
| Verificación | `C:\Users\isral\Desktop\verify-opencode-after-reboot.ps1` | Wrapper del launcher (`-Verify`) |
| Startup launcher | `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\IstarClaw-Launcher.lnk` | Auto-inicio |
| Startup Caddy | `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\Caddy Reverse Proxy.lnk` | Auto-inicio proxy |

## Notas importantes

1. **No mover el launcher**: El acceso directo en Startup apunta a `C:\Users\isral\Desktop\IstarClaw-Launcher.ps1`. Si lo mueves, actualiza el acceso directo.
2. **Puerto 3150 fijo**: No cambies el puerto en la configuración sin actualizar también el Caddyfile.
3. **Dominio estable**: `opencode.localhost` es el origen permanente. No uses `127.0.0.1:3150` directamente para evitar condiciones de carrera en el sidebar.
4. **Backup DB**: La DB se respalda automáticamente antes de operaciones de recuperación en `C:\Users\isral\.local\share\opencode\backup\`.
5. **OmniRoute opcional**: Si no lo necesitas, el launcher lo inicia igual. Para deshabilitarlo, edita el launcher.
6. **Script unificado**: La verificación post-reinicio ahora está integrada en el launcher (`-Verify`). El script `verify-opencode-after-reboot.ps1` es un wrapper que delega al launcher.

## Próximos pasos recomendados

1. Reinicia el equipo para probar el auto-inicio completo.
2. Verifica que http://opencode.localhost/ abra automáticamente.
3. Si el sidebar sigue vacío, usa el workaround: clic en icono servidor → proyecto en "Recent projects".
4. Considera actualizar OpenCode cuando salga una nueva versión estable: `.\IstarClaw-Launcher.ps1 -Update`.

## Referencias

- `docs/opencode/architecture.md` — componentes y flujo de inicio.
- `docs/opencode/launcher.md` — comandos y recuperación.
- `docs/opencode/proxy-solution.md` — dominio fijo y proxy.
- `docs/opencode/diagnostics.md` — errores y bugs upstream.
- `docs/opencode/state.md` — estado actual.
