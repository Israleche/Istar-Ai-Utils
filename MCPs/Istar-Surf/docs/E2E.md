# IstarSurf end-to-end tests

Operator notes for the real (non-mocked) tests of `MCPs/Istar-Surf`: what each
one needs, how to check it and how to run it. Run every command from
`MCPs/Istar-Surf` (hub-relative). No test reaches the internet: the browser
tests serve a local page and the policy tests use a local fake endpoint.

On this machine (2026-12-19), with `--extra test --extra wgc --extra vision`:
`402 passed, 15 skipped, 240 subtests passed`. The 15 skips are 5 media
(no ffmpeg), 4 android (no device) and 6 godot (no `GODOT_BIN`).

| Test | What it needs | Check command | Run command | Expected without prereqs |
|---|---|---|---|---|
| Browser integration (`tests/test_browser.py`, `BrowserIntegrationTests`) | Playwright Chromium headless shell: `uv run playwright install chromium` | `uv run --extra test python -m pytest tests/test_browser.py -q -k local_page_operations -rs` | `uv run --extra test python -m pytest tests/test_browser.py -q` | `skipped: Playwright Chromium headless shell is not installed` (or `Playwright is not installed`); the 18 mocked tests still pass |
| OCR real engine (`tests/test_vision.py::test_real_engine_reads_synthetic_text`) | `vision` extra plus a Windows OCR language pack (or `pytesseract` with `tesseract` on `PATH`) | `uv run --extra vision python -c "from istar_surf.vision import available_engines; print(available_engines())"` (expect a non-empty tuple, e.g. `('windows',)`) | `uv run --extra test --extra vision python -m pytest tests/test_vision.py -q` | `skipped: no OCR engine available`; parsing and geometry tests still pass |
| Android device (`tests/test_android.py::RealDeviceTests`) | `adb` on `PATH` and a device with USB debugging authorized | `adb devices` (expect a line `<serial>` + `device`) | `uv run --extra test python -m pytest tests/test_android.py -q` | class skipped `adb is not installed`, else each test `skipped: no authorized Android device connected` |
| UIA real worker (`tests/test_uia.py`, Windows-only tests) | Windows session plus `comtypes` | `uv run --extra test python -m pytest tests/test_uia.py -q -rs` | same as check | `skipped: UIA workers are Windows-only` or `comtypes` importorskip |
| WGC (`tests/test_wgc.py`) | The `wgc` extra for real capture (`desktop_capture_window`); the tests inject a fake `windows_capture` | `uv run --extra test --extra wgc python -m pytest tests/test_wgc.py -q` | same as check | Tests still pass; a real capture raises `Install compatible windows-capture==2.0.1 for this Python architecture` |
| Media real ffmpeg (`tests/test_media.py`, 5 tests) | `ffmpeg` and `ffprobe` on `PATH` | `Get-Command ffmpeg, ffprobe` | `uv run --extra test python -m pytest tests/test_media.py -q -rs` | `skipped: ffmpeg unavailable` or `ffmpeg tools unavailable`; mocked tests still pass |
| Desktop / stdio server (`tests/test_server.py::StdioTests`; real desktop use through the server) | Windows session with an interactive desktop, `comtypes`, `mcp`; the consent dialog needs a human unless `ISTAR_SURF_AUTO_APPROVE=1` | `uv run --extra test python -m pytest tests/test_server.py -q -k StdioTests` | `uv run --extra test python -m pytest tests/test_server.py -q` | Non-Windows: Win32-only imports fail (the suite targets Windows); a real call blocks on the consent dialog until someone clicks it |
| Model endpoint (`tests/test_policy_http.py`) | Nothing external: the fake endpoint binds `127.0.0.1` on an ephemeral port; the tests set the env vars themselves | `uv run --extra test python -m pytest tests/test_policy_http.py -q` | same as check | Always runs (no skip markers) |
| Task runner (`tests/test_task.py`) | Nothing | `uv run --extra test python -m pytest tests/test_task.py -q` | same as check | Always runs |
| Full suite | All of the above | `uv run --extra test --extra wgc --extra vision python -m pytest -q -rs` | `uv run --extra test --extra wgc --extra vision python -m pytest -q` | See "Why tests skip" |

## Model endpoint and the task policy

`surf_task_run` takes `policy="auto" | "heuristic" | "http"` (default
`auto`). `auto` uses the HTTP model policy only when a model endpoint and a
registry model routed for kind `analysis` are both configured; otherwise it
degrades to the heuristic policy and reports `policy_used` / `policy_note`.
`http` requires both and raises a clean `ToolError` listing what is missing;
`heuristic` never calls a model.

| Variable | Purpose |
|---|---|
| `ISTAR_SURF_MODEL_ENDPOINT` | OpenAI-compatible base URL (legacy fallback `ISTAR_CONTROL_MODEL_ENDPOINT`) |
| `ISTAR_SURF_MODEL_API_KEY` | Optional key for the endpoint (legacy fallback `ISTAR_CONTROL_MODEL_API_KEY`); never printed |
| `ISTAR_SURF_MODELS` | Path to the model registry JSON (legacy fallback `ISTAR_CONTROL_MODELS`) |

The registry file is a JSON list of entries or `{"models": [...]}`; entry
fields include `id`, `tier`, `location`, `context_limit`, `capabilities`,
`enabled`. `surf_models_list` shows what loaded and any per-entry errors.

```powershell
$env:ISTAR_SURF_MODEL_ENDPOINT = "http://127.0.0.1:1234/v1"
$env:ISTAR_SURF_MODELS = "models.json"
uv run python -c "from istar_surf import identity; print(identity.env('MODEL_ENDPOINT'), identity.env('MODELS'))"
```

## Why tests skip

Exact markers in the code:

- `tests/test_browser.py:535` `self.skipTest("Playwright is not installed")`; `:541` `self.skipTest("Playwright Chromium headless shell is not installed")` (when the launch error contains `Executable doesn't exist`).
- `tests/test_vision.py:281` `ENGINES = vision.available_engines()`; `:284` `@pytest.mark.skipif(not ENGINES, reason="no OCR engine available")`.
- `tests/test_android.py:457` `@unittest.skipUnless(shutil.which("adb"), "adb is not installed")`; `:462` `self.skipTest("no authorized Android device connected")`.
- `tests/test_uia.py:485`, `:532` `@pytest.mark.skipif(sys.platform != "win32", reason="UIA workers are Windows-only")`; `:487`, `:538` `pytest.importorskip("comtypes")`.
- `tests/test_media.py:156` `@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg tools unavailable")`; `:203`, `:231`, `:244`, `:259` `@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg unavailable")`.
- `tests/test_policy_http.py`, `tests/test_task.py`, `tests/test_wgc.py`, `tests/test_server.py`: no skip markers.
- Other suites: `tests/test_godot.py:42` `pytest.skip("set GODOT_BIN or add Godot to PATH for integration tests")`; `tests/test_bench.py:54-56` `pytest.importorskip(module_name)` / `pytest.skip(f"{module_name} does not implement this operation")`.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Browser tests skip with `Executable doesn't exist` | Chromium not downloaded | `uv run playwright install chromium` |
| `available_engines()` prints `()` on Windows | `vision` extra not synced, or no OCR language pack | `uv sync --extra vision`; add an OCR-capable language in Windows Settings |
| OCR tests skip on non-Windows | `winrt-*` packages are Windows-only | Use tesseract (`pytesseract` + `tesseract` on `PATH`) or accept the skip |
| `adb devices` shows `unauthorized` or `offline` | USB debugging not authorized | Accept the prompt on the device, try `adb kill-server; adb start-server`, check the cable |
| `skipped: adb is not installed` | platform-tools missing from `PATH` | Install Android platform-tools and add them to `PATH` |
| Media tests skip | `ffmpeg`/`ffprobe` not on `PATH` | Install ffmpeg and open a new shell |
| `Install compatible windows-capture==2.0.1...` | `wgc` extra missing or wrong architecture | `uv sync --extra wgc` with a supported Python architecture |
| A real desktop call hangs | Consent dialog waiting for a human | Click Allow, or set `ISTAR_SURF_AUTO_APPROVE=1` only on machines you control |
| `surf_task_run` reports `policy_used: heuristic` despite an endpoint | No registry model for kind `analysis`, or registry unreadable | Check `$env:ISTAR_SURF_MODELS` and `surf_models_list`; read `policy_note` |
| `policy='http' requires ...` | Endpoint and/or registry model missing | Configure both variables, or use `policy="heuristic"` |
| `unknown extra` from `uv` | Extra name typo | Valid extras: `test`, `wgc`, `vision` (`pyproject.toml`) |

## Verified runs

- 2026-12-19: Android E2E against a local emulator (AVD `istar_e2e`, android-34 google_apis x86_64, headless, WHPX): `uv run --extra test python -m pytest tests/test_android.py -q` -> 37 passed, 65 subtests (the 4 device tests no longer skip).

