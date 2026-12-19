---
name: system-admin
description: 'Windows and Linux system administration. Use for services, scheduled tasks, registry, firewall, users and permissions, or system configuration. Defines safe commands and patterns.'
license: MIT
---

# System Admin Workflow

Skill para tareas de administracion del sistema. Protocolo: inspeccionar → respaldar → cambiar una cosa → verificar → registrar rollback.

## Cuando usar

- Gestionar servicios (Windows) o units (Linux)
- Crear/modificar tareas programadas o timers
- Modificar registry o archivos de configuracion de forma segura
- Configurar firewall
- Gestionar usuarios, grupos y permisos
- Configurar variables de entorno
- Diagnosticar red (puertos, DNS, conectividad)
- Limpiar disco y procesos

No usar para escribir un script completo (skill shell) ni para operar una GUI nativa (skill computer-use).

## Windows — PowerShell

### Regla base: cmdlet dedicado > CIM > WMI

```powershell
# Preferir el cmdlet dedicado
Get-Service -Name "Spooler"
Get-Process -Name "explorer"

# CIM para lo que no tiene cmdlet
Get-CimInstance -ClassName Win32_Service -Filter "Name='Spooler'"
Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = "notepad.exe" }

# Get-WmiObject esta obsoleto: no usarlo en codigo nuevo
```

### Servicios

```powershell
Get-Service -Name "ServiceName" | Format-List Name, Status, StartType
sc.exe qc "ServiceName"          # binario, cuenta, dependencias
Get-CimInstance Win32_Service -Filter "Name='ServiceName'" | Select-Object StartName, StartMode
Stop-Service -Name "ServiceName"  # sin -Force si se puede
Start-Service -Name "ServiceName"
Set-Service -Name "ServiceName" -StartupType Automatic
Restart-Service -Name "ServiceName"
```

- Revisar `Get-Service -DependentServices` antes de parar.
- `-Force` solo con confirmacion: termina el servicio y sus procesos.
- Cambios de cuenta de servicio: minimo privilegio (cuenta virtual, gMSA o usuario dedicado), no LocalSystem por defecto.
- Verificar despues: estado `Running`, evento en `Get-WinEvent -LogName System`, y que la app dependiente siga funcionando.

### Tareas programadas

```powershell
Get-ScheduledTask -TaskName "TaskName" | Format-List
Export-ScheduledTask -TaskName "TaskName" | Out-File "$env:TEMP\TaskName.xml"  # backup/rollback

$action = New-ScheduledTaskAction -Execute "pwsh.exe" -Argument "-NoProfile -File <ruta>\script.ps1"
$trigger = New-ScheduledTaskTrigger -Daily -At 3am
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable
Register-ScheduledTask -TaskName "TaskName" -Action $action -Trigger $trigger -Settings $settings -User "NT AUTHORITY\SYSTEM"
```

- `-RunLevel Highest` solo si la tarea lo necesita; si no, minimo privilegio.
- `-StartWhenAvailable` recupera la ejecucion si la maquina estaba apagada.
- Verificar con `Get-ScheduledTaskInfo -TaskName "TaskName"` (LastTaskResult, NextRunTime) y `Start-ScheduledTask`.
- Rollback: `Unregister-ScheduledTask -TaskName "TaskName" -Confirm:$false` y reimportar el XML.

### Registry (backup exacto)

```powershell
# 1. Backup de la clave exacta
reg export "HKLM\Software\Key" "$env:TEMP\key-backup.reg" /y

# 2. Cambio puntual
Set-ItemProperty -Path "HKLM:\Software\Key" -Name "ValueName" -Value "NewValue" -Type String

# 3. Verificar
Get-ItemProperty -Path "HKLM:\Software\Key" -Name "ValueName"

# 4. Rollback si falla
reg import "$env:TEMP\key-backup.reg"
```

- Preferir GPO, CSP o la UI del fabricante antes de editar el registry.
- Nunca editar un arbol amplio (`HKLM\Software`) sin backup y motivo.
- `reg save`/`reg restore` para una subclave completa; `reg export`/`reg import` para texto.
- Un cambio en registry no aplica a procesos abiertos: reiniciar el servicio o la sesion y verificar.

### Firewall

```powershell
Get-NetFirewallProfile | Format-Table Name, Enabled, DefaultInboundAction
New-NetFirewallRule -DisplayName "Name" -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8080 -Profile Domain,Private
Get-NetFirewallRule -DisplayName "Name" | Get-NetFirewallPortFilter
Remove-NetFirewallRule -DisplayName "Name"
```

- Acotar con `-Profile`, `-RemoteAddress`, `-Program` en vez de abrir el puerto a todo.
- No desactivar el firewall para "probar": crear una regla temporal y borrarla.
- Respaldo: exportar las reglas (`Get-NetFirewallRule | Export-Csv`) o `netsh advfirewall export "<archivo>"`.

### Usuarios y permisos

```powershell
$pw = Read-Host "Password" -AsSecureString
New-LocalUser -Name "username" -Password $pw
Add-LocalGroupMember -Group "Administrators" -Member "username"
Get-LocalUser | Format-Table Name, Enabled, LastLogon
Get-LocalGroupMember -Group "Administrators"
```

- Nunca contraseñas en texto plano en la linea de comandos ni en el historial.
- Administrador solo si hace falta; preferir grupos especificos.
- Antes de `icacls`, leer la ACL actual (`icacls "<ruta>"`), guardar copia y aplicar cambios puntuales.

### Variables de entorno

```powershell
[Environment]::SetEnvironmentVariable("VAR", "value", "User")  # "Machine" solo si es del sistema
[Environment]::GetEnvironmentVariable("VAR", "User")
```

- Los procesos abiertos no ven el cambio: reiniciar el proceso o notificar `WM_SETTINGCHANGE`.

### Diagnostico de red

```powershell
Test-NetConnection -ComputerName "host" -Port 443
Resolve-DnsName "domain.com"
Get-NetTCPConnection -State Listen | Where-Object LocalPort -eq 8080
```

### winget y estado deseado

```powershell
winget export -o "$env:TEMP\packages.json"                    # capturar estado actual
winget configure -f configuration.winget                       # aplicar YAML declarativo (DSC)
winget configure export -o "$env:TEMP\configuration.winget"   # capturar para re-aplicar
```

- `winget configure` es idempotente: util para reconstruir o comparar el estado de la maquina.

## Linux — bash

### Servicios (systemd)

```bash
systemctl status service
sudo systemctl start service
sudo systemctl stop service
sudo systemctl restart service
sudo systemctl enable --now service
systemctl cat service              # unit efectiva
sudo systemctl edit service       # drop-in en /etc/systemd/system/<unit>.d/
sudo systemctl daemon-reload      # despues de editar units
systemctl show service            # propiedades
journalctl -u service -n 100 --no-pager
```

- No editar units de `/usr/lib/systemd/system/`: usar drop-ins con `systemctl edit`.
- Validar con `systemd-analyze verify <unit>`.
- `mask` solo con intencion: impide arrancar el servicio.

### Timers (preferidos sobre cron para jobs del sistema)

```ini
# /etc/systemd/system/backup.timer
[Unit]
Description=Backup diario

[Timer]
OnCalendar=daily
Persistent=true
RandomizedDelaySec=10m

[Install]
WantedBy=timers.target
```

```bash
systemctl list-timers --all
sudo systemctl enable --now backup.timer
```

- `Persistent=true` recupera la ejecucion si la maquina estaba apagada.
- El servicio asociado (`backup.service`) hace el trabajo; el timer solo lo agenda.
- Verificar: `systemctl list-timers`, `journalctl -u backup.service`.

### Hardening basico de un service unit

```ini
[Service]
User=backup
NoNewPrivileges=true
ProtectSystem=strict
ProtectHome=true
PrivateTmp=true
ReadWritePaths=/var/backups
```

```bash
systemd-analyze verify backup.service
sudo systemctl restart backup.service && journalctl -u backup.service -n 20
```

### Firewall (ufw / nftables)

```bash
sudo ufw status verbose
sudo ufw allow 8080/tcp
sudo ufw delete allow 8080/tcp
```

- Reglas acotadas por interfaz, origen o aplicacion cuando se pueda.

### Usuarios

```bash
sudo useradd -m -s /bin/bash username
sudo usermod -aG sudo username
sudo passwd username
sudo visudo            # editar sudoers solo con visudo
id username
```

## Windows vs Linux (deltas)

| Area | Windows | Linux |
|---|---|---|
| Servicios | `Get-Service`, `sc.exe` | `systemctl`, `journalctl` |
| Tareas | Programador de tareas | systemd timers / cron |
| Config | Registry, GPO | archivos en `/etc`, drop-ins |
| Firewall | `Get-NetFirewall*` | ufw / nftables |
| Elevacion | UAC / sesion admin | sudo / polkit |
| Logs | Event Viewer, `Get-WinEvent` | journald, `/var/log` |
| Paquetes | winget / MSIX | apt / dnf / pacman |
| Rutas | `\`, case-insensitive | `/`, case-sensitive |

## Reglas de seguridad

- **Backup antes de modificar:** exportar registry o config antes de cambiar.
- **Reversible:** todo cambio con plan de rollback probado.
- **Documentar:** que se cambio, por que y como revertir (reporte de la sesion o changelog del proyecto).
- **Permisos:** operaciones con sudo/admin explicitas y solo las que lo necesitan.
- **Un cambio a la vez:** si algo falla, se sabe cual fue.
- **Sin secretos en logs ni historial:** usar `Read-Host -AsSecureString` o un gestor de secretos.
