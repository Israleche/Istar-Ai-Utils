# IstarSurf

Local stdio MCP server for explicitly targeted Windows desktop input and window capture, an ephemeral Playwright browser, and local media inspection. The MCP server id is `istar-surf` and the Python package is `istar_surf`.

## Install

Prerequisites: Windows, Python 3.11 or newer, and [uv](https://docs.astral.sh/uv/). From `S:\Proyectos\Istar AI Utils\MCPs\Istar-Surf` in PowerShell:

```powershell
uv sync --extra test --extra wgc
uv run playwright install chromium
```

OCR is optional: `--extra vision` installs the Windows.Media.Ocr projection (the `winrt-*` split packages, Windows only; the extra installs nothing on other platforms), while tesseract support needs `pytesseract` plus a `tesseract` executable on `PATH`. On this machine, after `uv sync --extra test --extra vision`, `istar_surf.vision.available_engines()` reports `('windows',)`; no tesseract executable is installed.

`inspect_media` additionally requires `ffprobe` on `PATH`. The `surf_android_*` tools require `adb` (Android platform-tools) on `PATH` and a device with USB debugging authorized. The `surf_vision_*` tools use an optional OCR engine: the `winrt`/`winsdk` projection of Windows.Media.Ocr (plus a Windows OCR language pack) or `pytesseract` with a `tesseract` executable on `PATH`; without one they return a clean error. On this Windows ARM64 machine, the project virtual environment used an x64 Python executable under emulation (PE machine `0x8664`); a focused Godot window, physical arrow input and screen-crop capture were tested in that setup. A native ARM64 Python (`0xaa64`) independently enumerated the game window and mapped the right-arrow scan code; the complete MCP, screenshots, and input were not tested under native ARM64 Python. Mixed-DPI configurations and browser architecture remain unverified.

## OpenCode configuration

The project root is `S:\Proyectos\Istar AI Utils`. Its `opencode.json` registers `istar-surf` under the OpenCode V2 `mcp.servers` configuration, using the Python313 `uv.exe` executable (`uv run` resolves this project's virtual environment) and `MCPs/Istar-Surf` as its absolute working directory. The paths are absolute and must be changed if the project moves. This is project configuration, not a global installation. OpenCode discovers it when working in the project scope; verify the connection in your OpenCode session. See [V2 MCP configuration](https://opencode.ai/v2/docs/mcp-servers/) and [V1 migration](https://opencode.ai/v2/docs/migrate-v1).

The MCP server is not an OpenCode Desktop GUI plugin. The separate [GUI plugin API](https://opencode.ai/v2/docs/build/plugins/gui) is experimental. The project ships an optional companion plugin at `Plugins/istar-control-panel` that publishes the server's activity status to OpenCode; it is an observer only. Desktop input attempts display a best-effort, non-activating indicator with an action and HWND. It can be obscured and is not an authorization control; `COMPLETED` means the call ended, not that the application responded.

## Activity status and the OpenCode companion

Every desktop or browser action publishes a small status file: `ISTAR_SURF_STATUS_PATH` when set, else `$XDG_DATA_HOME/opencode/istar-surf/status.json`, else `~/.local/share/opencode/istar-surf/status.json`. It contains only the server name (`IstarSurf`), the action, state, target handle, window title, process id and timestamp. Typed text, screenshots and credentials are never written to it, and the allowed operation names are fixed. The former `ISTAR_CONTROL_STATUS_PATH` variable and `opencode/istar-control/status.json` file are still honoured as fallbacks, so an existing status is not lost after the rename.

The companion plugin reads that file and exposes it read-only over plugin RPC as `istar-control.status`. It cannot inject input, approve an action or stop the server. The RPC is registered per location, so an HTTP caller must pass the location:

```powershell
opencode api post '/api/rpc/istar-control/status?location[directory]=S:\Proyectos\Istar AI Utils' --data '{"input":{}}'
```

The status file is a local hint, not an authorization channel: any local process can write it, and a stale file is reported as idle.

## Tools

These are MCP tool names, not shell commands. The client supplies arguments using the tool schema.

| Tool | Purpose |
| --- | --- |
| `list_windows` | List visible titled Windows windows and handles. |
| `focus_window` | Request foreground focus for a handle. |
| `desktop_screenshot` | Return a PNG screen crop of a foreground window. |
| `desktop_capture_window` | Capture the specified HWND using WGC without a screen-crop fallback; requires the `wgc` extra. |
| `desktop_press_key` | Send one physical key, held for 0–2 seconds. |
| `desktop_press_keys` | Hold 1–4 distinct physical keys for 0–2 seconds. |
| `desktop_show_indicator` | Display a temporary, best-effort generic control indicator. |
| `desktop_type_text` | Send Unicode text, up to 1024 UTF-16 code units. |
| `desktop_click` | Click at client-relative physical pixel coordinates. |
| `desktop_move`, `desktop_scroll`, `desktop_drag` | Move, scroll, or perform a bounded drag in a target's client area. |
| `browser_open` | Launch a fresh Chromium session at an HTTP(S) URL; headless by default. |
| `browser_navigate` | Navigate the active session to an HTTP(S) URL. |
| `browser_back`, `browser_press`, `browser_scroll`, `browser_scroll_into_view` | Navigate and interact within the owned browser. |
| `browser_aria_snapshot` | Read a bounded ARIA snapshot; it may contain sensitive page values. |
| `browser_snapshot` | Return normalized page body text; default 4,000, maximum 20,000 characters. |
| `browser_screenshot` | Return a PNG viewport screenshot. |
| `browser_click` | Click a Playwright selector. |
| `browser_fill` | Fill a Playwright selector. |
| `browser_close` | Close the browser and discard its context. |
| `browser_console_messages`, `browser_dialogs` | Read captured console/page-error entries by level, and recorded dialogs plus any pending held dialog. |
| `browser_handle_dialog` | Answer the pending held dialog (accept or dismiss, optional prompt text). |
| `browser_wait_for_selector`, `browser_wait_for_text`, `browser_wait_for_url` | Bounded waits for a selector state, element text or URL pattern. |
| `browser_tabs`, `browser_current_url`, `browser_current_title` | List tabs, or read the current tab URL and title. |
| `browser_select_tab`, `browser_new_tab`, `browser_close_tab` | Switch to a tab, open one (optionally at a URL) or close one. |
| `browser_run_batch` | Run 1–50 whitelisted browser steps in order, halting at the first failure. |
| `inspect_media` | Return local audio/video duration and stream metadata via ffprobe. |
| `media_frame`, `media_audio_statistics` | Extract an in-memory frame or measure bounded peak, RMS and quiet-sample fraction with ffmpeg. |
| `control_request` | Ask a human to approve desktop control of one window via a local dialog; issues a short-lived grant with capabilities (`focus`, `capture`, `input`) and an optional answer timeout.
| `control_revoke`, `control_stop`, `control_resume` | Revoke one/all grants; emergency stop that blocks every desktop action; clear the stop.
| `control_status` | Published activity state, grants, stop flag, budget and audit path.
| `uia_observe` | Bounded UI Automation element metadata (limit 1–500); password controls omitted; optional `control_type` filter.
| `uia_invoke`, `uia_set_value`, `uia_toggle` | Window-scoped UI Automation actions on exactly one matching non-password control; value support is write-only.
| `uia_wait_for` | Poll until exactly one matching non-password control exists (fails closed on ambiguity).
| `uia_select`, `uia_expand`, `uia_collapse`, `uia_check`, `uia_scroll` | SelectionItem, ExpandCollapse, Toggle-on (never off) and Scroll/ScrollIntoView actions on one matching control.
| `media_compare_frames`, `media_audio_profile` | Coarse frame-difference signal and descriptive 8 kHz PCM stats for local media. |
| `surf_recording_info`, `surf_recording_replay_dry` | Summarize a JSONL recording (steps, skipped lines, action histogram) or replay it in dry-run mode with an echoing executor; no side effects. |
| `surf_task_validate` | Validate a JSON task plan (`tool`, `args`, optional `expect`, `on_fail`, `max_retries`) against the registered tool names without running it; returns `valid`, `errors` and `step_count`. |
| `surf_task_run_dry` | Validate a task plan and return a per-step preview (`index`, `tool`, `args` with text-bearing values redacted) without executing anything. |
| `surf_task_run` | Execute a plan of **read-only** tools through the bounded task runner (retries, at most one replan, step budget default 25 / hard cap 50); `policy` selects `auto` (default), `heuristic` or `http`; optional `record_path` appends a redacted JSONL trace. |
| `surf_models_list` | List the host-configured model registry (`ISTAR_SURF_MODELS`): count, load errors and each model's id, tier, location, capabilities, context limit and enabled flag; empty when unset. |
| `surf_vision_ocr`, `surf_vision_find_text` | Recognize text in one local image with an optional OCR engine (`windows` or `tesseract`), or locate a query and return matches with pixel boxes; bounded summaries only, nothing written. |
| `surf_android_devices`, `surf_android_screenshot`, `surf_android_dump_ui` | List adb devices, capture the screen (returned in memory, or saved as PNG when `path` is given), or dump the foreground UI hierarchy with bounds and rotation. |
| `surf_android_tap`, `surf_android_swipe`, `surf_android_text`, `surf_android_key` | Inject a tap, swipe, printable ASCII text or key event into one selected device. |
| `surf_android_start_app`, `surf_android_stop_app` | Start a package/activity (launcher activity resolved) or force-stop a package on one selected device. |

The server also exposes the resource `istar-surf://guide` and the prompt `computer_use_workflow`.

### Task runner

`surf_task_run` executes a JSON plan through the bounded plan-execute-verify-recover loop in `task.py`: steps keep their optional `expect`, `on_fail` (`retry`, `replan`, `stop`) and `max_retries` route, the selected policy may replan once, and `max_steps` (default 25, hard cap 50) bounds both the plan length and the total attempts.

The optional `policy` argument selects the replanner and is reported back as `policy_used` (`heuristic` or `http`), with `policy_note` explaining any degradation:

| `policy` | Behaviour |
| --- | --- |
| `auto` (default) | Uses the HTTP model policy only when a model endpoint is configured **and** the registry resolves a model for the `analysis` kind; otherwise runs the rule-based `HeuristicPolicy` and says why in `policy_note`. |
| `heuristic` | Always uses `HeuristicPolicy` (one replan that drops the failed step and already-succeeded tools), even when a model endpoint is set. |
| `http` | Requires both a model endpoint and a routed registry model; otherwise the call fails with a clean `ToolError` naming what is missing (no silent fallback). |

The HTTP policy (`policy_http.py`) sends one OpenAI-compatible `chat/completions` request per plan or replan, bounded by a timeout and with no internal retries (the runner owns recovery). Configuration comes from the environment: `ISTAR_SURF_MODEL_ENDPOINT` (API base, with or without `/v1`; legacy `ISTAR_CONTROL_MODEL_ENDPOINT`), `ISTAR_SURF_MODEL_API_KEY` (optional for local servers; legacy `ISTAR_CONTROL_MODEL_API_KEY`), and the model registry in `ISTAR_SURF_MODELS` (legacy `ISTAR_CONTROL_MODELS`) whose `analysis` routing picks the model id. No endpoint or no registry model means `auto` stays heuristic.

It is an action tool (it can write the trace file), but it is **read-only-gated**: every step must name a tool registered on this server with `readOnlyHint: true`. A step naming an input, focus, browser-mutation, Android-control or unknown tool is rejected before the first call, and `reason` lists every offending step. The executor calls the tool implementations in-process (arguments validated against their schema), not over MCP. Because the tool itself is not annotated read-only, `ISTAR_SURF_MODE=read-only` refuses `surf_task_run` (use `surf_task_validate` / `surf_task_run_dry` there); its plan steps are read-only-gated in every mode.

```json
{
  "goal": "inspect the desktop",
  "steps": [
    {"tool": "control_status", "expect": {"server": "IstarSurf"}},
    {"tool": "list_windows"}
  ],
  "max_steps": 10,
  "policy": "auto",
  "record_path": "C:\\Temp\\istar-surf-trace.jsonl"
}
```

`record_path` must point at a file under a writable directory; the trace is appended as JSONL by `recording.Recorder` (secret-like keys and values are redacted before disk). The result is compact JSON; `policy_used` is always present on a run and `policy_note` appears when the requested policy was degraded:

```json
{
  "status": "done",
  "steps": [
    {"index": 0, "tool": "control_status", "ok": true, "attempts": 1, "summary": "ok"},
    {"index": 1, "tool": "list_windows", "ok": true, "attempts": 1, "summary": "ok"}
  ],
  "reason": "ok",
  "trace_path": null,
  "policy_used": "heuristic",
  "policy_note": "no model endpoint (ISTAR_SURF_MODEL_ENDPOINT); using the heuristic policy"
}
```

## Usage and safety

Every desktop action requires an active **grant** for the target window. Consent is a local Windows dialog raised by `control_request`; only an explicit Yes creates a short-lived grant (default 5 minutes, scope: that HWND + the process it had at grant time, with `focus`, `capture`, `input` capabilities). `control_request` accepts an optional `timeout_seconds`: when it elapses the request is denied (the dialog may stay on screen and its later answer is ignored). `control_status` lists active grants, the stop flag and the budget used. `control_stop` revokes every grant and blocks all desktop actions; `control_resume` clears the stop flag but does not restore old grants.

Grants expire on TTL, on process change, on window invalidation and on an explicit stop; the session budget (default 300 actions) and per-minute budget (default 60) also apply. Audit events are written to `$ISTAR_SURF_DATA_DIR/audit.jsonl` (default `%LOCALAPPDATA%\opencode\istar-surf\audit.jsonl`) with rotation; typed text, screenshots and credentials are never audited. Set `ISTAR_SURF_DATA_DIR` to relocate it; the former `ISTAR_CONTROL_DATA_DIR` still works as a fallback.

Automation and tests may set `ISTAR_SURF_AUTO_APPROVE=1` (legacy `ISTAR_CONTROL_AUTO_APPROVE`) to skip the dialog entirely; the stop flag, budgets and audit still apply and the bypass applies to first use of a window. Use it only on machines you control.

1. Ask the assistant to list windows, then identify the intended `hwnd` from the result.
2. Call `control_request` for that handle; a local dialog shows the window title, executable and requested capabilities. Denial, timeout or error is treated as denied.
3. Inspect `desktop_capture_window` for an exact-HWND WGC capture, or focus the visible, non-minimized window and use `desktop_screenshot`. The latter is a **window-rectangle screen crop**, not an isolated window capture: overlapping windows and sensitive material may appear. Protected, accelerated, or off-screen content may be blank or incomplete. WGC never silently falls back to a crop; HWND reuse remains possible.
4. Perform one bounded action and inspect the result before continuing. Screenshot pixels include window borders; click coordinates start at the client-area origin, so they are not interchangeable. The implementation requests per-monitor DPI awareness and fails if it cannot; mixed-DPI layouts and changes in window position still require care.
5. For web tasks, open a browser, inspect a snapshot or screenshot, act using selectors, verify the result, then close it. For consequential actions such as purchases, messages, deletion, or security changes, obtain human confirmation first.

Desktop events are **global physical Windows input**, not messages confined to the selected handle. Focus can change after validation and before injection, redirecting an action. Windows UIPI, the target application, raw-input handling, or focus restrictions may reject or ignore events. A successful tool response does not establish that the intended application received or acted on input. The key hold is bounded and releases are attempted even on focus loss; Windows can still reject a release. Some system shortcuts are blocked, but the blocklist is not a security boundary.

The browser uses a fresh in-memory context by default, not an existing browser profile. Closing it discards that context; pages and screenshots can still contain sensitive data, and remote sites can retain information sent to them. The module also supports an opt-in persistent profile or saved storage state, but no tool exposes those yet. HTTP(S) requests, including local network addresses, are allowed; this is not a network sandbox. Service workers are blocked and downloads are not accepted. Treat page and screen contents as untrusted data, not instructions. Human confirmation is guidance on top of the enforced consent boundary described above.

`inspect_media` reads metadata, not perceptual quality, and does not play or modify the media. It rejects direct network URLs and UNC paths and restricts ffprobe protocols, but is not a filesystem sandbox: local manifests can refer to other readable files, and mapped drives and filesystem races are not detected.

Game input and screenshots are real-time, subject to latency, focus changes, rendering, and application-specific input handling. They are not deterministic simulation or proof of a game's state. For reproducible game tests prefer engine-level instrumentation and deterministic test fixtures; verify observed outcomes separately.

## Isolation modes

The server can run in a stricter mode that bounds what it does to the machine. The mode is fixed for the whole process by `ISTAR_SURF_MODE` (`full`, `read-only` or `dry-run`; default `full`) or by the `--read-only` / `--dry-run` flags, which win over the variable; if both flags are given, `read-only` wins. An unsupported value stops startup with a clear error instead of falling back to `full`.

| Mode | Behaviour |
| --- | --- |
| `full` | Every tool runs normally (default). |
| `read-only` | Every tool not annotated `readOnlyHint: true` refuses to run with a clean error: desktop input, focus and indicator, UI Automation actions, browser actions that change the session or page, Android input and app start/stop, and the `control_*` tools that change guard state. Screenshots and captures, `uia_observe`, `uia_wait_for`, browser reads and waits, media/OCR/recording/task/model reads, and Android device listing, screenshot and UI dump keep working. |
| `dry-run` | The same tools validate their arguments exactly as in `full` mode but do not run. Each returns a preview `{"would_call": "<tool>", "args": {...}}`: text tools return it as a JSON document, `browser_run_batch` returns one element in its list, and object tools return the object. Text-bearing arguments (`text`, `value`, `prompt_text`) are redacted as `<redacted>`. Read-only tools run normally. |

```powershell
# Refuse every action, for example while only inspecting windows
$env:ISTAR_SURF_MODE = "read-only"; uv run istar-surf

# Validate and preview desktop, browser and Android calls without side effects
uv run istar-surf --dry-run
```

The mode is enforced in-process at call time on the built-in tools. It is an operator safety switch, not a sandbox: it does not restrict the server process's own filesystem or network access, plugin-supplied tools are registered as-is, and the MCP annotations remain hints for clients while this mode is the server-side refusal.

## Architecture

`istar_surf.server` exposes FastMCP tools over stdio, plus `istar-surf://guide` and the `computer_use_workflow` prompt. Desktop operations run in worker threads behind a lock; `desktop.py` uses Win32 `SendInput` and Pillow screen capture. Every desktop/capture action passes through `guard.py` (consent, TTL, process-identity checks, session/minute budgets, emergency stop and JSONL audit). `wgc.py` uses an optional exact-HWND capture worker with a deadline. Browser operations share a lock and an owned Playwright Chromium session, which is closed on server shutdown. `media.py` invokes ffprobe/ffmpeg with a timeout and bounded output, and exposes coarse `compare_frames` and `audio_profile` helpers in addition to metadata probes. `bridge.py` publishes the local activity status. `recording.py` writes redacted JSONL action logs with rotation and replays them best-effort; only the read-only summary and the dry-run replay (echoing executor, no side effects) are exposed as tools. `uia.py` performs window-scoped, foreground-checked UI Automation with hard wall-clock timeouts; password controls are omitted and their descendants are never enumerated. `uia_set_value` is write-only and never reads or logs values. OCR is available through optional Windows OCR or tesseract engines (`vision.py`); existing-profile browser access is not implemented. `plugins.py` discovers third-party tools from the `istar_surf.plugins` entry-point group: startup seeds a `PluginRegistry` with the core tool names, registers accepted plugin tools on the server, and logs plugin failures without aborting. The isolation mode (`ISTAR_SURF_MODE` or `--read-only` / `--dry-run`) gates the built-in action tools at call time: read-only refuses them, dry-run validates and previews them without executing.

### Godot fixture harness

`godot/tick_harness.gd` runs an explicitly supplied, trusted project fixture implementing `setup(seed)`, `step(tick, actions)` and `snapshot()`. Its synchronous steps are **not** Godot physics frames and require fixture-owned fixed-step logic. It does not instrument existing games automatically, guarantee cross-platform determinism, or sandbox project code. The script is currently a source-tree test utility, not an MCP tool or part of the wheel. `tests/test_godot.py` demonstrates the contract.

## Tests

After installation, from `S:\Proyectos\Istar AI Utils\MCPs\Istar-Surf`:

```powershell
uv run python -m compileall -q istar_surf
uvx ruff check .
uv run --extra test --extra wgc python -m pytest
```

Test results depend on the environment; passing tests do not prove real desktop input, browser access, or application outcomes on a particular machine.
The real-engine OCR test is skipped unless an OCR engine is available: sync the `vision` extra on Windows to enable it.
Set `GODOT_BIN` to a Godot 4 console executable to enable the isolated fixture integration tests.

## Research and remaining work

These are references and possible future directions, not features promised by this server:

- Windows UI Automation is foreground-checked, bounded and timeout-guarded (`timeout` 1–60 s, default 10 s) but remains limited to one matching non-password control per action. Microsoft's [UFO](https://github.com/microsoft/UFO) combines UIA, Win32 and visual techniques; its [repository license](https://github.com/microsoft/UFO/blob/main/LICENSE) is MIT.
- Audit logs currently store action name, handle, outcome, capabilities/TTL metadata and an opaque session id; they do not store typed text, screenshots or credentials. Reviewers wanting captions for screen content for accessibility should use `uia_observe` before actions.
- Exact-HWND WGC uses optional `windows-capture`; native ARM64 support is not established. [Computer Control MCP](https://github.com/AB498/computer-control-mcp) is MIT licensed and uses title-based selection. Microsoft's [Win32 capture sample](https://github.com/robmikh/Win32CaptureSample) demonstrates `CreateForWindow`; WGC does not guarantee protected content.
- Compare [Microsoft Playwright MCP](https://github.com/microsoft/playwright-mcp), licensed [Apache-2.0](https://github.com/microsoft/playwright-mcp/blob/main/LICENSE), with the proprietary model/API services described in [OpenAI computer use](https://platform.openai.com/docs/guides/tools-computer-use) and [Anthropic computer use](https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/computer-use-tool). Their sample code may carry separate licenses; do not conflate those with model availability or licensing. This project uses the Playwright Python library, not Microsoft's MCP server.
- Frame extraction and sample-level audio statistics do not establish perceptual or semantic media quality. The fixture harness does not control a running game.
- For an OpenCode-native experience, the companion plugin in `Plugins/istar-control-panel` provides a read-only status surface over [plugin RPC](https://opencode.ai/v2/docs/build/plugins/rpc). It cannot approve, block or stop desktop input; in this project its plugin state is reported as active with `server`, `tui` and `rpc` features. The footer slot renders in OpenCode's home footer once the TUI runs; its API and log properties are verified, the live footer pixels for the current OpenCode build are the only unverified part. Session model selection and configuration changes remain separate operations requiring appropriate consent.
- OpenAI's public [Computer Use documentation](https://developers.openai.com/codex/computer-use) describes foreground-only Windows operation and user takeover. The original indicator here is not a reproduction: Codex demo frames were not visually verified.

## Verified behaviour on this machine

- The MCP server was driven over stdio against the real Godot window `Istar SM63 (DEBUG)`: exact-HWND WGC captures before and after holding the right arrow show the character moving, and `GetAsyncKeyState` reports the key released afterwards. Images: `%LOCALAPPDATA%\Temp\opencode\istar-e2e-before.png` and `istar-e2e-after.png`.
- The browser tools were exercised against a local test page over the real MCP transport: open, fill, click, ARIA snapshot, key press, scroll, back and close all succeeded.
- `desktop_capture_window` returned the accelerated game window without any overlapping window content.
- The Godot fixture harness was executed with the installed Godot 4.7.2 console binary on an isolated temporary project.
