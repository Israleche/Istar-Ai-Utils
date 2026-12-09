"""E2E: Mini-Tui-Starter arrow menu driven through a real ConPTY.

Covers what piped stdin cannot: the interactive Read-MenuSelection branch
(arrow navigation, in-place repaint, Esc), the ReadKey pause, and the
permission prompt. Run: pytest Skills/tui-testing/tests -v
"""

import os
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from tui_driver import DOWN, ENTER, ESC, TuiDriver  # noqa: E402

# Frozen snapshot relocated (2026-12-09): walk up to the hub root (the
# ancestor containing IstarFormat/Proyectos-PS1-de-Ejemplo), then descend.
REPO = os.path.dirname(os.path.abspath(__file__))
while not os.path.isdir(os.path.join(REPO, "IstarFormat", "Proyectos-PS1-de-Ejemplo")):
    _parent = os.path.dirname(REPO)
    if _parent == REPO:
        break
    REPO = _parent
REPO = os.path.join(REPO, "IstarFormat")
SCRIPT = os.path.join(REPO, "Proyectos-PS1-de-Ejemplo", "Mini-Tui-Starter.ps1")

PWSH = shutil.which("pwsh") or os.path.expandvars(
    r"%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
)


def test_arrow_menu_end_to_end():
    d = TuiDriver(cols=100, rows=40)
    d.spawn(PWSH, f'-NoProfile -ExecutionPolicy Bypass -File "{SCRIPT}" -NoPersist')
    try:
        # Interactive branch proof: the fallback never prints this hint.
        d.wait_for(r"ENTER to select", timeout=30)
        d.wait_for_marker("Say hello")  # poll: ConPTY bursts lag behind
        assert "\u2588\u2588\u2588\u2557" in d.snapshot(), "banner art missing"

        d.send(DOWN)
        d.wait_for_marker("Run demo progress")

        d.send(ENTER)
        d.wait_for(r"Permission required", timeout=10)
        d.send(ENTER)  # default = Allow once
        d.wait_for(r"Done: 6 steps", timeout=20)

        d.send(" ")  # dismiss ReadKey pause
        d.wait_for_count(r"ENTER to select", 2, timeout=10)  # menu redrawn

        d.send(ESC)  # -1 -> Exit
        d.wait_for(r"Bye\.", timeout=10)
    finally:
        d.close()
