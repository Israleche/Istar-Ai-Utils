"""Regression tests for the stdlib-only antislop-pixel scripts (gate.py, spec.py).

gate.py is the orchestration policy (which steps run, with which defaults per
mode, and that ALL steps must pass); spec.py normalizes measured CSS values.
Both are pinned here without touching the dependency-heavy scripts
(playwright/PIL/numpy/scipy) that the gate environment cannot import.
"""

import importlib.util
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def _load(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


G = _load("gate")
S = _load("spec")

TARGET = {"html": "page.html", "ref": "ref.png", "width": 1200, "height": 800}


def _fake_run_step(monkeypatch, returns):
    calls = []
    seq = list(returns)

    def fake(cmd):
        calls.append(cmd)
        return seq.pop(0) if seq else 0

    monkeypatch.setattr(G, "run_step", fake)
    return calls


def test_offline_defaults_and_all_steps_must_pass(tmp_path, monkeypatch):
    calls = _fake_run_step(monkeypatch, [0, 0, 0])
    assert (
        G.check_target(
            TARGET,
            tmp_path,
            link_mode=False,
            exact_pixel=False,
            custom_target=None,
            custom_tol=None,
        )
        is True
    )
    render, diff, diag, measure = calls
    assert "--strict" in render and "--scroll-y" in render
    assert (
        diff[diff.index("--target") + 1] == "6.0"
        and diff[diff.index("--tol") + 1] == "16"
    )
    assert "--fail-exit" in diff and "--target" in diag
    assert "--offline" in measure


def test_link_and_exact_mode_defaults(tmp_path, monkeypatch):
    calls = _fake_run_step(monkeypatch, [0, 0, 0])
    G.check_target(
        TARGET,
        tmp_path,
        link_mode=True,
        exact_pixel=False,
        custom_target=None,
        custom_tol=None,
    )
    render, diff, _diag, measure = calls
    assert "--strict" not in render
    assert (
        diff[diff.index("--target") + 1] == "1.0"
        and diff[diff.index("--tol") + 1] == "12"
    )
    assert "--offline" not in measure


def test_custom_overrides_and_masks_are_forwarded(tmp_path, monkeypatch):
    calls = _fake_run_step(monkeypatch, [0, 0, 0])
    G.check_target(
        {**TARGET, "masks": "m.png", "name": "t1"},
        tmp_path,
        link_mode=False,
        exact_pixel=False,
        custom_target=3.5,
        custom_tol=9,
    )
    render, diff, _diag, measure = calls
    assert (
        diff[diff.index("--target") + 1] == "3.5"
        and diff[diff.index("--tol") + 1] == "9"
    )
    for cmd in (diff, measure):
        assert cmd[cmd.index("--masks") + 1] == "m.png"
    assert str(tmp_path / "t1-out.png") in render


@pytest.mark.parametrize(
    "rcs,expected",
    [
        ((1, 0, 0, 0), False),  # render fails
        ((0, 1, 0, 0), False),  # diff fails
        ((0, 0, 0, 1), False),  # compare fails
        ((0, 0, 1, 0), True),  # the diagnostic diff is informational, it does not gate
    ],
)
def test_gating_steps_decide_the_target(tmp_path, monkeypatch, rcs, expected):
    _fake_run_step(monkeypatch, list(rcs))
    assert (
        G.check_target(
            TARGET,
            tmp_path,
            link_mode=False,
            exact_pixel=False,
            custom_target=None,
            custom_tol=None,
        )
        is expected
    )


def test_run_step_executes_and_propagates_exit_code(capsys):
    assert G.run_step(["-c", "print('hello-run'); raise SystemExit(3)"]) == 3
    assert "hello-run" in capsys.readouterr().out


def test_normalize_color():
    assert S.normalize_color("") is None
    assert S.normalize_color("transparent") is None
    assert S.normalize_color("rgba(0, 0, 0, 0)") is None
    assert S.normalize_color("rgb(255, 0, 16)") == "#ff0010"
    assert S.normalize_color("#123456") == "#123456"


def test_sanitize_css_value():
    assert S.sanitize_css_value("  16px  24px ; color: red") == "16px 24px"
    assert S.sanitize_css_value("a{b}") == "a"
    assert S.sanitize_css_value("x\ny") == "x"
    assert S.sanitize_css_value(None) == ""


def test_parse_hex_rgb():
    assert S.parse_hex_rgb("#A1B2C3") == (161, 178, 195)
    assert S.parse_hex_rgb(" #000000 ") == (0, 0, 0)
    assert S.parse_hex_rgb("red") is None
    assert S.parse_hex_rgb("#123") is None
    assert S.parse_hex_rgb(123456) is None


def test_chroma_and_chromatic_threshold():
    assert S.color_chroma("#ff0000") == 255
    assert S.color_chroma("nope") == 0
    assert S.is_chromatic("#ff0000") is True
    assert S.is_chromatic("#808080") is False
    assert S.is_chromatic("#2e3b40") is False  # chroma 64-46=18 < 40


def test_color_distance():
    assert S.color_distance("#000000", "#ffffff") == 255
    assert S.color_distance("#ff0000", "#ff0010") == 16
    assert S.color_distance("bad", "#ffffff") == 255


def test_parse_px():
    assert S.parse_px("12px") == 12.0
    assert S.parse_px(" 1.5px ") == 1.5
    assert S.parse_px("12") is None
    assert S.parse_px("1em") is None
