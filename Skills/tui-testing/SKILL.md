---
name: tui-testing
description: "Drive interactive PowerShell TUIs headlessly and assert on the rendered screen. Use when testing arrow-key menus, permission prompts, progress, or any [Console]-based interaction that piped stdin cannot reach. Stack: pywinpty (ConPTY transport) + pyte (VT screen model) + pytest. Windows-only; Unix agents use tmux instead."
---

# tui-testing

Headless driver for interactive console TUIs on Windows. Piped stdin only
reaches `Read-Host` code paths — anything behind `[Console]::ReadKey` /
`SetCursorPosition` (arrow menus, pauses, spinners) needs a real console.
This skill provides one: ConPTY via pywinpty, screen assertions via pyte.

## Prerequisites

```powershell
pip install -r scripts/requirements.txt   # run from this skill's directory
# pywinpty (ConPTY) + pyte (VT screen) + pytest
```

Windows 10 1809+ (ConPTY). PowerShell 5.1 or 7+. No compiler, no WSL.

## Workflow

```
1. Driver (scripts/tui_driver.py): spawn app in ConPTY -> wait_for(text) ->
   send(keys) -> snapshot() -> assert on marker rows.
2. Tests (tests/): one file per script under test. Run from this skill's directory (`Skills/tui-testing/`, two levels below the hub root located from this SKILL.md): `python -m pytest tests -v` (pwsh/python; from hub root the equivalent is `python -m pytest Skills/tui-testing/tests -v`).
3. Keys: send "\x1b[A" (Up), "\x1b[B" (Down), "\r" (Enter), "\x1b" (Esc).
   ConPTY translates VT input to INPUT_RECORDs, so ReadKey sees real arrows.
4. Proving the interactive branch: wait for its exclusive text
   (e.g. "ENTER to select" hint). The numbered fallback never prints it.
5. Timeouts, not sleeps: wait_for polls (pyte screen + raw tail).
   On timeout the error should include the last snapshot.
```

## Rules

- Tests must exit the app under test (Esc/Exit option) and `wait_for` the
  goodbye text — never orphan consoles.
- Assert on stable markers (option labels, `►` row, box titles), never on
  spinner frames or exact padding.
- Keepcols/rows fixed per test (100x40 default) so snapshots are comparable.
- Unix agents: same pattern via tmux (`send-keys` + `capture-pane`);
  see `<hub-root>/IstarFormat/TUI_SURVEY.md` §8 (path relative to hub root, two levels above this skill directory). Do not install tmux on Windows for this.

