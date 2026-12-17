"""Smoke tests for the offline helpers of drop_block_probe.py.

The probe talks to the API in its main flow; these tests pin only the pure
pieces that decide what it sends and how it reads a capture or a response
(capture loading, thinking counting, block identity, validation, request
shaping, credential hiding and error parsing). No network, no credentials.
"""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drop_block_probe as D  # noqa: E402

BODY = {"model": "m", "messages": [{"role": "user", "content": "hi"}]}


def test_iter_lines_skips_blanks_and_rejects_bad_json(tmp_path: Path):
    f = tmp_path / "cap.jsonl"
    f.write_text('{"a": 1}\n\n{"b": 2}\n')
    assert list(D.iter_lines(f)) == [(1, {"a": 1}), (3, {"b": 2})]
    f.write_text('{"a": 1}\nnot json\n')
    with pytest.raises(SystemExit):
        list(D.iter_lines(f))


def test_load_capture_groups_by_conversation_and_skips_compaction(
    tmp_path: Path, capsys
):
    f = tmp_path / "cap.jsonl"
    lines = [
        {"request": {**BODY}, "conversation_id": "c1"},
        {"request": {**BODY}},
        {**BODY},
        {"request": {**BODY, "compaction": {}}},
    ]
    f.write_text("\n".join(json.dumps(x) for x in lines) + "\n")
    convs = D.load_capture(str(tmp_path))
    assert set(convs) == {"c1", "cap"}
    assert [label for label, _b, _h in convs["c1"]] == ["cap.jsonl:1"]
    assert [label for label, _b, _h in convs["cap"]] == ["cap.jsonl:2", "cap.jsonl:3"]
    assert "skipped 1 compaction request(s)" in capsys.readouterr().err


def test_load_capture_rejects_non_body_and_empty_dir(tmp_path: Path):
    f = tmp_path / "x.jsonl"
    f.write_text('{"no_messages": 1}\n')
    with pytest.raises(SystemExit):
        D.load_capture(str(f))
    empty = tmp_path / "empty"
    empty.mkdir()
    with pytest.raises(SystemExit):
        D.load_capture(str(empty))


def test_count_thinking():
    body = {
        "messages": [
            {
                "content": [
                    {"type": "thinking"},
                    {"type": "redacted_thinking"},
                    {"type": "text"},
                ]
            },
            {"content": "plain"},
        ]
    }
    assert D.count_thinking(body) == 2
    assert D.count_thinking(BODY) == 0


def test_estimate_input_tokens_excludes_image_payload():
    with_url = {
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {"type": "url", "url": "https://x/" + "y" * 4000},
                    }
                ],
            }
        ]
    }
    assert isinstance(D.estimate_input_tokens(with_url), int)
    assert D.estimate_input_tokens(with_url) < 200  # the URL itself is not counted


def test_resolve_block():
    body = {"messages": [{"content": [{"type": "thinking", "signature": "s"}]}]}
    assert D.resolve_block(body, "messages.0.content.0") == {
        "type": "thinking",
        "signature": "s",
    }
    assert D.resolve_block(body, "system.0.content.0") is None
    assert D.resolve_block(body, "messages.9.content.0") is None
    assert D.resolve_block(body, "messages.x.content.0") is None
    assert (
        D.resolve_block({"messages": [{"content": "str"}]}, "messages.0.content.0")
        is None
    )


def test_block_key_prefers_signature_then_data_then_path():
    sig = D.block_key({"type": "thinking", "signature": "abc"}, "p1")
    assert sig.startswith("sig:") and sig == D.block_key(
        {"type": "thinking", "signature": "abc"}, "other"
    )
    assert D.block_key({"type": "redacted_thinking", "data": "d"}, "p").startswith(
        "data:"
    )
    assert D.block_key({"type": "thinking"}, "p2") == "path:p2"


def test_digests_structure_and_sensitivity():
    body = {
        "system": "s",
        "tools": [],
        "messages": [
            {
                "role": "user",
                "content": [{"type": "thinking", "thinking": "t", "signature": "sig"}],
            }
        ],
    }
    d1 = D.digests(body)
    assert set(d1) == {"system", "tools", "messages_before_thinking"}
    if D.prefix_diff is not None:
        assert len(d1["messages_before_thinking"]) == 1
        assert d1["messages_before_thinking"][0]["path"].startswith("messages.")
    d2 = D.digests({**body, "system": "different"})
    assert d1["system"] != d2["system"]


def test_validate_clean_and_problem_cases():
    convs = {"c": [("lbl", BODY, {})]}
    assert D.validate(convs) == []
    problems = D.validate(
        {
            "c": [
                ("lbl", {"messages": []}, {"Authorization": "Bearer x"}),
                (
                    "lbl2",
                    {
                        "model": "m",
                        "messages": [{"content": [{"type": "thinking"}]}],
                        "mcp_servers": [{"name": "srv", "authorization_token": "t"}],
                    },
                    {},
                ),
            ],
        }
    )
    text = "\n".join(problems)
    assert "looks like a credential" in text
    assert "no model" in text
    assert "authorization_token" in text
    assert "thinking block has no signature" in text


def test_prepare_shapes_only_outside_the_compared_prefix():
    original = {
        "model": "old",
        "thinking": {
            "type": "enabled",
            "budget_tokens": 1024,
            "block_binding": {"prefix_mismatch_behavior": "x", "undocumented": 1},
        },
        "temperature": 0.5,
        "top_p": 0.9,
        "tools": [{"name": "t"}],
    }
    shaped, notes = D.prepare(original, mode="preserve", stream=True)
    assert (
        original["thinking"]["type"] == "enabled"
    )  # deep copy: the capture is untouched
    assert shaped["thinking"]["type"] == "adaptive"
    assert shaped["thinking"]["block_binding"] == {
        "prefix_mismatch_behavior": "preserve"
    }
    assert shaped["temperature"] == 1 and "top_p" not in shaped
    assert shaped["tool_choice"] == {"type": "none"}
    assert shaped["stream"] is True and shaped["max_tokens"] == 16
    assert any("enabled" in n for n in notes) and any(
        "undocumented" in n for n in notes
    )


def test_prepare_adds_adaptive_when_thinking_absent():
    shaped, notes = D.prepare(BODY, mode="drop")
    assert shaped["thinking"]["type"] == "adaptive"
    assert any("no thinking configuration" in n for n in notes)


def test_hide_credentials_replaces_secret_forms():
    secret = "probe-secret-0123456789abcdef"
    sent = {"authorization": "Bearer " + secret}
    raw = json.dumps({"echo": secret, "escaped": secret.replace("e", "e")}).encode()
    out_raw, out_headers = D.hide_credentials(raw, {"h": "x " + secret}, sent)
    assert secret.encode() not in out_raw
    assert secret not in out_headers["h"]
    assert D.NOT_SHOWN in out_raw.decode()
    # a short value is not hidden
    raw2, _ = D.hide_credentials(b"tiny", {}, {"k": "Bearer ab"})
    assert raw2 == b"tiny"


def test_plain_url_prints_printable_and_refuses_risky():
    assert (
        D.plain_url("https://api.example.com:8443/v1")
        == "https://api.example.com:8443/v1"
    )
    # a query or fragment would swallow the API path: refused whole
    assert D.plain_url("https://api.example.com/v1?x=1") is None
    assert D.plain_url("https://api.example.com/v1#f") is None
    assert D.plain_url("https://user:pw@example.com/") is None
    assert D.plain_url("http://exa mple.com") is None
    assert D.plain_url("https://[::1]:8080/") == "https://[::1]:8080/"


def test_printable_and_error_message():
    assert D.printable("a\x1bb\nc") == "a b c"
    assert D.error_message({"error": {"message": "boom"}}) == "boom"
    assert D.error_message({"error": "plain"}) == "plain"
    assert D.error_message({"error": {}}) is None
    assert D.error_message("notadict") is None


def test_parse_body_non_stream_contract():
    ok = json.dumps({"id": "m", "input_transformations": []}).encode()
    msg, tr = D.parse_body(200, ok, streamed=False)
    assert msg["id"] == "m" and tr == []
    msg, tr = D.parse_body(200, json.dumps({"id": "m"}).encode(), streamed=False)
    assert tr is None  # 200 without the key: caller must not read it as clean
    msg, tr = D.parse_body(400, b"not json", streamed=False)
    assert msg["type"] == "unparsable" and tr == []


def test_parse_body_streamed_reads_message_start_and_delta():
    events = "\n".join(
        [
            'data: {"type": "message_start", "message": {"id": "m", "input_transformations": ["a"]}}',
            'data: {"type": "message_delta", "input_transformations": ["b"]}',
        ]
    ).encode()
    msg, tr = D.parse_body(200, events, streamed=True)
    assert msg["id"] == "m" and tr == ["b"]


def test_stream_error_only_before_message_start():
    err = b'data: {"type": "error", "error": {"type": "overloaded_error"}}'
    assert D.stream_error({"stream": True}, 200, err) == {"type": "overloaded_error"}
    # once message_start is seen, a later error is a mid-stream cut left to parse_body
    after = b'data: {"type": "message_start", "message": {}}\n' + err
    assert D.stream_error({"stream": True}, 200, after) is None
    assert D.stream_error({"stream": True}, 500, err) is None
    assert D.stream_error({}, 200, err) is None
