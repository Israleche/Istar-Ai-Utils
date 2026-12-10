# Solución permanente: proxy inverso con dominio fijo

Fuente canónica: `docs/index.md`

## Problema de origen

- `localStorage` está aislado por origen completo (`protocolo + hostname + puerto`).
- Cambiar de `http://127.0.0.1:4096` a `http://127.0.0.1:3150` separa datos del navegador.
- El puerto `4096` tiene entrada TCP zombie irrecuperable sin admin + reinicio.
- Si el launcher elige puertos alternativos (`3151`, `3152`, ...), el origen cambia y `localStorage` se fragmenta.
- El sidebar de OpenCode web puede aparecer vacío si el origen no coincide con el origen donde se guardaron los datos.

## Solución implementada

Proxy inverso local con dominio fijo para desacoplar la URL pública del puerto real.

### 1. Dominio local fijo

- Entrada en `C:\Windows\System32\drivers\etc\hosts`:
  - `127.0.0.1 opencode.localhost`
- `opencode.localhost` resuelve a `127.0.0.1` sin dependencias externas.
- Esta entrada es permanente y sobrevive a reinicios de Caddy/OpenCode.

### 2. Proxy Caddy

- Config: `C:\Users\isral\AppData\Roaming\Caddy\Caddyfile`
- Contenido:

  ```
  http://opencode.localhost {
      reverse_proxy 127.0.0.1:3150
  }
  ```

- Caddy escucha en `opencode.localhost` y reenvía a `127.0.0.1:3150`.
- Si el puerto interno cambia, solo hay que actualizar el Caddyfile.

### 3. Inicio automático de Caddy

- Acceso directo en `C:\Users\isral\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup\Caddy Reverse Proxy.lnk`
- El launcher también inicia Caddy automáticamente antes de OpenCode web.

### 4. Launcher actualizado

- URL pública fija: `http://opencode.localhost/`
- Puerto interno real: `3150` (sin cambios)
- OpenCode web expuesto siempre en el mismo origen, sin importar el puerto interno.

## Estado de la solución

| Componente | Estado | Detalle |
|------------|--------|---------|
| Entrada hosts | ✅ | `opencode.localhost` → `127.0.0.1` |
| Caddy | ✅ Instalado | v2.11.4 (scoop) |
| Caddy config | ✅ Activa | `C:\Users\isral\AppData\Roaming\Caddy\Caddyfile` |
| Proxy HTTP | ✅ HTTP 200 | `http://opencode.localhost/` |
| API sesiones por proxy | ✅ HTTP 200 | `http://opencode.localhost/session` |
| Auto-inicio Windows | ✅ | Acceso directo en Startup |
| Launcher | ✅ Integrado | Inicia Caddy antes que OpenCode |
| OpenCode web | ✅ HTTP 200 | Sigue en puerto interno `3150` |

## Ventajas

- Origen 100% estable (`opencode.localhost`) sin depender del puerto.
- `localStorage` se mantiene consistente entre sesiones.
- Si el puerto interno cambia (`3151`, `3152`...), el usuario sigue viendo `opencode.localhost`.
- No requiere WSL ni cambios en OpenCode.
- No requiere reiniciar Windows (a diferencia de liberar el puerto 4096).
- Caddy se inicia automáticamente con Windows.

## Comandos útiles

```powershell
# Verificar proxy
Invoke-WebRequest -Uri 'http://opencode.localhost/' -UseBasicParsing

# Iniciar Caddy manualmente
caddy start --config 'C:\Users\isral\AppData\Roaming\Caddy\Caddyfile'

# Detener Caddy
caddy stop --config 'C:\Users\isral\AppData\Roaming\Caddy\Caddyfile'

# Ver procesos de Caddy
Get-Process caddy -ErrorAction SilentlyContinue

# Verificar resolución DNS local
Resolve-DnsName opencode.localhost -Type A
```

## Troubleshooting

### Caddy no inicia

1. Verificar que el acceso directo en Startup apunte a `C:\Users\isral\scoop\shims\caddy.exe`.
2. Verificar que el archivo `C:\Users\isral\AppData\Roaming\Caddy\Caddyfile` exista.
3. Iniciar manualmente: `caddy start --config 'C:\Users\isral\AppData\Roaming\Caddy\Caddyfile'`.

### opencode.localhost no resuelve

1. Verificar entrada en `C:\Windows\System32\drivers\etc\hosts`.
2. Debe contener: `127.0.0.1 opencode.localhost`.
3. Reiniciar Caddy después de modificar hosts.

### Puerto 3150 ocupado

1. El launcher busca automáticamente puertos alternativos en el rango 3150-3160.
2. Si no hay puertos libres, cerrar instancias previas de OpenCode web.
3. Reiniciar desde el launcher con `-RestartWeb`.

## Referencias

- `docs/opencode/architecture.md` — componentes.
- `docs/opencode/launcher.md` — comandos y recuperación.
- `docs/opencode/opencode-web.md` — configuración de OpenCode.
- `docs/opencode/setup-permanente.md` — auto-inicio completo.
- `docs/opencode/diagnostics.md` — errores observados.
- `docs/opencode/state.md` — estado actual.
