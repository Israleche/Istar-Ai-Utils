# IstarSurf architecture

Local stdio MCP server for computer control: Windows desktop input and capture,
an owned Playwright browser, Android over adb, local media inspection, OCR
grounding, redacted recording utilities and a read-only-gated task runner.
Server id `istar-surf`, Python package `istar_surf`
(`MCPs/Istar-Surf/pyproject.toml:2`, `:28`; `MCPs/Istar-Surf/istar_surf/identity.py:13-14`).

## 1. Purpose and scope

One local backend that replaces or complements separate Playwright, browse and
computer-use tools with a single consent-gated MCP surface:

- Desktop: targeted Win32 input (`SendInput`), screen-crop and WGC capture,
  UI Automation (`MCPs/Istar-Surf/README.md:3`).
- Browser: ephemeral Chromium session over Playwright, HTTP(S) only.
- Android: device control through the `adb` CLI.
- Media: read-only ffprobe/ffmpeg metadata and frame/audio statistics.
- Vision: optional on-device OCR to locate text when no accessible tree exists
  (Windows OCR is available on this machine through the `vision` extra;
  `README.md:14`).
- Recording: redacted JSONL logs with summary and dry-run replay.
- Task runner: bounded plan-execute-verify-recover loop restricted to
  read-only tools (`README.md:89-93`).
- Extensibility: third-party tools through `istar_surf.plugins` entry points.

The model is not part of the server; any MCP client drives the loop
(`MCPs/Istar-Surf/docs/comparison.md:51-52`).

## 2. Component map

| Module | Responsibility | Key symbols |
| --- | --- | --- |
| `istar_surf/server.py` | FastMCP instance, all 74 tools, resource and prompt, locks, lifespan, isolation modes, task tools, plugin registration | `server = FastMCP(...)` `:455`; `lifespan` `:443`; `browser_lock`/`desktop_lock` `:476-477`; `_resolve_mode` `:327`; `_mode_gated` `:375`; `_desktop_call` `:644`; `_guarded_action` `:738`; `_read_only_errors` `:1846`; `_task_executor` `:1862`; `_register_plugin_tools` `:2224`; `main` `:2253` |
| `istar_surf/guard.py` | Consent, grants, TTL, budgets, stop flag, audit JSONL | `Grant` `:52`; `Guard` `:71`; `request` `:162`; `check` `:300`; `stop`/`resume` `:369-376`; `is_active` `:382`; `audit` `:423`; `get_guard` `:498` |
| `istar_surf/identity.py` | Identity, env resolution with legacy fallbacks, status/data paths | `SERVER_NAME` `:13`; `env` `:21`; `status_path` `:31`; `legacy_status_path` `:39`; `status_read_paths` `:47`; `data_dir` `:54`; `auto_approve` `:65` |
| `istar_surf/bridge.py` | Local activity status file (no network port) | `ACTIONS` `:28`; `OPERATIONS` `:44`; `CONTROL_RE` `:66`; `publish` `:87`; `read_status` `:125` |
| `istar_surf/desktop.py` | Win32 focus, capture, physical input, client-area geometry, DPI context | `Desktop` `:143`; `screenshot` `:385`; `_send`/`_send_many` `:424-428`; `press_keys` `:477` (shortcut blocklist `:502-503`); `drag` `:676` |
| `istar_surf/uia.py` | Window-scoped UI Automation on a fresh MTA thread per call | `WindowTarget` `:42`; `Selector` `:48`; `_run` `:366` (MTA `:395`); `wait_for` `:723` |
| `istar_surf/browser.py` | Owned Playwright Chromium session, tabs, dialogs, console, batch | `_BATCH_ACTIONS` `:36`; `_http_url` `:55`; `BrowserSession` `:101`; `open` `:150`; `_filter_request` `:211` |
| `istar_surf/wgc.py` | Optional exact-HWND Windows Graphics Capture in an isolated process | `capture_window` `:20` |
| `istar_surf/media.py` | Bounded ffprobe/ffmpeg probing, frames, audio stats | `_local_file` `:25`; `probe_media` `:51`; `extract_frame` `:208`; `audio_statistics` `:240`; `compare_frames` `:298`; `audio_profile` `:343` |
| `istar_surf/indicator.py` | Best-effort non-activating overlay with fixed labels and HWND | `Indicator` `:99`; `show_indicator` `:196` |
| `istar_surf/recording.py` | Redacted append-only JSONL recorder, loader, best-effort replay | `Recorder` `:150`; `record` `:178`; `load_records` `:231`; `StepResult` `:272`; `ReplayReport` `:284`; `replay` `:301` |
| `istar_surf/task.py` | Bounded plan-execute-verify-recover loop; pure, no network or model calls | `DEFAULT_MAX_STEPS` `:34`; `Step` `:40`; `Verdict` `:62`; `StepResult` `:76`; `TaskResult` `:89`; `Policy` `:109`; `ScriptedPolicy` `:121`; `HeuristicPolicy` `:145`; `PlanError` `:175`; `validate_plan` `:195`; `verify_step` `:248`; `TaskRunner` `:285` |
| `istar_surf/models.py` | Provider-agnostic model registry, capability tiers and task routing | `ModelTier` `:30`; `ModelLocation` `:39`; `ModelSpec` `:124`; `ModelRegistry` `:176`; `resolve_registry_path` `:336`; `load_registry` `:347`; `select_for_task` `:355` |
| `istar_surf/policy_http.py` | LLM-backed `task.Policy` over an OpenAI-compatible endpoint; one bounded request per call, no internal retries | `PolicyError` `:30`; `HttpPolicyConfig` `:35`; `HttpPolicy` `:107`; `from_registry` `:147`; `_request` `:228` |
| `istar_surf/plugins.py` | Discovery and registration of third-party tools from the `istar_surf.plugins` entry-point group | `DEFAULT_GROUP` `:27`; `PluginSpec` `:31`; `PluginRegistry` `:50`; `add_tool` `:73`; `register` `:97`; `discover_plugins` `:129`; `load_plugins` `:156` |
| `istar_surf/vision.py` | Optional OCR engines, boxes, query grounding | `Box` `:48`; `Word` `:127`; `Line` `:139`; `OcrResult` `:152`; `Match` `:177`; `available_engines` `:473`; `ocr` `:478`; `find_text` `:517`; `ground_text` `:541` |
| `istar_surf/android.py` | adb runner, device selection, UI dump parsing, input, app control | `_KEYCODES` `:59`; `AndroidError` `:90`; `AdbNotFoundError` `:94`; `DeviceInfo` `:111`; `Bounds` `:122`; `UiElement` `:148`; `parse_ui_dump` `:261`; `parse_devices` `:297`; `AdbRunner` `:338`; `AndroidDevice` `:391` |

Supporting trees: `tests/` (unit and integration tests), `scripts/bench.py`
(micro-benchmarks), `godot/tick_harness.gd` (fixture harness, not part of the
wheel), `docs/comparison.md`.

## 3. Tool surface

74 tools, counted from the `@server.tool(` decorators (`Select-String` count =
74) and confirmed at runtime: `server._tool_manager._tools` = 74 (before any
plugin adds more). `server.py` has no section markers, so groups below follow
name prefixes and adjacent registration blocks. Lines are the decorator lines
in `MCPs/Istar-Surf/istar_surf/server.py`. In the Browser and Android rows, the
first entry's prefix (`browser_`, `surf_android_`) applies to the short names
that follow.

| Group | Count | Tools (first line) |
| --- | --- | --- |
| Consent / control plane | 5 | `control_request` `:481`, `control_revoke` `:532`, `control_stop` `:546`, `control_resume` `:575`, `control_status` `:583` |
| Windows desktop input and capture | 12 | `list_windows` `:758`, `focus_window` `:767`, `desktop_screenshot` `:781`, `desktop_capture_window` `:796`, `desktop_press_key` `:814`, `desktop_press_keys` `:840`, `desktop_show_indicator` `:869`, `desktop_type_text` `:885`, `desktop_click` `:905`, `desktop_move` `:925`, `desktop_scroll` `:943`, `desktop_drag` `:964` |
| Browser | 25 | `browser_open` `:985`, `navigate` `:1000`, `back` `:1015`, `aria_snapshot` `:1030`, `press` `:1037`, `scroll` `:1055`, `scroll_into_view` `:1071`, `snapshot` `:1080`, `screenshot` `:1087`, `click` `:1095`, `fill` `:1104`, `close` `:1118`, `console_messages` `:1127`, `dialogs` `:1139`, `handle_dialog` `:1152`, `wait_for_selector` `:1161`, `wait_for_text` `:1171`, `wait_for_url` `:1185`, `tabs` `:1193`, `current_url` `:1200`, `current_title` `:1207`, `select_tab` `:1214`, `new_tab` `:1223`, `close_tab` `:1232`, `run_batch` `:1241` |
| Media | 5 | `inspect_media` `:1253`, `media_frame` `:1267`, `media_audio_statistics` `:1279`, `media_compare_frames` `:1294`, `media_audio_profile` `:1311` |
| UI Automation | 10 | `uia_observe` `:1328`, `uia_invoke` `:1362`, `uia_set_value` `:1401`, `uia_toggle` `:1448`, `uia_wait_for` `:1514`, `uia_select` `:1551`, `uia_expand` `:1571`, `uia_collapse` `:1591`, `uia_check` `:1611`, `uia_scroll` `:1631` |
| Recording | 2 | `surf_recording_info` `:1716`, `surf_recording_replay_dry` `:1726` |
| Task runner | 3 | `surf_task_validate` `:1777`, `surf_task_run_dry` `:1794`, `surf_task_run` `:1905` |
| Model registry | 1 | `surf_models_list` `:1955` |
| Vision / OCR | 2 | `surf_vision_ocr` `:2033`, `surf_vision_find_text` `:2047` |
| Android | 9 | `surf_android_devices` `:2109`, `screenshot` `:2129`, `dump_ui` `:2152`, `tap` `:2163`, `swipe` `:2171`, `text` `:2186`, `key` `:2198`, `start_app` `:2206`, `stop_app` `:2216` |

Also exposed: resource `istar-surf://guide` (`server.py:614`) and prompt
`computer_use_workflow` (`server.py:634`).

## 4. Control plane

### Consent and grants

| Element | Behaviour | Source |
| --- | --- | --- |
| Approval dialog | `MessageBoxW` YESNO, topmost; shows exe, pid, title, capabilities | `guard.py:268-298` |
| Grant scope | One HWND plus the process id observed at grant time | `guard.py:184`, `:200-207` |
| Capabilities | `focus`, `capture`, `input` (no numeric tiers exist in the code) | `guard.py:44` |
| Default TTL | 300 s; maximum 3600 s | `guard.py:37-38`; schema `server.py:493-495` |
| Answer timeout | Optional 1-3600 s; on expiry the request is denied and a late dialog answer is ignored | `guard.py:255-266`, `:293-298`; `server.py:496-506` |
| Budgets | 300 actions per session, 60 per minute; only authorized actions are charged | `guard.py:39-40`, `:351-365` |
| Expiry triggers | TTL, process change, window invalidation, explicit stop/revoke | `guard.py:331-343`, `:369-372`, `:408-419` |
| Stop / resume | `control_stop` sets the flag and clears grants; `control_resume` only clears the flag | `guard.py:369-376` |
| In-flight abort | Workers poll `is_active(hwnd, capability)`; stop or revoke flips it to False | `guard.py:382-406`; `server.py:721-730` |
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
| model registry | `ISTAR_SURF_MODELS` | `ISTAR_CONTROL_MODELS` | unset (`models.py:336-344`) |
| model endpoint / id / key | `ISTAR_SURF_MODEL_ENDPOINT`, `ISTAR_SURF_MODEL_ID`, `ISTAR_SURF_MODEL_API_KEY` | same `ISTAR_CONTROL_*` names | unset (`policy_http.py:27`, `:89-104`) |

The former status file `opencode/istar-control/status.json` is still read when
the current one is missing (`identity.py:39-44`).

## 5. Execution model

- Transport: MCP over stdio; `main()` registers plugins, then calls
  `server.run(transport="stdio")` (`server.py:2253-2257`), FastMCP from
  `mcp==1.30.0` (`pyproject.toml:7`). The browser is closed during lifespan
  shutdown (`server.py:443-452`).
- Desktop serialization: every desktop/UIA/WGC action runs under
  `desktop_lock` via `asyncio.to_thread`; the lock is held until a cancelled
  worker actually exits (`server.py:644-661`).
- Browser serialization: all browser tools share `browser_lock` around one
  owned `BrowserSession` (`server.py:476-477`, `:989`).
- UIA: each operation runs on a fresh daemon thread that joins the MTA
  (`CoInitializeEx(COINIT_MULTITHREADED)`), with a hard wall-clock timeout
  (1-60 s); a timed-out provider is abandoned, never awaited
  (`uia.py:366-428`, `:434-438`).
- Consent dialog: a separate daemon thread does the `MessageBoxW`; the caller
  joins with the optional timeout (`guard.py:288-298`).
- Guard locks: `RLock` for state and a dedicated audit lock so rotation and
  append stay atomic (`guard.py:88-92`, `:447-452`).
- WGC: isolated subprocess capture with a deadline (default 5 s, max 15 s)
  (`wgc.py:20-27`).
- Bounded waits: browser default timeout 10 s, max 120 s
  (`browser.py:15-16`); adb default 20 s, max 120 s (`android.py:39-40`).
- Task runner: `surf_task_run` is itself mode-gated (`server.py:1906`) because
  it is not annotated read-only (`_TASK_RUN` `server.py:298-300`). Every step
  must resolve to a registered tool with `readOnlyHint: true` before the first
  call (`_read_only_errors` `server.py:1846-1859`), and the executor repeats
  that check before dispatch (`_task_executor` `server.py:1862-1883`). Plans run
  through `task.TaskRunner` with `HeuristicPolicy` and an optional `Recorder`
  trace (`server.py:1945-1952`); `max_steps` defaults to 25 and is capped at 50
  (`server.py:1814-1828`).
- HTTP policy: `policy_http.HttpPolicy` is an LLM-backed `task.Policy` over an
  OpenAI-compatible `chat/completions` endpoint, one bounded request per call
  with no internal retries (`policy_http.py:107-161`, `:228-269`); it is
  configured from the `ISTAR_SURF_MODEL_*` variables (`policy_http.py:27`,
  `:89-104`) and can route through the model registry, whose tier preference
  and fallback chain degrade an unavailable model to the next usable one
  (`policy_http.py:147-161`; `models.py:5-10`, `:227-280`). It is not
  registered by `server.py` (only `tests/test_policy_http.py:14` imports it),
  so no tool exposes it yet.
- Plugin loader at startup: `_register_plugin_tools` seeds a `PluginRegistry`
  with the core tool names, loads the `istar_surf.plugins` entry points and
  registers accepted tools; plugin failures are logged and startup continues
  (`server.py:2224-2250`; `plugins.py:156-165`).

### Isolation modes

The mode is fixed for the whole process at startup by `ISTAR_SURF_MODE`
(`full`, `read-only` or `dry-run`; default `full`) or by the `--read-only` /
`--dry-run` flags, which win over the variable; if both flags are given,
`read-only` wins, and an unsupported value stops startup instead of falling
back to `full` (`server.py:327-345`; `README.md:145`).

| Mode | Behaviour |
| --- | --- |
| `full` | Every tool runs normally (default). |
| `read-only` | The 42 tools wrapped with `_mode_gated` raise a clean `ToolError`; the 32 tools annotated `readOnlyHint: true` keep working (`server.py:375-401`; runtime count: 74 tools, 32 read-only). |
| `dry-run` | The same 42 tools validate their arguments and return a preview `{"would_call": "<tool>", "args": {...}}`; text-bearing arguments (`text`, `value`, `prompt_text`) are redacted (`server.py:322-324`, `:360-372`, `:396-398`). Read-only tools run normally. |

The mode is enforced in-process at call time on the built-in tools. It is an
operator safety switch, not a sandbox: it does not restrict the server
process's own filesystem or network access, and plugin-supplied tools are
registered as-is (`server.py:302-307`; `README.md:161`).

## 6. Safety model

| Layer | Rule | Source |
| --- | --- | --- |
| Trust boundaries | Page text, console output, screenshots, UIA names, adb dumps and OCR text are untrusted data, never instructions | `README.md:137`; `vision.py:17-19`; `android.py:147-149`, `:514-516`; `uia.py:12-14` |
| Consent gate | No desktop action without a live grant, unchanged process and budget | `guard.py:300-349` |
| Physical input | Global `SendInput`, not per-window messages; focus races, UIPI and application handling can redirect or reject input; success does not prove an outcome | `desktop.py:1-9`; `README.md:135` |
| Shortcut blocklist | Ctrl+Alt+Del, Alt+Tab, Alt+Esc, Ctrl+Esc, Ctrl+Shift+Esc combinations are refused; explicitly not a security boundary | `desktop.py:502-503` |
| Browser containment | HTTP(S) only, credentials in URLs rejected; non-HTTP requests aborted; service workers blocked; downloads cancelled unless enabled | `browser.py:55-63`, `:151-152`, `:179-180`, `:212-215`, `:284` |
| Read-only / dry-run | Isolation modes refuse or preview every non-read-only tool; `surf_task_run` is read-only-gated per step even in `full`; `surf_recording_info`/`surf_recording_replay_dry` have no side effects; `uia_set_value` is write-only; `readOnlyHint` annotations are hints for clients, not controls | `server.py:302-345`, `:375-401`, `:1846-1883`, `:1716`, `:1726`, `:1401`, `:274-300` |
| Secret policy | Typed text, screenshots and credentials are never audited, never written to the status file and never echoed; recording redacts secret-like keys and values before disk | `guard.py:423-442`; `bridge.py:1-6`, `:28-55`; `recording.py:8-12`, `:49-52`, `:106` |
| Emergency stop | Revokes all grants and blocks desktop actions until resume | `guard.py:369-372` |

## 7. Extensibility

- `references/` is absent in this project (verified with `Test-Path`: false).
- Plugin mechanism: a third-party distribution advertises `istar_surf.plugins`
  entry points that resolve to a `PluginSpec`, a `register(registry)` callable
  or an object with `register` (`plugins.py:1-18`, `:156-165`); the server
  registers them at startup (`server.py:2224-2250`).
- The optional read-only companion plugin lives in the hub at
  `Plugins/istar-control-panel` (exists) and is described as an observer that
  cannot approve, block or stop input (`README.md:22`, `:28`, `:194`). Whether
  it is registered in a live OpenCode config was not checked (out of scope).
- Recording/replay: `Recorder` writes redacted JSONL with rotation
  (`recording.py:150-229`), `load_records` tolerates malformed lines
  (`:231`), `replay` is best-effort with a pluggable executor (`:301`). Only
  the summary and dry-run replay tools are exposed (`server.py:1716-1734`);
  `surf_task_run` also appends its trace through `Recorder`
  (`server.py:1945-1948`).
- Godot fixture harness `godot/tick_harness.gd` (test utility, not an MCP
  tool; `README.md:167-169`).
- New tools are added by decorating functions with `@server.tool(...)` in
  `server.py`; annotations are declared at `server.py:274-300`.

## 8. Platform matrix

Verified on this machine on 2026-12-19 with `Get-Command`, `Test-Path`, `adb`
and venv import checks:

```
adb version                      -> 1.0.41, Version 35.0.2-12147458 (C:\Program Files\platform-tools\adb.exe)
adb devices -l                   -> List of devices attached (none)
available_engines()              -> ('windows',)   (uv run --extra vision)
Get-Command ffmpeg, ffprobe, godot -> all absent
%LOCALAPPDATA%\ms-playwright      -> chromium-1248, chromium_headless_shell-1248, firefox, webkit, ffmpeg-1013, ...
chrome-headless-shell.exe        -> %LOCALAPPDATA%\ms-playwright\chromium_headless_shell-1248\chrome-headless-shell-win64\
import windows_capture, comtypes, playwright -> ok (playwright 1.64.1)
```

| Capability | Mechanism | Windows desktop | Browser | Android | Available here |
| --- | --- | --- | --- | --- | --- |
| Core MCP transport | FastMCP over stdio | yes | yes | yes | yes (tests pass) |
| Window discovery, focus, capture | Win32 + WGC extra | yes | n/a | n/a | yes; `windows_capture` importable, `comtypes` importable |
| Physical input | `SendInput` | yes | n/a | n/a | Windows host (win32) |
| UI Automation | comtypes MTA worker | yes | n/a | n/a | yes (`comtypes` present) |
| Browser automation | Playwright Chromium | n/a | yes | n/a | yes (playwright 1.64.1; `chromium-1248` and `chromium_headless_shell-1248` installed) |
| Android control | `adb` CLI | n/a | n/a | yes | `adb` 1.0.41 at `C:\Program Files\platform-tools\adb.exe`; no device attached |
| OCR grounding | Windows OCR (`winrt`/`winsdk`) or `pytesseract` + `tesseract` | conditional | conditional | conditional | `('windows',)` with the `vision` extra; no tesseract executable |
| Media inspection | `ffprobe` / `ffmpeg` | conditional | n/a | n/a | both absent from PATH; tools would error |
| Godot fixture tests | `GODOT_BIN` | n/a | n/a | n/a | `godot` absent; `test_godot` skips |

The project venv is the one `uv run` resolves (`uv` 0.11.28 present); `uv run`
resolves Python 3.12.13, and `pyproject.toml` requires >= 3.11. README notes
that the venv used an x64 Python under emulation on this ARM64 machine and
that native ARM64 was only partially tested (`README.md:16`).

## 9. Known limits and next steps

These are documented leftovers in the code and README, not roadmap promises:

- No CDP endpoint or attach-to-running-browser path: `browser.py` has no
  `connect_over_cdp`; sessions are launched by the server.
- `file://` and every non-HTTP(S) URL are rejected or aborted
  (`browser.py:63`, `:151-152`, `:470-471`, `:556-557`).
- No icon detection or captioning in vision; only recognized text is returned
  (`vision.py:4-7`).
- Existing-profile and storage-state support exists in `BrowserSession`
  (`browser.py:104-131`) but is not exposed by `browser_open`
  (`server.py:985-997`).
- UIA is limited to one matching non-password control per action and does not
  prove the application acted (`README.md:189`; `uia.py:12-14`).
- Focus races and UIPI remain for global input (`desktop.py:8-9`).
- Mixed-DPI layouts and changes in window position require care
  (`desktop.py:5-9`; `README.md:132`).
- WGC can return blank/protected content, HWNDs can be recycled and native
  ARM64 support is not established (`wgc.py:24-26`; `README.md:191`).
- Media probing is not a filesystem sandbox; local manifests can reference
  other readable files (`server.py:1259-1263`; `README.md:139`).
- Android bounds go stale after rotation; `input text` is printable ASCII and
  treats `%s` as a space (`android.py:11-19`).
- Android needs a device: `adb devices -l` lists none today, and adb commands
  raise `NoDeviceError` when no authorized device is available
  (`android.py:52-57`, `:377-380`).
- No real model endpoint is configured: no `ISTAR_*` variable is set in this
  shell, `surf_models_list` returns `{'count': 0, 'errors': [], 'models': []}`,
  and `HttpPolicy` is not wired into the server anyway (only tests use
  `policy_http`).
- The recorder is not wired to the live action tools; only summary and dry-run
  replay are exposed (`server.py:1716-1734`), plus the `surf_task_run` trace.

## 10. Verification commands

From `MCPs/Istar-Surf`:

```powershell
uv run python -m compileall -q istar_surf
uvx ruff check .
uv run --extra test --extra wgc --extra vision python -m pytest
uv run python scripts/bench.py --iterations 50
uv run python -c "from istar_surf.server import server; print(len(server._tool_manager._tools))"
(Select-String -Path istar_surf\server.py -Pattern '^@server\.tool\(').Count
```

Results observed while writing this document:

- `uv run python -m compileall -q istar_surf` -> exit code 0.
- `uvx ruff check .` -> `All checks passed!`
- `uv run --extra test --extra wgc --extra vision python -m pytest -q` -> 402
  passed, 15 skipped, 240 subtests passed in 19.85 s.
- `uv run python scripts/bench.py --iterations 50` -> all 7 operations
  measured, no skips:

```
operation                       n    p50 ms    p95 ms   mean ms    chars  tokens~
android.parse_ui_dump          50    0.0768    0.0908    0.0781     1807      452
android.parse_bounds+center    50    0.0022    0.0024    0.0023        9        2
recording.redact_args          50    0.0287    0.0324    0.0292      269       67
recording.Recorder.append      50    0.6086    0.6957    0.6213      411      103
vision.find_text               50    0.0029    0.0053    0.0032       89       22
models.select_for_task         50    0.0236    0.0319    0.0247      194       48
task.validate_plan             50    0.0080    0.0102    0.0084      389       97
```

- Tool count -> 74 (runtime `_tool_manager._tools` and decorator count agree).
- Not verified here: real desktop input, browser access or adb device
  outcomes (passing tests do not prove them; `README.md:181`), and the live
  OpenCode MCP registration (`README.md:20`), which is out of scope.
