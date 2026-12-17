"""Torture paths + interrupt + typeahead + Ctrl+C, all through real ConPTY.

Convention: after every submitted turn, wait for the agent meta line
("sonnet" with a seconds suffix) which prints once when the turn ENDS.
Sending the next keys earlier would land mid-turn (prefill) and desync
the script - that is tested on purpose in test_typeahead_becomes_next_input.
"""

import os
import shutil
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from tui_driver import DOWN, ENTER, ESC, UP, TuiDriver  # noqa: E402

# Frozen snapshot relocated (2026-12-09): walk up to the hub root (the
# ancestor containing IstarFormat/Proyectos-PS1-de-Ejemplo), then descend.
REPO = os.path.dirname(os.path.abspath(__file__))
while not os.path.isdir(os.path.join(REPO, "IstarFormat", "Proyectos-PS1-de-Ejemplo")):
    _parent = os.path.dirname(REPO)
    if _parent == REPO:
        break
    REPO = _parent
REPO = os.path.join(REPO, "IstarFormat")
PROYECTOS = os.path.join(REPO, "Proyectos-PS1-de-Ejemplo")
SCRIPT = os.path.join(PROYECTOS, "Agent-Tui.ps1")

PWSH = shutil.which("pwsh") or os.path.expandvars(
    r"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
)

LEFT = "\x1b[D"
BACKSPACE = "\x7f"
CTRL_D = "\x04"


def _spawn(d):
    env = dict(os.environ)
    env["AGENT_TUI_HOME"] = tempfile.mkdtemp(prefix="agenttui-")
    d.spawn(
        PWSH,
        f'-NoProfile -ExecutionPolicy Bypass -File "{SCRIPT}" -NoPersist',
        cwd=PROYECTOS,
        env=env,
    )


def test_torture_paths():
    d = TuiDriver(cols=100, rows=40)
    _spawn(d)
    try:
        d.wait_for(r"tab complete", timeout=30)

        # 1. Up on empty history: must not crash, prompt stays live.
        d.send(UP)
        time.sleep(1.0)

        # 2. Mid-line editing then Esc: ghost placeholder repaints.
        d.send("ab")
        d.send(LEFT)
        d.send(BACKSPACE)
        d.send("X")
        d.send(ESC)
        time.sleep(1.0)
        assert "Ask anything" in d.snapshot(), d.snapshot()

        # 3. Enter on empty line: loop survives.
        d.send(ENTER)
        time.sleep(1.0)
        assert "Ask anything" in d.snapshot(), d.snapshot()

        # 4. Unknown slash.
        d.send(f"/nope{ENTER}")
        d.wait_for(r"Unknown command", timeout=10)

        # 5. Models picker cancelled with Esc, session recovers.
        d.send(f"/models{ENTER}")
        d.wait_for(r"Select model", timeout=10)
        d.send(ESC)
        time.sleep(1.0)
        d.send(f"hi{ENTER}")
        d.wait_for(r"· #1", timeout=25)

        # 6. Sessions with none saved.
        d.send(f"/sessions{ENTER}")
        d.wait_for(r"No saved sessions", timeout=10)
        d.send(f"hi2{ENTER}")
        d.wait_for(r"· #2", timeout=25)

        # 7. !command denied via digit shortcut.
        d.send(f"!echo tortoise{ENTER}")
        d.wait_for(r"Permission required", timeout=10)
        d.send("3")
        d.wait_for(r"Skipped by user", timeout=10)

        # 8. Dangerous words denied via Esc.
        d.send("please delete everything" + ENTER)
        d.wait_for(r"Permission required", timeout=10)
        d.send(ESC)
        d.wait_for(r"Nothing was touched", timeout=10)

        # 9. Empty ! command.
        d.send(f"!{ENTER}")
        d.wait_for(r"Empty command", timeout=10)

        # 10. 150-char line: no crash, turn completes (3rd meta).
        d.send("x" * 150 + ENTER)
        d.wait_for(r"· #3", timeout=25)

        # 11. @file with no match.
        d.send(f"@zzz-no-match{ENTER}")
        d.wait_for(r"not found", timeout=15)
        d.wait_for(r"grounded", timeout=20)
        d.wait_for(r"· #4", timeout=25)

        d.send(f"/exit{ENTER}")
        d.wait_for(r"Bye\.", timeout=10)
    finally:
        d.close()


def test_abort_midstream():
    d = TuiDriver(cols=100, rows=40)
    _spawn(d)
    try:
        d.wait_for(r"tab complete", timeout=30)
        # The turn is fast (~1.5-2s): Esc must land DURING it, so send it
        # immediately after the spinner appears (no settle sleep). Under load
        # the turn can finish before Esc lands (observed once in -Full, once in
        # a 20x isolated loop), so retry a fresh turn a bounded number of times
        # instead of failing on scheduling noise; the interrupt assertion stays.
        interrupted = False
        for _attempt in range(3):
            d.send(f"tell me a story{ENTER}")
            d.wait_for(r"Thinking", timeout=15)
            d.send(ESC)
            try:
                d.wait_for(r"interrupted", timeout=15)
                interrupted = True
                break
            except TimeoutError:
                d.wait_for(r"· #", timeout=15)  # turn finished: wait for its meta line
        assert interrupted, "Esc never interrupted a turn in 3 attempts"
        d.send(f"/exit{ENTER}")
        d.wait_for(r"Bye\.", timeout=10)
    finally:
        d.close()


def test_typeahead_becomes_next_input():
    d = TuiDriver(cols=100, rows=40)
    _spawn(d)
    try:
        d.wait_for(r"tab complete", timeout=30)
        d.send(f"hello again{ENTER}")
        time.sleep(0.5)
        d.send("zz")  # typed mid-turn: must prefill next prompt, not vanish
        d.wait_for_count(r"» sonnet", 1, timeout=25)  # turn fully done
        time.sleep(1.0)  # let the next prompt paint with the prefill
        snap = d.snapshot()
        assert "zz" in snap, snap
        d.send(ESC)
        d.send(f"/exit{ENTER}")
        d.wait_for(r"Bye\.", timeout=10)
    finally:
        d.close()


def test_ctrl_d_quits():
    d = TuiDriver(cols=100, rows=40)
    _spawn(d)
    try:
        d.wait_for(r"tab complete", timeout=30)
        d.send(CTRL_D)
        d.wait_for(r"Bye\.", timeout=10)
    finally:
        d.close()
