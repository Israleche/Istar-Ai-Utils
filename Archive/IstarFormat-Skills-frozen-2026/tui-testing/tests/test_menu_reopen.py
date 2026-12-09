"""Repro: menu reopen layout must be identical to first open (no phantom rows)."""

import os
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

from tui_driver import ENTER, TuiDriver  # noqa: E402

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


def _panel_rows(snap, title):
    """Return box rows belonging to the titled panel (top..bottom inclusive)."""
    lines = snap.splitlines()
    try:
        top = next(i for i, l in enumerate(lines) if title in l)
    except StopIteration:
        return None
    rows = []
    for ln in lines[top:]:
        rows.append(ln)
        if ln.lstrip().startswith("\u2570"):  # ╰ bottom border
            break
    return rows


def _check_menu(snap, tag):
    rows = _panel_rows(snap, "Mini Tool v0.1.0")
    assert rows is not None, f"{tag}: menu panel not found\n{snap}"
    print(f"--- {tag} ({len(rows)} rows) ---")
    for r in rows:
        print("[" + r + "]")
    empties = [r for r in rows if r.strip() == "\u2502"]
    seps = [r for r in rows if "\u251c" in r]
    bottoms = [r for r in rows if r.lstrip().startswith("\u2570")]
    assert not empties, f"{tag}: {len(empties)} phantom empty rows"
    assert len(seps) == 1, f"{tag}: separators={len(seps)} (want 1)"
    assert len(bottoms) == 1, f"{tag}: bottoms={len(bottoms)} (want 1)"


def _run_case(rows, cols=100):
    d = TuiDriver(cols=cols, rows=rows)
    d.spawn(PWSH, f'-NoProfile -ExecutionPolicy Bypass -File "{SCRIPT}" -NoPersist')
    try:
        d.wait_for(r"ENTER to select", timeout=30)
        _check_menu(d.snapshot(), f"rows={rows} first-open")
        d.send(ENTER)  # option 1: hello
        d.wait_for(r"Hello, Istar", timeout=10)
        d.send(" ")  # dismiss pause
        d.wait_for_count(r"ENTER to select", 2, timeout=10)
        _check_menu(d.snapshot(), f"rows={rows} reopened")
        d.send("\x1b")
        d.wait_for(r"Bye\.", timeout=10)
    finally:
        d.close()


def test_menu_reopen_tall():
    _run_case(rows=40)


def test_menu_reopen_short():
    _run_case(rows=20)
