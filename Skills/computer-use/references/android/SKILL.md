---
name: android-computer-use
description: 'Android computer use for the Istar ecosystem through the android MCP (scrcpy-mcp: 34 tools - image screenshots, tap/swipe/type, apps, ui_find_element, shell, files, clipboard). Use to control, automate or inspect Android devices and emulators; pairs with computer-use for the Windows desktop. Requires scrcpy 4.1 + adb + ffmpeg (installed) and a device with USB debugging enabled.'
---

# Android Computer Use (scrcpy-mcp)

## Stack instalado (2026-09-05)
- **MCP `android`**: `npx -y scrcpy-mcp` (local stdio, config en opencode.json)
- **scrcpy 4.1** (winget Genymobile.scrcpy) — input 10-50x más rápido, screenshots ~33ms
- **adb** (platform-tools) en PATH
- **ffmpeg 9.0.1** — requerido para decodificar el stream de video scrcpy
- `SCRCPY_SERVER_PATH` apunta al binario de winget (ver opencode.json → mcp.android.environment)

## Flujo canónico (fast path)
1. `device_list` → serial del dispositivo (auto-detecta si hay 1 solo)
2. `start_session` → activa protocolo binario scrcpy (OBLIGATORIO para velocidad)
3. `screenshot` → devuelve imagen real al modelo (no file path)
4. `ui_find_element` (text/resource-id/class) → devuelve coordenadas de tap
5. `tap`/`swipe`/`input_text`/`key_event` → actuar
6. Repetir 3-5 en loop hasta objetivo cumplido (verificación visual igual que computer-use)
7. `stop_session` al terminar

## Tools clave (34 total)
| Categoría | Tools |
|-----------|-------|
| Visión | `screenshot` (imagen inline), `screen_record_start/stop` |
| Input | `tap`, `swipe`, `long_press`, `drag_drop`, `input_text`, `key_event`, `scroll` |
| Apps | `app_start` (+pkg = force-stop primero), `app_stop`, `app_install`, `app_list`, `app_current` |
| UI | `ui_dump` (XML jerarquía), `ui_find_element` (→ coordenadas) |
| Shell/Files | `shell_exec`, `file_push`, `file_pull`, `file_list` |
| Clipboard | `clipboard_get/set` (scrcpy bypass Android 10+) |
| Panel/rotación | `rotate_device`, `expand_notifications/settings` (requieren sesión) |

## Reglas
- Sin `start_session` activo todo cae a ADB (~500ms screenshot, ~300ms tap) — funciona pero lento.
- `clipboard_get/set` SIN sesión falla o es poco confiable en Android 10+.
- Varios dispositivos → pasar `serial` explícito o `ANDROID_SERIAL`.
- Dispositivo debe estar en `device` (no `unauthorized`) — verificar con `adb devices`.
- `shell_exec` ejecuta comandos arbitrarios: mismo cuidado que bash en el host.
- Emulador Android SDK (AVD) usa `emulator-5554` como serial; funciona igual que físico.
- **Accesibilidad > píxeles**: prefiere `ui_find_element`/`ui_dump` (bounds exactos) sobre coordenadas estimadas por visión; los bounds ya están en el espacio del display actual.
- **Rotación**: tras `rotate_device`, rehacer `screenshot` + `ui_dump` antes de tocar; las coordenadas previas quedan inválidas (el espacio de coordenadas rota con la pantalla).
- **Esperar a que la UI cambie**: tras `tap`/`swipe`, re-consultar `ui_dump`/`screenshot` hasta ver el texto o id esperado, con timeout (5-10 s), en vez de un sleep fijo.
- **Confirmar app**: `app_current` antes de acciones destructivas; en multi-display (DeX) `uiautomator dump` dumpea la ventana enfocada, no "el teléfono".
- **FLAG_SECURE**: screenshot negro no significa app colgada; `ui_dump` sigue funcionando.
- **Texto por `shell_exec`**: `adb shell input text` escapa espacios como `%s` y falla con no-ASCII; usar `input_text` del MCP (o clipboard/IME tipo ADBKeyboard), no `adb shell input text`.

## Troubleshooting
- `unauthorized` → aceptar prompt RSA en el dispositivo; si no aparece: revocar autorizaciones USB y reconectar.
- `start_session` falla → verificar `SCRCPY_SERVER_PATH` (opencode.json) y ffmpeg en PATH.
- Panels no expanden → falta sesión activa.

## Verificado en vivo (2026-09-05)
- Handshake JSON-RPC OK; `device_list` detectó Samsung SM-G996U (Android 14, serial RFCR10EAGWR) por USB.
