---
name: android-modding
description: 'Android modding lab: root (Magisk, KernelSU/Next, APatch), bootloader unlock, boot/init_boot patching, partitions and OTA (payload.bin, super, AVB), Magisk/Zygisk/Xposed (Vector) modules, Play Integrity and hiding (SUSFS, Zygisk Next, TrickyStore, PIF), ROMs/GSI/TWRP, APK reversing (apktool/jadx) and Frida instrumentation. Use when asked to root, unlock, flash, unbrick, pass Play Integrity, write Android modules, analyze APKs or instrument Android apps. Not for driving Android apps through their UI (use computer-use). Repo: Istardroid (sibling repo, located via $env:ISTARDROID_DIR).'
---

# Android Modding (Istardroid)

Laboratorio en el repo sibling Istardroid, localizado con `$env:ISTARDROID_DIR`. Toolkit instalado en esa copia, pero **reverificar antes de usarlo** (no asumir el estado de esta máquina): `pwsh -File "$env:ISTARDROID_DIR\scripts\Get-AndroidDevice.ps1"`, `adb devices` y `adb shell getprop ro.build.version.sdk`.

Las versiones de este ecosistema caducan en semanas. Antes de fijar una versión, comprobar el release real del proyecto y `$env:ISTARDROID_DIR\docs\00-INDEX.md` (pines del repo); si discrepan, gana el release publicado.

## Antes de tocar nada

0. Fija la ubicación de tu copia local del repo (sin esto, los comandos de abajo fallan o apuntan a un repo equivocado): `$env:ISTARDROID_DIR = "<ruta a tu copia local de Istardroid>"` (PowerShell).
1. `pwsh -File "$env:ISTARDROID_DIR\scripts\Get-AndroidDevice.ps1"` — identidad, slot, estado de bootloader, root.
2. `pwsh -File "$env:ISTARDROID_DIR\scripts\Test-DeviceReadiness.ps1"` — gate previo a cualquier operación destructiva (batería ≥50 % por defecto).
3. Leer `$env:ISTARDROID_DIR\docs\00-INDEX.md` para la matriz de decisión y las versiones pinneadas.
4. Tener la imagen stock del build **exacto** y un backup antes de tocar el equipo.

## Reglas duras

- **Sin dispositivo conectado no se asume hardware.** `adb devices` vacío ⇒ documentar/descargar, jamás inventar props.
- **Nunca flashear sin imagen stock del build exacto + backup** de `boot`/`init_boot`/`vbmeta`/`persist`.
- **Verificar modelo y región** (`ro.product.device`, `ro.build.fingerprint`, `ro.csc.sales_code`) antes de cualquier flash: cruzarlos brickea.
- **Verificar el slot activo antes de escribir**: `fastboot getvar current-slot`. Flashear el slot equivocado deja el equipo sin arranque hasta recuperación.
- **Verificar hash** (SHA-256) de cada imagen antes de flashear y del backup después de crearlo.
- **Systemless siempre.** Nunca modificar `/system` de forma permanente.
- **Un cambio por iteración**: módulo → reboot → verificar → siguiente.
- Operaciones críticas (unlock, flash de super/vbmeta, wipe, EDL, relock) requieren confirmación explícita del usuario.
- **Nunca relockear** con particiones modificadas: el equipo deja de arrancar y algunos OEM no lo recuperan.
- Ética: solo equipos propios o con autorización. Nada de FRP/cuentas de terceros ni tools de fraude.

## Árbol de decisión por estado del equipo

| Estado observado | Siguiente paso | Límite |
|------------------|----------------|--------|
| `adb devices` responde y Android arranca | Identificar con `Get-AndroidDevice.ps1`; si no hay root, elegir framework (abajo) | Nada destructivo sin backup |
| Bootloader bloqueado, desbloqueable | Unlock con confirmación explícita → parchear `init_boot`/`boot` → flashear | **Borra todos los datos**; Samsung dispara Knox (irreversible); Xiaomi impone espera |
| Bootloader bloqueado, sin camino oficial | No hay root permanente: Shizuku (nivel ADB) o root temporal GhostLock/DirtyFrag solo si el build vulnerable coincide | No permite flashear ROM/recovery; parcheado desde 2026-11-05 |
| Bootloader desbloqueado, sin root | Elegir framework por kernel (abajo) y parchear | Verificar slot antes de flashear |
| Rooted, entra en bootloop | Desactivar módulos; si no, escalera de unbrick | Un cambio por iteración |
| Solo entra a fastboot | `fastboot flash` de la partición stock tocada | Build exacto |
| Solo entra a Download mode (Samsung) | Odin con firmware oficial (`AP/BL/CP/CSC`) | `HOME_CSC` conserva datos; Knox no se restaura |
| Pantalla negra, el PC lo detecta como Qualcomm 9008 | EDL: último recurso | Loader firmado del modelo; a menudo exige cuenta autorizada |
| No enciende ni lo detecta el PC | Cargar 30 min; probar otro cable/puerto | Si sigue, hardware o servicio técnico |

## Elegir framework de root

`adb shell uname -r` decide. GKI 2.0 = kernel 5.10+ con etiqueta `-android12-` o posterior.

| Caso | Elección | Motivo |
|------|----------|--------|
| GKI 2.0 y quieres OTA sin reflashear | **KernelSU Next (LKM)** | El LKM se instala en el slot inactivo; kernels 4.4–6.18 |
| GKI 2.0 y quieres máxima compatibilidad de módulos/Zygisk | **Magisk v31.x** | Zygisk integrado; la mayor comunidad |
| Samsung con Knox | **Magisk** | KSU/APatch no cubren Knox; Knox se dispara igual |
| No GKI (<5.10), ARM64, `CONFIG_KALLSYMS=y` | **APatch** | Parchea solo `boot.img`, kernels 3.18–6.12 |
| No GKI y sin `KALLSYMS` | **Magisk** | Funciona en cualquier kernel |
| Android 17 (kernel 6.18) | **Magisk v31.x** (Zygisk desde v31.0) o **KSU-Next LKM** `android17-6.18` | APatch no soporta >6.12 |
| Emulador x86_64 | KSU/KSU-Next o Magisk | APatch es solo ARM64 |

Versiones de referencia (verificar release antes de descargar): Magisk v31.1 stable (2026-10-25; Android 7+), KernelSU v3.3.1, KernelSU Next v3.4.2, APatch 11289. Magisk v31.1 **eliminó el ocultamiento de la app y los prompts de root**: el acceso se concede de antemano en la pestaña Superuser.

## Flujo Magisk: parchear la imagen correcta

1. Extraer la imagen del build exacto desde el zip **full OTA** (un incremental no sirve sin las imágenes base):
   `& "$env:ISTARDROID_DIR\scripts\Expand-AndroidOta.ps1" -Payload <payload.bin> -Partitions init_boot,vbmeta`
2. Cruzar `ro.build.fingerprint` del payload con el del equipo.
3. Inspeccionar la imagen: `& "$env:ISTARDROID_DIR\scripts\Get-BootImageInfo.ps1" -Image <init_boot.img>`.
4. En el teléfono: Magisk → Instalar → «Seleccionar y parchear un archivo» → `magisk_patched-*.img`.
5. Traerla y flashear al slot activo: `adb pull /sdcard/Download/magisk_patched-*.img .` · `adb reboot bootloader` · `fastboot getvar current-slot` · `fastboot flash init_boot .\magisk_patched-*.img` · `fastboot reboot`.
6. Verificar: `adb shell su -c id` → `uid=0(root)` y `adb shell getprop sys.boot_completed` → `1`.

Qué imagen parchear (depende de cómo **se lanzó** el equipo, no de la versión que corre hoy):

| Situación | Imagen |
|-----------|--------|
| Firmware con `init_boot.img` (lanzado con Android 13+) | `init_boot` |
| Lanzado con Android 12 o antes (aunque se haya actualizado) | `boot` |
| Ramdisk en `vendor_boot` (pocos equipos) | `vendor_boot` (Magisk ≥ v30.6) |
| Sin ramdisk en ninguna boot image | `recovery` |

## Flujo KernelSU Next (LKM)

1. `adb shell uname -r` → elegir el `.ko` que coincide exactamente (`aarch64_android<ver>-<kernel>.ko`).
2. Con el manager de KSU-Next: instalar el LKM y parchear `init_boot` (o `boot`) desde la app.
3. Flashear al slot activo y verificar con `su -c id`.
4. SUSFS solo con kernel parcheado con SUSFS: GKI v2.4.0 (nov 2026) exige manager ≥32620; ramas no-GKI congeladas en v1.5.5.

## OTA y preservación de root

- A/B: la OTA escribe en el **slot inactivo**. Antes de reiniciar, reinstalar root en ese slot («Install to inactive slot» en Magisk; equivalente en KSU).
- Nunca flashear a mano un `init_boot` parcheado viejo sobre firmware nuevo: el ramdisk y la AVB no coinciden.
- OTA incremental: exige las imágenes base exactas (`payload-dumper-go -old <base>`). La OTA completa es más simple y segura.
- Después de cada OTA: re-parchear root, reactivar módulos de uno en uno y revalidar la cadena de integridad.

## Integridad y ocultamiento (orden de la pila)

Semántica oficial en Android 13+: **BASIC** no exige bootloader bloqueado; **DEVICE** exige veredicto de verified boot respaldado por hardware (bootloader bloqueado, imagen certificada); **STRONG** añade parche de seguridad reciente en todas las particiones (≤1 año). En un bootloader desbloqueado, DEVICE/STRONG solo se sostienen con un keybox no revocado y eso es efímero.

Orden de instalación (una capa a la vez, reboot y verificación entre cada una):

1. Framework de root (Magisk / KSU-Next / APatch).
2. Proveedor Zygisk: **Zygisk Next** (v1.5.3, nov 2026) **o** ReZygisk v1.0.0 **o** NeoZygisk v2.4. Nunca dos a la vez; en Magisk desactivar el Zygisk integrado.
3. Ocultamiento kernel: **SUSFS** (solo familia KSU; no existe para Magisk/APatch).
4. Ocultamiento userspace: deny-list del manager, Shamiko o el modo equivalente de Zygisk Next (desde 1.3.0 integra gran parte de Shamiko), HMA para ocultar apps.
5. Spoofer de fingerprint: **PlayIntegrityFix** (fork KOWX712) o PlayIntegrityFork (osm0sis, orientado a veredictos legacy).
6. Atestación: **TrickyStore** + keybox **o** alternativas (TEESimulator, TrickyStoreOSS, Oh My Keymint). TrickyStore es closed source desde 1.1.0.

Reglas de integridad:

- No hay pase garantizado: Google revoca keyboxes en tandas (rotación de provisioning de abril 2026) y redefine los veredictos.
- Un keybox público filtrado está shadowbanned de fábrica: da DEVICE, no STRONG, y será revocado.
- No mezclar dos spoofers de fingerprint ni dos implementaciones Zygisk.
- No spamear checks: verificar solo al cambiar algo (Play Integrity API Checker o Play Store → Verify integrity).
- No construir dependencia crítica (banco) sobre esto: si una app exige STRONG, la respuesta fiable es otro teléfono sin modificar.

## Módulos

- Magisk: viven en `/data/adb/modules/<id>`. Para desactivar en un bootloop, crear el archivo `disable` en esa carpeta desde ADB/TWRP; rescate nuclear: `adb shell magisk --remove-modules` (borra y reinicia).
- Familia KSU: sistema de metamódulos; muchos módulos Magisk que montan `/system` necesitan un metamódulo. No ejecutar Magisk y módulos de KSU a la vez: el FAQ de KSU documenta el conflicto.
- Módulos Zygisk: requieren un proveedor Zygisk instalado y activo.
- Xposed: **Vector** v2.2 (fork de LSPosed, Android 8.1–17) o LSPosed 2.x (closed source). Uno solo a la vez; activar módulos con scope estrecho.
- Scaffold: `& "$env:ISTARDROID_DIR\scripts\New-AndroidModule.ps1" -Name <x> -Description "<...>" -Zygisk`.

## Particiones, AVB y extracción de OTA

- `init_boot` existe en equipos **lanzados** con Android 13+; los actualizados conservan su layout original.
- Android 15+ puede traer páginas de 16 KB: verificar que kernel, recovery y módulos lo soportan.
- `super` es dinámico: extraer particiones lógicas del payload; no redimensionar a mano.
- `vbmeta` lleva los descriptores AVB: guardar el original y tocarlo solo si el procedimiento exacto del equipo lo pide (`--disable-verity --disable-verification` rompe dm-verity).
- payload-dumper-go 2.1.0 (2026-09-23): `-l` lista particiones, `-p` selecciona, `-o` salida, `-old` base para incrementales, regenera hash tree y FEC de dm-verity. Las imágenes con `-no-fec` **no** se flashean.
- OTA con `payload.bin` en el zip: el dumper lo lee in place.

## Desbloqueo del bootloader

`fastboot flashing unlock` (o `fastboot oem unlock` en equipos viejos), tras habilitar «OEM unlocking» en opciones de desarrollador. Samsung no usa fastboot: Download mode + Odin; el unlock oficial exige mantener pulsado y **dispara Knox**. El unlock siempre borra datos; en Xiaomi hay espera de 168–360 h y cupo anual, y OnePlus exige «Deep Testing». Consultar `$env:ISTARDROID_DIR\docs\14-estado-por-fabricante.md` antes de prometer que un equipo se puede desbloquear.

Root temporal (bootloader bloqueado): GhostLock (CVE-2026-43499, carrera futex; puede reiniciar o panicar) y DirtyFrag (CVE-2026-43284, page-cache write; necesita módulo KMI-compatible). Solo en builds vulnerables que coincidan exactamente (parche < 2026-11-05); no permite flashear ni sobrevive a un reboot completo. Verificar perfil del build exacto, nunca «el más cercano».

## Escalera de unbrick (de menor a mayor riesgo)

1. Reiniciar y esperar 10 minutos (primer boot tras wipe es lento).
2. Verificar detección: `adb devices`, `fastboot devices`; cable USB de datos, sin hub.
3. Desactivar módulos conflictivos si hay ADB (`/data/adb/modules/<id>/disable`).
4. Flashear la imagen stock de la partición tocada (`boot`/`init_boot`).
5. Firmware completo del build exacto (fastboot / Odin / MiFlash).
6. Wipe de datos (`fastboot -w`) si el usuario acepta.
7. EDL / MSM Tool / BROM: último recurso. Requiere loader firmado del modelo y a veces cuenta autorizada; que aparezca 9008 solo prueba que el USB enumera, no que sea reparable.

Qué NO hacer: firmware de otro modelo/región «para probar», relockear con particiones modificadas, tools de «unbrick universal», interrumpir un flasheo, borrar `persist`/`modemst`/`efs` sin backup. Documentación completa: `$env:ISTARDROID_DIR\docs\09-recuperacion-brick.md`.

## Reversing APK

1. **Leer lógica**: `jadx -d out/ <app.apk>` o `jadx-gui` (jadx 1.5.7, nov 2026). Maneja APK, DEX, AAB, XAPK.
2. **Recursos y bytecode exacto**: `apktool d <app.apk> -o out/` (apktool 3.0.3; ≥3.0.2 corrige CVE-2026-39973). Rebuild: `apktool b out/ -o rebuilt.apk`, luego `zipalign` + `apksigner`.
3. **Nativo**: jadx/apktool no decompilan `.so`; usar Ghidra/IDA o instrumentar con Frida.
4. **Dinámico**: `frida-server` arm64 de la **misma versión** que el cliente host (línea 17.x; el repo pinnea 17.24.3 en `$env:ISTARDROID_DIR\docs\08-frida-instrumentacion.md`), subido a `/data/local/tmp` y ejecutado como root. Luego `frida -U -f <pkg> -l hook.js`.
5. Solo apps propias, open source o con autorización.

## Rutas rápidas

| Necesidad | Comando |
|-----------|---------|
| Extraer imágenes de OTA | `& "$env:ISTARDROID_DIR\scripts\Expand-AndroidOta.ps1" -Payload <payload.bin> -Partitions boot,init_boot,vbmeta` |
| Info de boot.img | `& "$env:ISTARDROID_DIR\scripts\Get-BootImageInfo.ps1" -Image <init_boot.img>` |
| Backup particiones | `& "$env:ISTARDROID_DIR\scripts\Backup-Partitions.ps1"` (requiere root) |
| Backup pre-flash completo | `& "$env:ISTARDROID_DIR\scripts\backup-pre-flash.ps1"` |
| Scaffold de módulo | `& "$env:ISTARDROID_DIR\scripts\New-AndroidModule.ps1" -Name <x> -Description "<...>" -Zygisk` |
| Reinstalar toolkit | `& "$env:ISTARDROID_DIR\scripts\Install-Toolkit.ps1" -Force` |
| PATH de herramientas | `$env:PATH = "$env:ISTARDROID_DIR\tools\bin;$env:PATH"` |

## Documentación del repo

`$env:ISTARDROID_DIR\docs\00-INDEX.md` es el índice: `01-desbloqueo-bootloader.md` · `02-frameworks-root.md` · `03-integridad-y-ocultamiento.md` · `04-particiones-e-imagenes.md` · `05-modulos-zygisk-xposed.md` · `06-roms-gsi-recovery.md` · `07-reversing-apk.md` · `08-frida-instrumentacion.md` · `09-recuperacion-brick.md` · `10-seguridad-legal.md` · `12-diagnostico-universal.md` · `13-tecnicas-por-plataforma.md` · `14-estado-por-fabricante.md`.

## Verificación

V1 herramienta responde · V2 script parsea · V3 dry-run · V4 hash de imagen · V5 `sys.boot_completed=1` tras flash · V6 la funcionalidad (root, módulo, integridad) funciona. Nunca declarar éxito por el log de `fastboot`.
