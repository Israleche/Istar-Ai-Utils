"""Action recording, redaction and best-effort replay."""

import json
import threading

import pytest

from istar_surf import recording


def _write_lines(path, lines):
    path.write_text("".join(line + "\n" for line in lines), encoding="utf-8")


def test_record_load_roundtrip(tmp_path):
    path = tmp_path / "actions.jsonl"
    recorder = recording.Recorder(path)
    first = recorder.record("desktop_click", {"hwnd": 42, "x": 10, "y": 20}, duration_ms=12.5)
    second = recorder.record(
        "browser_fill", {"selector": "#q", "text": "hello"}, ok=False, summary="timeout"
    )
    assert first["args"] == {"hwnd": 42, "x": 10, "y": 20}
    assert first["result"] == {"ok": True, "summary": "ok"}
    assert first["duration_ms"] == 12.5
    assert isinstance(first["ts"], float)

    records, skipped = recording.load_records(path)
    assert skipped == 0
    assert [record["action"] for record in records] == ["desktop_click", "browser_fill"]
    assert records[1]["result"] == {"ok": False, "summary": "timeout"}
    assert records[1]["duration_ms"] is None
    assert second["args"]["text"] == "hello"


def test_redaction_by_key_is_recursive(tmp_path):
    path = tmp_path / "actions.jsonl"
    recording.Recorder(path).record(
        "login",
        {
            "user": "isra",
            "password": "hunter2",
            "API_KEY": "plain",
            "nested": {"authorization": "Basic abc", "keep": "visible"},
            "headers": [{"cookie": "sid=1"}, {"accept": "json"}],
        },
    )
    raw = path.read_text(encoding="utf-8")
    assert "hunter2" not in raw
    assert "Basic abc" not in raw
    assert "sid=1" not in raw
    records, skipped = recording.load_records(path)
    assert skipped == 0
    args = records[0]["args"]
    assert args["user"] == "isra"
    assert args["password"] == recording.REDACTED
    assert args["API_KEY"] == recording.REDACTED
    assert args["nested"]["authorization"] == recording.REDACTED
    assert args["nested"]["keep"] == "visible"
    assert args["headers"][0]["cookie"] == recording.REDACTED
    assert args["headers"][1]["accept"] == "json"


@pytest.mark.parametrize(
    "secret",
    [
        "sk-proj-abcdefghijklmnop1234",
        "ghp_" + "a" * 36,
        "AKIAIOSFODNN7EXAMPLE",
        "Bearer abcdefghijklmnop",
        "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N",
    ],
)
def test_redaction_by_value_pattern(tmp_path, secret):
    path = tmp_path / "actions.jsonl"
    recording.Recorder(path).record(
        "http_request",
        {"url": "https://example.test", "note": f"using {secret} now"},
        ok=False,
        summary=f"failed with {secret}",
    )
    raw = path.read_text(encoding="utf-8")
    assert secret not in raw
    assert recording.REDACTED in raw


def test_redaction_bounds_and_odd_values():
    redacted = recording.redact_args(
        {
            "long": "x" * (recording.MAX_TEXT + 10),
            "nan": float("nan"),
            "object": object(),
            "flag": True,
            "nothing": None,
        }
    )
    assert redacted["long"].endswith(recording.TRUNCATED)
    assert len(redacted["long"]) == recording.MAX_TEXT + len(recording.TRUNCATED)
    assert redacted["nan"] == "nan"
    assert redacted["object"] == "<object>"
    assert redacted["flag"] is True
    assert redacted["nothing"] is None
    deep = {"a": {"b": {"c": {"d": {"e": {"f": {"g": {"h": "too deep"}}}}}}}}
    assert (
        recording.redact_args(deep)["a"]["b"]["c"]["d"]["e"]["f"]["g"]["h"] == recording.TRUNCATED
    )


def test_rotation_keeps_one_backup(tmp_path):
    path = tmp_path / "actions.jsonl"
    recorder = recording.Recorder(path, max_bytes=1)
    for action in ("a", "b", "c"):
        recorder.record(action)

    backup = path.with_name(path.name + ".1")
    assert backup.exists()
    current_records, current_skipped = recording.load_records(path)
    backup_records, backup_skipped = recording.load_records(backup)
    assert current_skipped == backup_skipped == 0
    assert [record["action"] for record in current_records] == ["c"]
    assert [record["action"] for record in backup_records] == ["b"]


def test_malformed_lines_are_skipped_with_count(tmp_path):
    path = tmp_path / "actions.jsonl"
    valid = json.dumps(
        {"ts": 1.0, "action": "click", "args": {}, "result": {"ok": True, "summary": "ok"}}
    )
    _write_lines(
        path,
        [
            valid,
            "not json at all",
            "[1, 2, 3]",
            json.dumps({"ts": 1.0, "action": ""}),  # empty action
            json.dumps({"ts": "yesterday", "action": "click"}),  # bad ts
            json.dumps({"ts": 1.0, "action": "click", "args": "nope"}),  # bad args
            json.dumps({"ts": 1.0, "action": "click", "result": {"ok": "yes"}}),
            "",
            "   ",
        ],
    )
    records, skipped = recording.load_records(path)
    assert skipped == 6
    assert len(records) == 1
    assert records[0]["action"] == "click"


def test_load_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        recording.load_records(tmp_path / "absent.jsonl")


def test_load_respects_limit(tmp_path):
    path = tmp_path / "actions.jsonl"
    recorder = recording.Recorder(path)
    for index in range(5):
        recorder.record(f"action-{index}")
    records, skipped = recording.load_records(path, limit=2)
    assert skipped == 0
    assert [record["action"] for record in records] == ["action-0", "action-1"]


def test_recorder_thread_safe_append(tmp_path):
    path = tmp_path / "actions.jsonl"
    recorder = recording.Recorder(path, max_bytes=1024 * 1024)

    def worker(worker_id):
        for index in range(25):
            recorder.record(f"w{worker_id}-{index}", {"worker": worker_id})

    threads = [threading.Thread(target=worker, args=(worker_id,)) for worker_id in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    records, skipped = recording.load_records(path)
    assert skipped == 0
    assert len(records) == 200
    assert recorder.errors == 0


def test_record_rejects_invalid_inputs(tmp_path):
    recorder = recording.Recorder(tmp_path / "actions.jsonl")
    with pytest.raises(ValueError):
        recorder.record("")
    with pytest.raises(ValueError):
        recorder.record("click", duration_ms=-1)
    with pytest.raises(ValueError):
        recorder.record("click", duration_ms=float("nan"))
    with pytest.raises(TypeError):
        recorder.record("click", ["not", "a", "mapping"])
    with pytest.raises(ValueError):
        recording.Recorder(tmp_path / "other.jsonl", max_bytes=0)


def test_roundtrip_record_load_replay_with_fake_executor(tmp_path):
    path = tmp_path / "actions.jsonl"
    recorder = recording.Recorder(path)
    recorder.record("open", {"url": "https://example.test"})
    recorder.record("fill", {"selector": "#q", "text": "hello"})
    recorder.record("close", {})

    calls = []

    def executor(action, args):
        calls.append((action, args))
        return f"done:{action}"

    records, skipped = recording.load_records(path)
    assert skipped == 0
    report = recording.replay(records, executor)

    assert [call[0] for call in calls] == ["open", "fill", "close"]
    assert calls[1][1] == {"selector": "#q", "text": "hello"}
    assert report.ok
    assert not report.halted
    assert report.completed == 3
    assert [step.value for step in report.steps] == ["done:open", "done:fill", "done:close"]
    assert all(step.error is None for step in report.steps)


def test_replay_halt_on_error():
    records = [{"ts": 1.0, "action": action} for action in ("a", "b", "c")]
    calls = []

    def executor(action, args):
        calls.append(action)
        if action == "b":
            raise RuntimeError("boom")
        return action.upper()

    halted_report = recording.replay(records, executor)
    assert calls == ["a", "b"]
    assert halted_report.halted
    assert not halted_report.ok
    assert [step.ok for step in halted_report.steps] == [True, False]
    assert halted_report.steps[1].error == "RuntimeError: boom"
    assert halted_report.completed == 1

    calls.clear()
    full_report = recording.replay(records, executor, halt_on_error=False)
    assert calls == ["a", "b", "c"]
    assert not full_report.halted
    assert [step.ok for step in full_report.steps] == [True, False, True]


def test_replay_validates_before_executing():
    records = [
        {"ts": 1.0, "action": "ok"},
        {"ts": 1.0, "action": ""},  # invalid
    ]
    calls = []

    def executor(action, args):
        calls.append(action)
        return action

    with pytest.raises(ValueError):
        recording.replay(records, executor)
    assert calls == []


def test_replay_does_not_mutate_records():
    records = [{"ts": 1.0, "action": "open", "args": {"url": "https://example.test"}}]

    def executor(action, args):
        args["url"] = "mutated"
        return action

    recording.replay(records, executor)
    assert records[0]["args"] == {"url": "https://example.test"}


def test_replay_measures_duration_with_injected_clock():
    ticks = iter([10.0, 10.25])
    records = [{"ts": 1.0, "action": "slow"}]
    report = recording.replay(records, lambda action, args: action, clock=lambda: next(ticks))
    assert report.steps[0].duration_ms == 250.0
