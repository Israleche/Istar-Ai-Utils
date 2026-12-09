"""E2E: Agent-Tui driven through a real ConPTY (prompt, turn, !cmd, @file, exit)."""

import os
import shutil
import sys
import tempfile
import time

import pytest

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


def _spawn(d, extra=""):
    env = dict(os.environ)
    env["AGENT_TUI_HOME"] = tempfile.mkdtemp(prefix="agenttui-")
    d.spawn(
        PWSH,
        f'-NoProfile -ExecutionPolicy Bypass -File "{SCRIPT}" -NoPersist {extra}'.strip(),
        cwd=PROYECTOS,
        env=env,
    )
    return env["AGENT_TUI_HOME"]


def _bar_hello_count(snap):
    """Rows shaped like the accent-bar echo/input carrying exactly hello."""
    return sum(1 for ln in snap.splitlines() if "│ hello" in ln and "persist" not in ln)


def _wait_bar_hello(d, n, timeout=10.0):
    end = time.time() + timeout
    while time.time() < end:
        if _bar_hello_count(d.snapshot()) >= n:
            return True
        time.sleep(0.3)
    raise TimeoutError("bar-hello count did not reach %d\n%s" % (n, d.snapshot()))


def test_turn_history_and_exit():
    d = TuiDriver(cols=100, rows=40)
    home = _spawn(d)
    try:
        d.wait_for(r"tab complete", timeout=30)
        time.sleep(1.0)
        assert "38;2;92;156;245" in d.raw, "24-bit accent path inactive"
        d.send(f"hello{ENTER}")
        d.wait_for(r"On it\.", timeout=25)  # streamed agent reply
        d.wait_for(r"» sonnet", timeout=25)  # turn fully done before next keys
        assert _bar_hello_count(d.snapshot()) == 1  # echo only, so far
        d.send(UP)  # history recalls "hello" into the input line
        _wait_bar_hello(d, 2)  # echo + input line
        d.send(ESC)  # clear the recalled line before typing the next command
        d.send(f"/exit{ENTER}")
        d.wait_for(r"Bye\.", timeout=10)
    finally:
        d.close()


def test_bang_command_permission():
    d = TuiDriver(cols=100, rows=40)
    _spawn(d)
    try:
        d.wait_for(r"tab complete", timeout=30)
        d.send(f"!echo hi42{ENTER}")
        d.wait_for(r"Permission required", timeout=10)
        d.send(ENTER)  # default = Allow once
        d.wait_for(r"hi42", timeout=15)
        d.send(f"/exit{ENTER}")
        d.wait_for(r"Bye\.", timeout=10)
    finally:
        d.close()


def test_at_file_context():
    d = TuiDriver(cols=100, rows=40)
    _spawn(d)
    try:
        d.wait_for(r"tab complete", timeout=30)
        d.send(f"@Mini-Tui-Starter.ps1 what is this{ENTER}")
        d.wait_for(r"bytes, head", timeout=15)  # file context tool block
        d.wait_for(r"grounded", timeout=20)  # reply mentions the context
        d.send(f"/exit{ENTER}")
        d.wait_for(r"Bye\.", timeout=10)
    finally:
        d.close()


def test_models_overlay_switch():
    d = TuiDriver(cols=100, rows=40)
    _spawn(d)
    try:
        d.wait_for(r"tab complete", timeout=30)
        d.send(f"/models{ENTER}")
        d.wait_for(r"Select model", timeout=10)
        d.send(DOWN)
        d.send(ENTER)
        d.wait_for(r"Model: opus", timeout=10)
        d.send(f"/exit{ENTER}")
        d.wait_for(r"Bye\.", timeout=10)
    finally:
        d.close()


def test_models_overlay_short_window():
    d = TuiDriver(cols=100, rows=25)
    _spawn(d)
    try:
        d.wait_for(r"tab complete", timeout=30)
        d.send(f"/models{ENTER}")
        d.wait_for(r"Select model", timeout=10)
        d.send(DOWN)
        d.send(ENTER)
        d.wait_for(r"Model: opus", timeout=10)
        d.send(f"/exit{ENTER}")
        d.wait_for(r"Bye\.", timeout=10)
    finally:
        d.close()


def test_session_persisted():
    d = TuiDriver(cols=100, rows=40)
    home = tempfile.mkdtemp(prefix="agenttui-")
    env = dict(os.environ)
    env["AGENT_TUI_HOME"] = home
    d.spawn(
        PWSH,
        f'-NoProfile -ExecutionPolicy Bypass -File "{SCRIPT}"',
        cwd=PROYECTOS,
        env=env,
    )
    try:
        d.wait_for(r"tab complete", timeout=30)
        d.send(f"hello persist{ENTER}")
        d.wait_for(r"On it\.", timeout=25)
        d.wait_for(r"» sonnet", timeout=25)  # turn done: /exit must not prefill
        d.send(f"/exit{ENTER}")
        d.wait_for(r"Bye\.", timeout=10)
    finally:
        d.close()
    import glob
    import json

    files = glob.glob(os.path.join(home, "session-*.json"))
    assert len(files) == 1, os.listdir(home)
    with open(files[0], encoding="utf-8") as fh:
        data = json.load(fh)
    texts = [m["text"] for m in data["messages"]]
    assert any("hello persist" in t for t in texts), texts
