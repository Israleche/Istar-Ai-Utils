"""Regression tests for html-token-validator.py.

The validator decides whether generated HTML respects the design-token
contract: it must flag hardcoded colors in <style>/inline styles while
allowing the documented exceptions (Chart.js inside <script>, brand rgba,
external asset URLs, var() fallbacks). A silent change in those rules would
let non-token HTML pass. These tests pin each rule on small synthetic
documents; pytest-based so the repository's pytest CI runs them.
"""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "html-token-validator.py"
SPEC = importlib.util.spec_from_file_location("html_token_validator", SCRIPT)
H = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(H)

IMPORT = '<link rel="stylesheet" href="design-tokens.css">'
FIVE_TOKENS = "".join(f"var(--color-t{i}) " for i in range(5))


def _errors(content: str) -> list[str]:
    return H.validate_html(content, Path("sample.html")).errors


def _warnings(content: str) -> list[str]:
    return H.validate_html(content, Path("sample.html")).warnings


def test_missing_tokens_import_is_an_error():
    assert any("Missing design-tokens.css import" in e for e in _errors("<p>hi</p>"))


def test_hex_color_in_style_block_is_an_error():
    html = f"<style>.a {{ color: #ff0000; }}</style>{IMPORT}"
    assert any("Hardcoded hex color in <style>" in e for e in _errors(html))


def test_hex_in_script_block_is_allowed():
    html = f"<script>const c = '#ff0000';</script>{IMPORT}"
    assert _errors(html) == []


def test_hex_in_external_url_context_is_allowed():
    html = f'<img src="https://images.pexels.com/x#ff0000.png">{IMPORT}'
    assert _errors(html) == []


def test_brand_rgba_allowed_but_foreign_rgba_flagged():
    brand = f"<style>.a {{ background: rgba(59, 130, 246, 0.5); }}</style>{IMPORT}"
    foreign = f"<style>.a {{ background: rgba(1, 2, 3, 0.5); }}</style>{IMPORT}"
    assert _errors(brand) == []
    assert any("Hardcoded rgba color" in e for e in _errors(foreign))


def test_var_fallback_is_not_flagged():
    html = f"<style>.a {{ color: var(--color-fg, #fff); }}</style>{IMPORT}"
    assert _errors(html) == []


def test_inline_style_hardcoded_color_is_flagged():
    html = f'<div style="color:#ff0000">x</div>{IMPORT}'
    assert any("inline style" in e for e in _errors(html))


def test_low_token_usage_warns_and_five_tokens_does_not():
    assert any("Low token usage" in w for w in _warnings(IMPORT))
    html = f"<style>.a {{ color: {FIVE_TOKENS}; }}</style>{IMPORT}"
    assert not any("Low token usage" in w for w in _warnings(html))


def test_is_inside_block():
    content = "<style>a</style><style>b</style>"
    assert H.is_inside_block(content, content.index("a"), "<style", "</style>")
    assert not H.is_inside_block(content, 0, "<style", "</style>")


def test_is_allowed_rgba_matches_only_brand():
    assert H.is_allowed_rgba("rgba(59, 130, 246, 0.5)")
    assert H.is_allowed_rgba("rgba(0, 0, 0, 0.2)")
    assert not H.is_allowed_rgba("rgba(1, 2, 3, 0.5)")


def test_get_context_clamps_bounds():
    assert H.get_context("0123456789", 0, chars=3) == "012"
    assert H.get_context("0123456789", 10, chars=3) == "789"


def test_validate_file_reports_path(tmp_path: Path):
    f = tmp_path / "page.html"
    f.write_text(f"<style>.a {{ color: #ff0000; }}</style>{IMPORT}")
    result = H.validate_file(f)
    assert result.file_path == f
    assert not result.passed
