---
name: android-modding
description: 'Android modding lab: root (Magisk, KernelSU/Next, APatch), bootloader unlock, boot/init_boot patching, partitions and OTA (payload.bin, super, AVB), Magisk/Zygisk/Xposed (Vector) modules, Play Integrity and hiding (SUSFS, Zygisk Next, TrickyStore, PIF), ROMs/GSI/TWRP, APK reversing (apktool/jadx) and Frida instrumentation. Use for any request to root, unlock, flash, unbrick, pass Play Integrity, write modules, analyze APKs or instrument Android apps. Repo: Istardroid (sibling repo, located via $env:ISTARDROID_DIR).'
---

# Android Modding (Istardroid)

Laboratorio en el repo sibling Istardroid, localizado con la variable de entorno `ISTARDROID_DIR`. Toolkit instalado — reverificar antes de usarlo (no asumir estado de esta máquina): `pwsh -File "$env:ISTARDROID_DIR\scripts\Get-AndroidDevice.ps1"`, `adb devices` y `adb shell getprop ro.build.version.sdk`.

## Antes de tocar nada

0. Fija la ubicación de tu copia local del repo (sin esto, los comandos de abajo fallan o apuntan a un repo equivocado):
   `$env:ISTARDROID_DIR = "<ruta a tu copia local de Istardroid>"` (PowerShell; ajústala si el repo se mueve).
1. `pwsh -File "$env:ISTARDROID_DIR\scripts\Get-AndroidDevice.ps1"` — identidad, slot, estado de bootloader, root.
2. `pwsh -File "$env:ISTARDROID_DIR\scripts\Test-DeviceReadiness.ps1"` — gate previo a cualquier operación destructiva.
3. Leer `docs/00-INDEX.md` del repo Istardroid para la matriz de decisión y las versiones pinneadas.

## Reglas duras

- **Sin dispositivo conectado no se asume hardware.** `adb devices` vacío ⇒ documentar/descargar, jamás inventar props.
- **Nunca flashear sin imagen stock del build exacto + backup** de `boot`/`init_boot`/`vbmeta`/`persist`.
- **Verificar modelo y región** (`ro.product.device`, `ro.build.fingerprint`, `ro.csc.sales_code`) antes de cualquier flash: cruzarlos brickea.
- **Systemless siempre.** Nunca modificar `/system` de forma permanente.
- **Un cambio por iteración**: módulo → reboot → verificar → siguiente.
- Operaciones críticas (unlock, flash de super/vbmeta, wipe, EDL, relock) requieren confirmación explícita del usuario.
- Ética: solo equipos propios o con autorización. Nada de FRP/cuentas de terceros ni tools de fraude.

## Rutas rápidas

| Necesidad | Comando |
|-----------|---------|
| Extraer imágenes de OTA | `& "$env:ISTARDROID_DIR\scripts\Expand-AndroidOta.ps1" -Payload staging\ota\payload.bin -Partitions boot,init_boot,vbmeta` |
| Info de boot.img | `& "$env:ISTARDROID_DIR\scripts\Get-BootImageInfo.ps1" -Image staging\images\init_boot.img` |
| Backup particiones | `& "$env:ISTARDROID_DIR\scripts\Backup-Partitions.ps1"` (requiere root) |
| Scaffold de módulo | `& "$env:ISTARDROID_DIR\scripts\New-AndroidModule.ps1" -Name x -Description "..." -Zygisk` |
| Reinstalar toolkit | `& "$env:ISTARDROID_DIR\scripts\Install-Toolkit.ps1" -Force` |
| PATH de herramientas | `$env:PATH = "$env:ISTARDROID_DIR\tools\bin;$env:PATH"` |

## Decisiones rápidas

| Situación | Elección |
|-----------|----------|
| Kernel GKI 5.10+ | KernelSU Next (LKM, OTA sin reflashear) |
| Kernel < 5.10 / no GKI | Magisk (parchear `init_boot` o `boot`) |
| Android 17 (API 37) | Magisk **beta** (Zygisk) o KSU-Next (LKM `android17-6.18`); APatch no soporta 6.18 — snapshot: verificar contra SDK/dispositivo (`adb shell uname -r`, `adb shell getprop ro.build.version.sdk`) y `docs/00-INDEX.md` del repo antes de asumir el pin |
| Apps bancarias | SUSFS + Zygisk Next + PIF + TrickyStore (cadena completa, no un módulo) |
| Bootloader bloqueado | GhostLock (temporal) — verificar perfil del build exacto |

## Documentación del repo

`docs/01` desbloqueo · `02` frameworks root · `03` integridad/ocultamiento · `04` particiones/OTA · `05` módulos · `06` ROMs/GSI/recovery · `07` reversing APK · `08` Frida · `09` unbrick · `10` seguridad/legal.

## Verificación

V1 herramienta responde · V2 script parsea · V3 dry-run · V4 hash de imagen · V5 `sys.boot_completed=1` tras flash · V6 la funcionalidad (root, módulo, integridad) funciona. Nunca declarar éxito por el log de `fastboot`.

