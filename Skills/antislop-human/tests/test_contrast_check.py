"""Regression tests for contrast-check.py.

The checker is the accessibility gate of the hub: it computes WCAG contrast
for color pairings. A silent error in the luminance math would let an
inaccessible pairing pass, so these tests pin the WCAG reference numbers and
the parsing rules on small synthetic inputs.
"""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "contrast-check.py"
SPEC = importlib.util.spec_from_file_location("contrast_check", SCRIPT)
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)


def test_parse_hex_forms():
    assert C.parse_hex("#FFFFFF") == (255, 255, 255)
    assert C.parse_hex("000") == (0, 0, 0)
    assert C.parse_hex(" ABC ") == (170, 187, 204)


@pytest.mark.parametrize("bad", ["#GGG", "#12345", "zzzzzz"])
def test_parse_hex_rejects_invalid(bad):
    with pytest.raises(ValueError):
        C.parse_hex(bad)


def test_parse_pairing_hex_and_named():
    assert C.parse_pairing("White on #333333") == ((255, 255, 255), (51, 51, 51))
    assert C.parse_pairing("#555555 on black") == ((85, 85, 85), (0, 0, 0))


def test_parse_pairing_rejects_unknown_and_single():
    with pytest.raises(ValueError):
        C.parse_pairing("red on blue")
    with pytest.raises(ValueError):
        C.parse_pairing("#ffffff")


def test_linearize_branches():
    assert C.linearize(0) == 0.0
    assert C.linearize(10) == pytest.approx(10 / 255 / 12.92)  # low branch
    assert C.linearize(255) == pytest.approx(1.0)


def test_luminance_reference_points():
    assert C.luminance((0, 0, 0)) == 0.0
    assert C.luminance((255, 255, 255)) == pytest.approx(1.0)


def test_contrast_ratio_wcag_reference_values():
    # WCAG 2.x classic values: black/white = 21:1, same color = 1:1,
    # #767676 on white ~= 4.54 (the usual "passes AA normal text" gray).
    assert C.contrast_ratio((0, 0, 0), (255, 255, 255)) == pytest.approx(21.0, abs=0.01)
    assert C.contrast_ratio((10, 20, 30), (10, 20, 30)) == pytest.approx(1.0)
    assert C.contrast_ratio((118, 118, 118), (255, 255, 255)) == pytest.approx(
        4.54, abs=0.05
    )
    # symmetric in its arguments
    assert C.contrast_ratio((1, 2, 3), (200, 100, 50)) == C.contrast_ratio(
        (200, 100, 50), (1, 2, 3)
    )


def test_parse_reference_rows(tmp_path: Path):
    doc = tmp_path / "SKILL.md"
    doc.write_text(
        "intro\n"
        f"{C.REFERENCE_HEADER}\n"
        "|---|---|---|---|\n"
        "| White on #333333 | 12.63 | pass | pass |\n"
        "| broken row |\n"
        "| #555555 on black | 3.9 | fail | pass |\n"
        "not a table line\n"
        "| ignored after the table | 1.0 | x | y |\n"
    )
    rows = C.parse_reference_rows(doc)
    assert [r["pairing"] for r in rows] == ["White on #333333", "#555555 on black"]
    assert rows[0]["ratio"] == 12.63 and isinstance(rows[0]["ratio"], float)
    assert rows[1]["normal"] == "fail"


def test_reference_doc_is_next_to_the_script():
    doc = C.reference_doc_path()
    assert doc is not None and Path(doc).name == "SKILL.md"
