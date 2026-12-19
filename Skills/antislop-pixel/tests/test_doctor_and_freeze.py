"""Regression tests for the stdlib-only antislop-pixel scripts doctor.py and freeze.py.

doctor.py reports which tools are missing; freeze.py normalizes captured HTML/CSS
and guards state names/paths against traversal. Both run here without the
playwright/PIL/numpy dependencies the rest of the pipeline needs.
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


D = _load("doctor")
F = _load("freeze")


# ---------------------------------------------------------------- doctor


def test_module_detects_present_and_absent():
    assert D.module("json") is True
    assert D.module("definitely_not_a_module_xyz") is False
    # dotted name whose parent package is missing must return False, not raise
    assert D.module("definitely_not_a_pkg.sub") is False


def test_chromium_never_raises():
    assert isinstance(D.chromium(), bool)


def test_main_reports_all_present(monkeypatch, capsys):
    monkeypatch.setattr(D, "module", lambda name: True)
    monkeypatch.setattr(D, "chromium", lambda: True)
    monkeypatch.setattr(D.shutil, "which", lambda tool: "present")
    assert D.main() == 0
    out = capsys.readouterr().out
    assert "MISS" not in out
    assert "required tools present" in out


def test_main_reports_missing_with_fix_command(monkeypatch, capsys):
    monkeypatch.setattr(D, "module", lambda name: name != "numpy")
    monkeypatch.setattr(D, "chromium", lambda: True)
    monkeypatch.setattr(D.shutil, "which", lambda tool: "present")
    assert D.main() == 1
    out = capsys.readouterr().out
    assert "MISS NumPy -> pip install numpy" in out


# ---------------------------------------------------------------- freeze


def test_safe_state_name_accepts_and_rejects():
    assert F.safe_state_name("hover-2_dark") == "hover-2_dark"
    assert F.safe_state_name(None) == "state"
    assert F.safe_state_name("") == "state"
    # whitespace-only is truthy before the strip, so it ends empty and is rejected
    with pytest.raises(ValueError):
        F.safe_state_name("  ")
    for bad in ("../x", "a/b", "a b", "a\\b", "x.json"):
        with pytest.raises(ValueError):
            F.safe_state_name(bad)


def test_safe_work_path_stays_inside(tmp_path: Path):
    inside = F.safe_work_path(tmp_path, "state/shot.png")
    assert inside.is_relative_to(tmp_path.resolve())
    for bad in ("../escape.png", "..\\escape.png", str(tmp_path.parent / "x.png")):
        with pytest.raises(ValueError):
            F.safe_work_path(tmp_path, bad)


def test_kebab():
    assert F.kebab("backgroundColor") == "background-color"
    assert F.kebab("fontSize") == "font-size"
    assert F.kebab("width") == "width"


def test_absolutize_css_urls():
    css = 'a{background:url("img/a.png")} b{background:url(data:image/png;base64,xx)} c{background:url(#frag)} d{background:url(https://x/y.png)}'
    out = F.absolutize_css_urls(css, "https://site.example/css/main.css")
    assert 'url("https://site.example/css/img/a.png")' in out
    assert "url(data:image/png;base64,xx)" in out
    assert "url(#frag)" in out
    assert "url(https://x/y.png)" in out


def test_strip_noise_removes_scripts_iframes_handlers_and_js_links():
    html = (
        '<script>evil()</script><iframe src="x"></iframe>'
        "<div onclick=\"evil()\" ONMOUSEOVER='x'>k</div>"
        '<base href="http://x/"><link rel="preload" href="a.js">'
        '<link rel="stylesheet" href="a.css">'
    )
    out = F.strip_noise(html)
    assert "<script" not in out and "<iframe" not in out and "<base" not in out
    assert "onclick" not in out and "ONMOUSEOVER" not in out
    assert "a.js" not in out
    assert 'href="a.css"' in out
    assert ">k<" in out


def test_absolutize_html_attrs_only_root_relative():
    html = '<a href="/p">x</a><img src="rel.png"><img src="//cdn/x.png">'
    out = F.absolutize_html_attrs(html, "https://s.example/a/b")
    assert 'href="https://s.example/p"' in out
    assert 'src="rel.png"' in out
    assert 'src="//cdn/x.png"' in out


def test_extract_and_inline_css_inlines_cached_stylesheet():
    head = '<link rel="stylesheet" href="/css/x.css">'
    out, chunks = F.extract_and_inline_css(
        head,
        "https://s.example/",
        cached_css={"https://s.example/css/x.css": "a{background:url(i.png)}"},
    )
    assert "<link" not in out
    assert len(chunks) == 1 and "url(https://s.example/css/i.png)" in chunks[0]


def test_extract_and_inline_css_absolutizes_href_without_cache():
    head = '<link rel="stylesheet" href="/css/x.css">'
    out, chunks = F.extract_and_inline_css(head, "https://s.example/")
    assert 'href="https://s.example/css/x.css"' in out
    assert chunks == []


def test_extract_and_inline_css_rewrites_style_block_urls():
    out, _ = F.extract_and_inline_css(
        "<style>a{background:url(i.png)}</style>", "https://s.example/d/"
    )
    assert "url(https://s.example/d/i.png)" in out
