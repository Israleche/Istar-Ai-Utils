"""Smoke tests for the canonicalization and attribution core of prefix_diff.py.

These cover the pure helpers (no CLI, no network): the canonical view the
migration probe compares, the fingerprint, and the diff attribution. They
pin the behaviours the detector depends on so a refactor cannot silently
change what counts as an "edit" between two requests.
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prefix_diff as P  # noqa: E402


def test_clean_drops_none_and_collapses_integral_floats():
    # None is dropped from dict values, not from list items (list order is content)
    assert P.clean({"a": None, "b": 1.0, "c": 1.5, "d": [None, 2.0]}) == {
        "b": 1,
        "c": 1.5,
        "d": [None, 2],
    }


def test_fp_is_order_insensitive_and_strips_wire():
    assert P.fp({"b": 1.0, "a": None, "_wire": 3}) == P.fp({"b": 1})
    assert P.fp([{"_wire": 0, "x": "é"}]) == '[{"x":"é"}]'


def test_canon_blocks_string_trims_and_wraps():
    blocks, sigs, texts = P.canon_blocks("  hello  ")
    assert blocks == [{"type": "text", "text": "hello", "_wire": 0}]
    assert sigs == [] and texts == {}


def test_canon_blocks_drops_whitespace_text_and_cache_control():
    blocks, _, _ = P.canon_blocks(
        [
            {"type": "text", "text": "   "},
            {"type": "text", "text": "x", "cache_control": {"type": "ephemeral"}},
        ]
    )
    assert blocks == [{"type": "text", "text": "x", "_wire": 1}]


def test_canon_blocks_extracts_thinking_but_keeps_text_by_signature():
    blocks, sigs, texts = P.canon_blocks(
        [
            {"type": "thinking", "thinking": "abc", "signature": "sig1"},
            {"type": "redacted_thinking", "data": "red1"},
        ]
    )
    assert blocks == []
    assert sigs == [(0, "sig1"), (1, "red1")]
    assert texts == {"sig1": "abc"}


def test_canon_blocks_tool_result_string_content_is_wrapped():
    blocks, _, _ = P.canon_blocks(
        [
            {
                "type": "tool_result",
                "tool_use_id": "t1",
                "content": "res",
                "is_error": False,
            }
        ]
    )
    b = blocks[0]
    assert "is_error" not in b
    assert b["content"][0]["type"] == "text" and b["content"][0]["text"] == "res"


def test_canon_blocks_url_image_drops_url_and_marks_type():
    blocks, _, _ = P.canon_blocks(
        [
            {
                "type": "image",
                "source": {
                    "type": "url",
                    "url": "https://x/y.png",
                    "media_type": "image/png",
                },
            },
        ]
    )
    assert blocks[0]["type"] == "image_url"
    assert "url" not in blocks[0]["source"]


def test_canon_tool_entry_defaults_are_canonical():
    explicit = P.canon_tool_entry(
        {
            "name": "t",
            "type": "custom",
            "description": "",
            "allowed_callers": ["direct"],
            "input_schema": {},
        }
    )
    implied = P.canon_tool_entry({"name": "t", "input_schema": {}})
    assert P.fp(explicit) == P.fp(implied)
    assert (
        explicit.get("strict") is False
        and explicit.get("eager_input_streaming") is False
    )


def test_first_diff_char():
    assert P.first_diff_char("abc", "abc") == -1
    assert P.first_diff_char("abc", "abd") == 2
    assert P.first_diff_char("ab", "abc") == 2


def test_excerpt_marks_truncation_and_escapes_newlines():
    assert P.excerpt("hello world", 6, width=5) == "hello world"
    assert P.excerpt("a\nb" + "x" * 50, 4, width=5).endswith("...")
    assert "\\n" in P.excerpt("a\nb", 1, width=2)


def test_attribute_representation_only_and_position():
    assert P.attribute("x", "same", "same") == "x changed (representation only)"
    assert "char 1" in P.attribute("x", "ab", "ac")


def test_diff_system_equal_text_and_change():
    block = {"type": "text", "text": "abc"}
    assert P.diff_system([block], [dict(block)]) == []
    notes = P.diff_system([block], [{"type": "text", "text": "abd"}])
    assert len(notes) == 1 and notes[0].startswith("system[0] changed at char 2")
    assert P.diff_system([], [block])[0].startswith("system[0] added")
    assert P.diff_system([block], [])[0].startswith("system[0] removed")


def test_diff_tools_added_changed_and_flag():
    ta = ({"t1": {"description": "a"}}, {}, set())
    tb = ({"t1": {"description": "b"}, "t2": {"description": "c"}}, {}, set())
    notes, set_changed = P.diff_tools(ta, tb)
    assert any("t1 description changed" in n for n in notes)
    assert any(n == "tools: t2 added" for n in notes)
    assert set_changed is True


@pytest.mark.parametrize(
    "body,expected",
    [
        ({}, False),
        ({"compaction": None}, False),
        ({"compaction": {}}, True),
    ],
)
def test_is_compaction_request(body, expected):
    assert P.is_compaction_request(body) is expected
