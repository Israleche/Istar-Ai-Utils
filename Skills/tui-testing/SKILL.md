---
name: tui-testing
description: "Drives interactive console TUIs headlessly on Windows (ConPTY via pywinpty, pyte screen model, pytest) and asserts on the rendered screen text. Use when testing arrow-key menus, permission prompts, progress bars, ReadKey pauses or any [Console]-based interaction that piped stdin cannot reach. Not for browser or web-app testing (webapp-testing), plain shell scripts with no console UI (shell), or TUI visual style and formatting (istar-code-format); Unix agents use tmux instead."
---

# tui-testing

Headless driver for interactive console TUIs on Windows. Piped stdin only
reaches `Read-Host` code paths - anything behind `[Console]::ReadKey` /
`SetCursorPosition` (arrow menus, pauses, spinners) needs a real console.
This skill provides one: ConPTY via pywinpty, screen assertions via pyte.

## Prerequisites

```powershell
pip install -r scripts/requirements.txt   # run from this skill's directory
# pywinpty (ConPTY) + pyte (VT screen) + pytest
```

Windows 10 1809+ (ConPTY). PowerShell 5.1 or 7+. No compiler, no WSL.
Without pywinpty/pyte the PTY tests skip themselves
(`pytest.importorskip`), so a bare `python -m pytest tests` stays green.

## Driver API

`scripts/tui_driver.py`, class `TuiDriver(cols=100, rows=40)`:

| Call | What it does |
|---|---|
| `spawn(app, args, cwd, env)` | start the app in ConPTY (env dict or `k=v\0` string) |
| `send(keys)` | write VT input; constants `UP`, `DOWN`, `ENTER`, `ESC` |
| `snapshot()` | drain the output burst, return the rendered screen |
| `marker_line()` | the selected row (`►`, ASCII `>` fallback) |
| `wait_for(pattern, timeout)` | poll until regex matches raw tail or screen |
| `wait_for_count(pattern, n)` | raw-only count for single `Write-Host` lines |
| `wait_for_marker(text)` | poll until the selected row contains text |
| `wait_until(fn, timeout, desc)` | poll until `fn(snapshot)` is true |
| `close()` | drop the PTY; call in `finally` |

## Workflow

```
1. Driver: spawn app in ConPTY -> wait_for(text) -> send(keys) ->
   snapshot() -> assert on marker rows.
2. Tests (tests/): one file per script under test. Run from this skill's
   directory (`Skills/tui-testing/`, two levels below the hub root located
   from this SKILL.md): `python -m pytest tests -v` (from the hub root:
   `python -m pytest Skills/tui-testing/tests -v`).
3. Keys: send "\x1b[A" (Up), "\x1b[B" (Down), "\r" (Enter), "\x1b" (Esc).
   ConPTY translates VT input to INPUT_RECORDs, so ReadKey sees real arrows.
4. Proving the interactive branch: wait for its exclusive text
   (e.g. "ENTER to select" hint). The numbered fallback never prints it.
5. Timeouts, not sleeps: wait_for/wait_until poll the screen; on timeout
   the error includes the last snapshot.
```

## Rules

- Tests must exit the app under test (Esc/Exit option), `wait_for` the
  goodbye text, then `close()` in `finally` - never orphan consoles.
- Assert on stable markers (option labels, `►` row, box titles), never on
  spinner frames or exact padding.
- Keep cols/rows fixed per test (100x40 default) so snapshots are comparable.
- Unix agents: same pattern via tmux (`send-keys` + `capture-pane`);
  see `<hub-root>/IstarFormat/TUI_SURVEY.md` §8 (path relative to hub root,
  two levels above this skill directory). Do not install tmux on Windows.

## Test authoring

- One interaction per test when cases are independent; a deliberate state
  chain (e.g. torture paths) stays in one test with a comment.
- Assert on screen text (`snapshot`, `marker_line`), not raw bytes or SGR
  codes. The only raw assertion allowed is a capability probe (24-bit color).
- Never `time.sleep()` as synchronization. Wait on a state: the spinner text,
  the meta line that prints when a turn ends, the repainted prompt. A key that
  must land mid-turn is sent right after `wait_for` on the spinner.
- Poll helpers live in the driver (`wait_until`): do not re-implement polling
  loops with sleeps inside a test.
- Sample apps under test live in `IstarFormat/Proyectos-PS1-de-Ejemplo/`
  (hub-relative), not at the hub root.
- Teardown is part of the test: exit the app, wait for the goodbye, `close()`.

## Environment

- Empty screen from a child that should print (even `cmd.exe /c echo` in
  ConPTY): the console stack is broken, not the repo. Classify the failure
  ENVIRONMENT and do not fight it; run the headless tests instead.
