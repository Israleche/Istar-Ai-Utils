---
name: system-admin
description: 'Windows and Linux system administration. Use for services, scheduled tasks, registry, firewall, users and permissions, or system configuration. Defines safe commands and patterns.'
license: MIT
---

# System Admin Workflow

Skill para tareas de administracion del sistema.

## Cuando usar

- Gestionar servicios de Windows (Start/Stop/Restart/Status)
- Crear/modificar scheduled tasks
- Modificar registry de forma segura
- Configurar firewall rules
- Gestionar usuarios y permisos
- Configurar variables de entorno
- Diagnostico de red (ports, DNS, connectivity)
- Cleanup de disco y procesos

## Windows — PowerShell

### Servicios
```powershell
Get-Service -Name "ServiceName"
Start-Service -Name "ServiceName"
Stop-Service -Name "ServiceName" -Force
Restart-Service -Name "ServiceName"
Set-Service -Name "ServiceName" -StartupType Automatic
```

### Scheduled Tasks
```powershell
$action = New-ScheduledTaskAction -Execute "pwsh.exe" -Argument "-File C:\path\script.ps1"
$trigger = New-ScheduledTaskTrigger -Daily -At 3am
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable
Register-ScheduledTask -TaskName "TaskName" -Action $action -Trigger $trigger -Settings $settings -RunLevel Highest
```

### Registry (con backup previo)
```powershell
# Backup antes de modificar
reg export "HKLM\Software\Key" "$env:TEMP\key-backup.reg" /y

# Modificar
Set-ItemProperty -Path "HKLM:\Software\Key" -Name "ValueName" -Value "NewValue" -Type String

# Verificar
Get-ItemProperty -Path "HKLM:\Software\Key" -Name "ValueName"
```

### Firewall
```powershell
New-NetFirewallRule -DisplayName "Name" -Direction Inbound -Action Allow -Protocol TCP -LocalPort 8080
Get-NetFirewallRule -DisplayName "Name"
Remove-NetFirewallRule -DisplayName "Name"
```

### Usuarios y permisos
```powershell
New-LocalUser -Name "username" -Password (ConvertTo-SecureString "pass" -AsPlainText -Force)
Add-LocalGroupMember -Group "Administrators" -Member "username"
Get-LocalUser | Format-Table Name, Enabled, LastLogon
```

### Variables de entorno
```powershell
[Environment]::SetEnvironmentVariable("VAR", "value", "User")  # o "Machine" para system
[Environment]::GetEnvironmentVariable("VAR", "User")
```

### Diagnostico de red
```powershell
Test-NetConnection -ComputerName "host" -Port 443
Resolve-DnsName "domain.com"
Get-NetTCPConnection -State Listen | Where-Object { $_.LocalPort -eq 8080 }
```

### Cleanup de disco
```powershell
# Temp files
Get-ChildItem "$env:TEMP" -Recurse -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

# Procesos zombie
Get-Process | Where-Object { $_.Responding -eq $false } | Stop-Process -Force

# Espacio en disco
Get-PSDrive -PSProvider FileSystem | Format-Table Name, @{N='Used(GB)';E={[math]::Round($_.Used/1GB,1)}}, @{N='Free(GB)';E={[math]::Round($_.Free/1GB,1)}}
```

## Linux — bash

### Servicios (systemd)
```bash
sudo systemctl status service
sudo systemctl start service
sudo systemctl stop service
sudo systemctl restart service
sudo systemctl enable service
sudo systemctl disable service
```

### Firewall (ufw)
```bash
sudo ufw allow 8080/tcp
sudo ufw status verbose
sudo ufw delete allow 8080/tcp
```

### Usuarios
```bash
sudo useradd -m -s /bin/bash username
sudo usermod -aG sudo username
sudo passwd username
```

## Reglas de seguridad

- **Backup antes de modificar:** Siempre exportar registry/config antes de cambiar
- **Testear en un archivo primero:** Si el cambio es system-wide, probar en un caso aislado
- **Reversible:** Todo cambio debe tener un rollback plan
- **Documentar:** Registrar cambios en `memory/decisions_log.md` si son significativos
- **Permisos:** Operaciones que requieren sudo/admin deben ser explicitas
