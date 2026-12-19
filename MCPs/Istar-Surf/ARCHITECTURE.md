# IstarSurf architecture

Local stdio MCP server for computer control: Windows desktop input and capture,
an owned Playwright browser, Android over adb, local media inspection, OCR
grounding and redacted recording utilities. Server id `istar-surf`, Python
package `istar_surf` (`MCPs/Istar-Surf/pyproject.toml:2`, `:20`;
`MCPs/Istar-Surf/istar_surf/identity.py:13-14`).

## 1. Purpose and scope

One local backend that replaces or complements separate Playwright, browse and
computer-use tools with a single consent-gated MCP surface:

- Desktop: targeted Win32 input (`SendInput`), screen-crop and WGC capture,
  UI Automation (`MCPs/Istar-Surf/README.md:3`).
- Browser: ephemeral Chromium session over Playwright, HTTP(S) only.
- Android: device control through the `adb` CLI.
- Media: read-only ffprobe/ffmpeg metadata and frame/audio statistics.
- Vision: optional on-device OCR to locate text when no accessible tree exists.
- Recording: redacted JSONL logs with summary and dry-run replay.

The model is not part of the server; any MCP client drives the loop
(`MCPs/Istar-Surf/docs/comparison.md:51-52`).

## 2. Component map

| Module | Responsibility | Key symbols |
| --- | --- | --- |
| `istar_surf/server.py` | FastMCP instance, all 70 tools, resource and prompt, locks, lifespan | `server = FastMCP(...)` `:281`; `browser_lock`/`desktop_lock` `:302-303`; `_desktop_call` `:466`; `_guarded_action` `:560`; `main` `:1764` |
| `istar_surf/guard.py` | Consent, grants, TTL, budgets, stop flag, audit JSONL | `Guard` `:71`; `Grant` `:52`; `request` `:162`; `check` `:300`; `stop`/`resume` `:369-376`; `is_active` `:382`; `audit` `:423`; `get_guard` `:498` |
| `istar_surf/identity.py` | Identity, env resolution with legacy fallbacks, status/data paths | `SERVER_NAME` `:13`; `env` `:21`; `status_path` `:31`; `legacy_status_path` `:39`; `status_read_paths` `:47`; `data_dir` `:54`; `auto_approve` `:65` |
| `istar_surf/bridge.py` | Local activity status file (no network port) | `ACTIONS` `:28`; `OPERATIONS` `:44`; `CONTROL_RE` `:66`; `publish` `:87`; `read_status` `:125` |
| `istar_surf/desktop.py` | Win32 focus, capture, physical input, client-area geometry, DPI context | `Desktop` `:143`; `screenshot` `:385`; `_send`/`_send_many` `:424-436`; `press_keys` `:477` (shortcut blocklist `:502`); `drag` `:676` |
| `istar_surf/uia.py` | Window-scoped UI Automation on a fresh MTA thread per call | `WindowTarget` `:41`; `Selector` `:47`; `_run` `:366` (MTA `:395`); `wait_for` `:723` |
| `istar_surf/browser.py` | Owned Playwright Chromium session, tabs, dialogs, console, batch | `BrowserSession` `:101`; `_http_url` `:55`; `open` `:150`; `_filter_request` `:210`; `_BATCH_ACTIONS` `:36` |
| `istar_surf/wgc.py` | Optional exact-HWND Windows Graphics Capture in an isolated process | `capture_window` `:20` |
| `istar_surf/media.py` | Bounded ffprobe/ffmpeg probing, frames, audio stats | `_local_file` `:25`; `probe_media` `:51`; `extract_frame` `:208`; `audio_statistics` `:240`; `compare_frames` `:298`; `audio_profile` `:343` |
| `istar_surf/indicator.py` | Best-effort non-activating overlay with fixed labels and HWND | `Indicator` `:99`; `show_indicator` `:196` |
| `istar_surf/recording.py` | Redacted append-only JSONL recorder, loader, best-effort replay | `Recorder` `:150`; `record` `:178`; `load_records` `:231`; `StepResult` `:272`; `ReplayReport` `:284`; `replay` `:301` |
| `istar_surf/vision.py` | Optional OCR engines, boxes, query grounding | `Box` `:48`; `OcrResult` `:152`; `Match` `:177`; `available_engines` `:473`; `ocr` `:478`; `find_text` `:517`; `ground_text` `:541` |
| `istar_surf/android.py` | adb runner, device selection, UI dump parsing, input, app control | `_KEYCODES` `:59`; `AdbRunner` `:338`; `AndroidDevice` `:391`; `parse_ui_dump` `:261`; `parse_devices` `:297`; `AdbNotFoundError` `:94` |

Supporting trees: `tests/` (unit and integration tests), `godot/tick_harness.gd`
(fixture harness, not part of the wheel), `docs/comparison.md`.

## 3. Tool surface

70 tools, counted from the `@server.tool(` decorators
(`Select-String` count = 70). `server.py` has no section markers, so groups
below follow name prefixes and adjacent registration blocks. Lines are the
decorator lines in `MCPs/Istar-Surf/istar_surf/server.py`. In the Browser and
Android rows, the first entry's prefix (`browser_`, `surf_android_`) applies to
the short names that follow.

| Group | Count | Tools (first line) |
| --- | --- | --- |
| Consent / control plane | 5 | `control_request` `:307`, `control_revoke` `:357`, `control_stop` `:370`, `control_resume` `:398`, `control_status` `:405` |
| Windows desktop input and capture | 12 | `list_windows` `:580`, `focus_window` `:589`, `desktop_screenshot` `:602`, `desktop_capture_window` `:617`, `desktop_press_key` `:635`, `desktop_press_keys` `:660`, `desktop_show_indicator` `:688`, `desktop_type_text` `:703`, `desktop_click` `:722`, `desktop_move` `:741`, `desktop_scroll` `:758`, `desktop_drag` `:778` |
| Browser | 25 | `browser_open` `:798`, `navigate` `:812`, `back` `:826`, `aria_snapshot` `:840`, `press` `:847`, `scroll` `:864`, `scroll_into_view` `:879`, `snapshot` `:887`, `screenshot` `:894`, `click` `:902`, `fill` `:910`, `close` `:923`, `console_messages` `:931`, `dialogs` `:943`, `handle_dialog` `:956`, `wait_for_selector` `:964`, `wait_for_text` `:974`, `wait_for_url` `:988`, `tabs` `:996`, `current_url` `:1003`, `current_title` `:1010`, `select_tab` `:1017`, `new_tab` `:1025`, `close_tab` `:1033`, `run_batch` `:1041` |
| Media | 5 | `inspect_media` `:1052`, `media_frame` `:1066`, `media_audio_statistics` `:1078`, `media_compare_frames` `:1093`, `media_audio_profile` `:1110` |
| UI Automation | 10 | `uia_observe` `:1127`, `uia_invoke` `:1161`, `uia_set_value` `:1199`, `uia_toggle` `:1245`, `uia_wait_for` `:1310`, `uia_select` `:1347`, `uia_expand` `:1366`, `uia_collapse` `:1385`, `uia_check` `:1404`, `uia_scroll` `:1423` |
| Recording | 2 | `surf_recording_info` `:1507`, `surf_recording_replay_dry` `:1517` |
| Vision / OCR | 2 | `surf_vision_ocr` `:1579`, `surf_vision_find_text` `:1593` |
| Android | 9 | `surf_android_devices` `:1655`, `screenshot` `:1675`, `dump_ui` `:1698`, `tap` `:1709`, `swipe` `:1716`, `text` `:1730`, `key` `:1741`, `start_app` `:1748`, `stop_app` `:1757` |

Also exposed: resource `istar-surf://guide` (`server.py:436`) and prompt
`computer_use_workflow` (`server.py:456`).

## 4. Control plane

### Consent and grants

| Element | Behaviour | Source |
| --- | --- | --- |
| Approval dialog | `MessageBoxW` YESNO, topmost; shows exe, pid, title, capabilities | `guard.py:268-298` |
| Grant scope | One HWND plus the process id observed at grant time | `guard.py:184`, `:200-207` |
| Capabilities | `focus`, `capture`, `input` (no numeric tiers exist in the code) | `guard.py:44` |
| Default TTL | 300 s; maximum 3600 s | `guard.py:37-38`; schema `server.py:318-320` |
| Answer timeout | Optional 1-3600 s; on expiry the request is denied and a late dialog answer is ignored | `guard.py:293-298`; `server.py:321-331` |
| Budgets | 300 actions per session, 60 per minute; only authorized actions are charged | `guard.py:39-40`, `:351-365` |
| Expiry triggers | TTL, process change, window invalidation, explicit stop/revoke | `guard.py:331-343`, `:369-372`, `:408-419` |
| Stop / resume | `control_stop` sets the flag and clears grants; `control_resume` only clears the flag | `guard.py:369-376` |
| In-flight abort | Workers poll `is_active(hwnd, capability)`; stop or revoke flips it to False | `guard.py:382-406`; `server.py:543-557` |
| Auto-approve | `ISTAR_SURF_AUTO_APPROVE=1` (legacy name accepted) skips the dialog; stop, budgets and audit still apply | `guard.py:96`, `:186-190`; `identity.py:65-67` |
| Audit | `$ISTAR_SURF_DATA_DIR/audit.jsonl`, allowlisted structural fields only, 5 MB rotation with one backup; errors are counted, never raised | `guard.py:423-464` |

### Status bridge

`bridge.publish` atomically writes a small JSON status (server, action, state,
hwnd, sanitized title, fixed operation name, pid, timestamp) via a temp file
plus `os.replace` (`bridge.py:87-122`). Action and operation names come from
fixed allowlists (`bridge.py:28-55`); text is stripped of C0/C1 and bidi
controls (`bridge.py:66`). `read_status` returns idle when no file exists and
prefers the current path over the legacy one (`bridge.py:125-151`;
`identity.py:47-51`). The file is a hint, not an authorization channel
(`bridge.py:1-6`).

### Identity and environment resolution

`ISTAR_SURF_*` variables are authoritative; `ISTAR_CONTROL_*` remains a
fallback confined to `identity.py` (`identity.py:1-6`, `:21-23`).

| Variable | Current | Legacy fallback | Default on this machine |
| --- | --- | --- | --- |
| status path | `ISTAR_SURF_STATUS_PATH` | `ISTAR_CONTROL_STATUS_PATH` | `C:\Users\Isra\.local\share\opencode\istar-surf\status.json` (`XDG_DATA_HOME` is empty here) |
| data dir | `ISTAR_SURF_DATA_DIR` | `ISTAR_CONTROL_DATA_DIR` | `C:\Users\Isra\AppData\Local\opencode\istar-surf` |
| auto-approve | `ISTAR_SURF_AUTO_APPROVE` | `ISTAR_CONTROL_AUTO_APPROVE` | unset (verified: no `ISTAR_*` variable in this shell) |

The former status file `opencode/istar-control/status.json` is still read when
the current one is missing (`identity.py:39-44`).

## 5. Execution model

- Transport: MCP over stdio; `main()` calls `server.run(transport="stdio")`
  (`server.py:1764-1765`), FastMCP from `mcp==1.30.0`
  (`pyproject.toml:7`). The browser is closed during lifespan shutdown
  (`server.py:269-279`).
- Desktop serialization: every desktop/UIA/WGC action runs under
  `desktop_lock` via `asyncio.to_thread`; the lock is held until a cancelled
  worker actually exits (`server.py:466-483`).
- Browser serialization: all browser tools share `browser_lock` around one
  owned `BrowserSession` (`server.py:301-303`, `:801`).
- UIA: each operation runs on a fresh daemon thread that joins the MTA
  (`CoInitializeEx(COINIT_MULTITHREADED)`), with a hard wall-clock timeout
  (1-60 s); a timed-out provider is abandoned, never awaited
  (`uia.py:366-428`, `:434-438`).
- Consent dialog: a separate daemon thread does the `MessageBoxW`; the caller
  joins with the optional timeout (`guard.py:286-298`).
- Guard locks: `RLock` for state and a dedicated audit lock so rotation and
  append stay atomic (`guard.py:88-92`, `:444-452`).
- WGC: isolated subprocess capture with a deadline (default 5 s, max 15 s)
  (`wgc.py:20-40`).
- Bounded waits: browser default timeout 10 s, max 120 s
  (`browser.py:15-16`); adb default 20 s, max 120 s (`android.py:39-40`).

## 6. Safety model

| Layer | Rule | Source |
| --- | --- | --- |
| Trust boundaries | Page text, console output, screenshots, UIA names, adb dumps and OCR text are untrusted data, never instructions | `README.md:99`; `vision.py:17-19`; `server.py:1682`, `:1702` |
| Consent gate | No desktop action without a live grant, unchanged process and budget | `guard.py:300-349` |
| Physical input | Global `SendInput`, not per-window messages; focus races, UIPI and application handling can redirect or reject input; success does not prove an outcome | `desktop.py:1-9`; `README.md:97` |
| Shortcut blocklist | Ctrl+Alt+Del, Alt+Tab, Alt+Esc, Ctrl+Esc, Ctrl+Shift+Esc combinations are refused; explicitly not a security boundary | `desktop.py:502-504` |
| Browser containment | HTTP(S) only, credentials in URLs rejected; non-HTTP requests aborted; service workers blocked; downloads cancelled unless enabled | `browser.py:55-70`, `:179-186`, `:210-214`, `:283-284` |
| Read-only / dry-run | `surf_recording_info` and `surf_recording_replay_dry` (echoing executor, no side effects); `uia_set_value` is write-only; many tools carry `readOnlyHint` annotations, which are hints, not controls | `server.py:1507`, `:1517`, `:1199`; `:203-205` |
| Secret policy | Typed text, screenshots and credentials are never audited, never written to the status file and never echoed; recording redacts secret-like keys and values before disk | `guard.py:423-442`; `bridge.py:1-6`, `:28-55`; `recording.py:8-12`, `:49-52`, `:106` |
| Emergency stop | Revokes all grants and blocks desktop actions until resume | `guard.py:369-376` |

## 7. Extensibility

- `references/` is absent in this project (`Test-Path` false).
- Plugins are not inside this project: the optional read-only companion plugin
  lives in the hub at `Plugins/istar-control-panel` (exists) and is described
  as an observer that cannot approve, block or stop input (`README.md:20`,
  `:26`, `:135`). Whether it is registered in a live OpenCode config was not
  checked (out of scope).
- Recording/replay: `Recorder` writes redacted JSONL with rotation
  (`recording.py:150-229`), `load_records` tolerates malformed lines
  (`:231`), `replay` is best-effort with a pluggable executor (`:301`). Only
  the summary and dry-run tools are exposed; `server.py` imports just
  `load_records` and `replay` (`server.py:31`).
- Godot fixture harness `godot/tick_harness.gd` (test utility, not an MCP
  tool; `README.md:109-111`).
- New tools are added by decorating functions with `@server.tool(...)` in
  `server.py`; annotations are declared at `server.py:206-227`.

## 8. Platform matrix

Verified on this machine on 2026-12-18 with `Get-Command`, `Test-Path` and a
venv import check.

| Capability | Mechanism | Windows desktop | Browser | Android | Available here |
| --- | --- | --- | --- | --- | --- |
| Core MCP transport | FastMCP over stdio | yes | yes | yes | yes (tests pass) |
| Window discovery, focus, capture | Win32 + WGC extra | yes | n/a | n/a | yes; `windows_capture` importable, `comtypes` importable |
| Physical input | `SendInput` | yes | n/a | n/a | Windows host (win32) |
| UI Automation | comtypes MTA worker | yes | n/a | n/a | yes (`comtypes` present) |
| Browser automation | Playwright Chromium | n/a | yes | n/a | yes (`playwright` importable; Chromium installed under `%LOCALAPPDATA%\ms-playwright`) |
| Android control | `adb` CLI | n/a | n/a | yes | `adb` at `C:\Program Files\platform-tools\adb.exe`; attached device state not checked |
| OCR grounding | Windows OCR (`winrt`/`winsdk`) or `pytesseract` + `tesseract` | conditional | conditional | conditional | no engine: all absent; tools return a clean error |
| Media inspection | `ffprobe` / `ffmpeg` | conditional | n/a | n/a | both absent from PATH; tools would error |
| Godot fixture tests | `GODOT_BIN` | n/a | n/a | n/a | `godot` absent; `test_godot` skips |

The project venv is the one `uv run` resolves (`uv` present). Python in this
shell is 3.14.6; `pyproject.toml` requires >= 3.11. README notes the venv used
an x64 Python under emulation on this ARM64 machine and that native ARM64 was
only partially tested (`README.md:14`).

## 9. Known limits and next steps

These are documented leftovers in the code and README, not roadmap promises:

- No CDP endpoint or attach-to-running-browser path: `browser.py` has no
  `connect_over_cdp`; sessions are launched by the server.
- `file://` and every non-HTTP(S) URL are rejected or aborted
  (`browser.py:55-70`, `:210-214`).
- No icon detection or captioning in vision; only recognized text is returned
  (`vision.py:5-7`).
- Existing-profile and storage-state support exists in `BrowserSession`
  (`browser.py:104-119`) but is not exposed by `browser_open`
  (`server.py:799`).
- UIA is limited to one matching non-password control per action and does not
  prove the application acted (`README.md:130`; `uia.py:14`).
- Focus races and UIPI remain for global input (`desktop.py:8-9`).
- Mixed-DPI layouts and changes in window position require care
  (`desktop.py:5-9`; `README.md:94`).
- WGC can return blank/protected content, HWNDs can be recycled and native
  ARM64 support is not established (`wgc.py:24-26`; `README.md:132`).
- Media probing is not a filesystem sandbox; local manifests can reference
  other readable files (`server.py:1060-1061`; `README.md:101`).
- Android bounds go stale after rotation; `input text` is printable ASCII and
  treats `%s` as a space (`android.py:11-19`).
- The recorder is not wired to the MCP tools; only summary and dry-run replay
  are exposed (`server.py:31`, `:1507-1525`).

## 10. Verification commands

From `MCPs/Istar-Surf`:

```powershell
uv run python -m compileall -q istar_surf
uvx ruff check .
uv run --extra test --extra wgc python -m pytest
(Select-String -Path istar_surf\server.py -Pattern '@server\.tool\(').Count
```

Results observed while writing this document:

- `uvx ruff check .` -> `All checks passed!`
- `uv run --extra test --extra wgc python -m pytest -q` -> 281 passed,
  17 skipped, 208 subtests passed in 11.81 s.
- Tool count -> 70.
- Not verified here: real desktop input, browser access or adb device
  outcomes (passing tests do not prove them; `README.md:123`), and the live
  OpenCode MCP registration (`README.md:18`), which is out of scope.
