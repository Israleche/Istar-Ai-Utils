"""Plan-execute-verify-recover task loop."""

import pytest

from istar_surf import recording, task


def test_happy_path_runs_all_steps():
    calls = []

    def executor(tool, args):
        calls.append((tool, args))
        if tool == "list_windows":
            return ["Calculator"]
        return f"focused hwnd={args['hwnd']}"

    steps = [
        task.Step("list_windows"),
        task.Step("focus_window", {"hwnd": 7}, expect="focused"),
    ]
    result = task.TaskRunner(executor).run("focus the calculator", steps)

    assert result.status == "done"
    assert result.ok
    assert result.reason == "ok"
    assert [call[0] for call in calls] == ["list_windows", "focus_window"]
    assert calls[1][1] == {"hwnd": 7}
    assert [item.ok for item in result.results] == [True, True]
    assert [item.attempts for item in result.results] == [1, 1]
    assert all(item.duration_ms >= 0 for item in result.results)
    assert result.trace_path is None


def test_expect_string_failure_retries_then_succeeds():
    outputs = iter(["starting", "ready"])
    calls = []

    def executor(tool, args):
        calls.append(tool)
        return next(outputs)

    step = task.Step("wait_ready", expect="ready", max_retries=1)
    result = task.TaskRunner(executor).run("wait", [step])

    assert result.status == "done"
    assert calls == ["wait_ready", "wait_ready"]
    assert result.results[0].attempts == 2
    assert result.results[0].value == "ready"


def test_expect_string_failure_exhausts_retries():
    calls = []

    def executor(tool, args):
        calls.append(tool)
        return "starting"

    step = task.Step("wait_ready", expect="ready", max_retries=2)
    result = task.TaskRunner(executor).run("wait", [step])

    assert result.status == "failed"
    assert len(calls) == 3
    assert result.results[0].attempts == 3
    assert "ready" in result.reason


def test_expect_dict_is_subset_match():
    step = task.Step("control_status", expect={"state": "active", "grants": 1})

    passing = task.TaskRunner(lambda tool, args: {"state": "active", "grants": 1, "budget": 9})
    assert passing.run("status", [step]).status == "done"

    failing = task.TaskRunner(lambda tool, args: {"state": "idle"})
    result = failing.run("status", [step])
    assert result.status == "failed"
    assert "grants" in result.reason


def test_expect_callable_bool_and_verdict():
    ok_step = task.Step("count", expect=lambda step, value: value > 2)
    assert task.TaskRunner(lambda tool, args: 3).run("count", [ok_step]).status == "done"

    seen = []

    def matcher(step, value):
        seen.append((step.tool, value))
        return task.Verdict(value > 10, "too small", retryable=False)

    step = task.Step("count", expect=matcher, max_retries=5)
    result = task.TaskRunner(lambda tool, args: 3).run("count", [step])

    assert result.status == "failed"
    assert result.results[0].attempts == 1
    assert result.reason == "too small"
    assert seen == [("count", 3)]


def test_executor_exception_is_captured_and_retried():
    calls = []

    def flaky(tool, args):
        calls.append(tool)
        if len(calls) == 1:
            raise RuntimeError("worker busy")
        return "ok"

    result = task.TaskRunner(flaky).run("go", [task.Step("desktop_click", max_retries=1)])
    assert result.status == "done"
    assert result.results[0].attempts == 2

    def broken(tool, args):
        raise ValueError("bad args")

    failed = task.TaskRunner(broken).run("go", [task.Step("desktop_click", max_retries=0)])
    assert failed.status == "failed"
    assert failed.reason.startswith("ValueError: bad args")


class _CountingPolicy(task.ScriptedPolicy):
    def __init__(self, steps, replans):
        super().__init__(steps, replans=replans)
        self.replan_calls = 0

    def replan(self, goal, history, failed):
        self.replan_calls += 1
        return super().replan(goal, history, failed)


def test_replan_runs_once_then_fails():
    policy = _CountingPolicy(
        [task.Step("open", expect="opened")],
        [[task.Step("open_alt", expect="opened")]],
    )
    calls = []

    def executor(tool, args):
        calls.append(tool)
        return "still closed"

    result = task.TaskRunner(executor, policy=policy).run("open it")

    assert result.status == "failed"
    assert policy.replan_calls == 1
    assert [item.step.tool for item in result.results] == ["open", "open_alt"]
    assert calls == ["open", "open", "open_alt", "open_alt"]


def test_replan_without_new_steps_fails():
    policy = task.ScriptedPolicy([task.Step("open", expect="opened")])
    result = task.TaskRunner(lambda tool, args: "closed", policy=policy).run("open")

    assert result.status == "failed"
    assert "replan produced no steps" in result.reason


def test_heuristic_policy_drops_failed_and_completed_steps():
    steps = [
        task.Step("probe"),
        task.Step("flaky", expect="fine", max_retries=0),
        task.Step("finish"),
    ]
    policy = task.HeuristicPolicy(steps)
    calls = []

    def executor(tool, args):
        calls.append(tool)
        return "broken" if tool == "flaky" else "ok"

    result = task.TaskRunner(executor, policy=policy).run("run it")

    assert result.status == "done"
    assert calls == ["probe", "flaky", "finish"]
    assert [item.ok for item in result.results] == [True, False, True]


def test_scripted_policy_supplies_the_initial_plan():
    policy = task.ScriptedPolicy([task.Step("a"), task.Step("b")])
    calls = []

    result = task.TaskRunner(lambda tool, args: calls.append(tool) or "ok", policy=policy).run(
        "goal"
    )

    assert result.status == "done"
    assert calls == ["a", "b"]


def test_run_requires_steps_or_policy():
    with pytest.raises(ValueError, match="steps or a policy"):
        task.TaskRunner(lambda tool, args: "ok").run("goal")


def test_unknown_tool_is_rejected_before_execution():
    calls = []
    runner = task.TaskRunner(lambda tool, args: calls.append(tool), known_tools={"list_windows"})

    with pytest.raises(task.PlanError, match="unknown tool"):
        runner.validate_plan([task.Step("delete_everything")])

    result = runner.run("delete", [task.Step("delete_everything")])
    assert result.status == "failed"
    assert "unknown tool" in result.reason
    assert calls == []


def test_duplicate_and_malformed_steps_are_rejected():
    runner = task.TaskRunner(lambda tool, args: "ok")

    with pytest.raises(task.PlanError, match="duplicates"):
        runner.validate_plan([task.Step("tick", {"n": 1}), task.Step("tick", {"n": 1})])
    with pytest.raises(task.PlanError, match="no tool name"):
        runner.validate_plan([task.Step("")])
    with pytest.raises(task.PlanError, match="on_fail"):
        runner.validate_plan([task.Step("tick", on_fail="explode")])
    with pytest.raises(task.PlanError, match="args must be a dict"):
        runner.validate_plan([task.Step("tick", args=["not", "a", "dict"])])
    with pytest.raises(task.PlanError, match="max_retries"):
        runner.validate_plan([task.Step("tick", max_retries=True)])


def test_plan_over_max_steps_is_rejected():
    steps = [task.Step("tick", {"n": index}) for index in range(3)]
    runner = task.TaskRunner(lambda tool, args: "ok", max_steps=2)

    result = runner.run("too much", steps)

    assert result.status == "failed"
    assert "over the limit of 2" in result.reason
    assert result.results == ()


def test_recorder_trace_is_valid_jsonl(tmp_path):
    path = tmp_path / "task.jsonl"
    recorder = recording.Recorder(path)

    def executor(tool, args):
        if tool == "flaky":
            return "bad"
        return {"state": "active"}

    steps = [
        task.Step("status", {"api_key": "sk-live-should-not-be-stored"}),
        task.Step("flaky", {"fail": True}, expect="good", max_retries=1),
    ]
    result = task.TaskRunner(executor, recorder=recorder).run("trace it", steps)

    assert result.status == "failed"
    assert result.trace_path == str(path)
    records, skipped = recording.load_records(path)
    assert skipped == 0
    assert [record["action"] for record in records] == ["status", "flaky", "flaky"]
    assert records[0]["args"]["api_key"] == recording.REDACTED
    assert records[0]["result"] == {"ok": True, "summary": "ok"}
    assert records[1]["result"]["ok"] is False
    assert all(isinstance(record["duration_ms"], float) for record in records)


def test_destructive_tool_blocked_without_permission():
    calls = []

    def executor(tool, args):
        calls.append(tool)
        return "clicked"

    runner = task.TaskRunner(executor, confirm_tools={"desktop_click"})
    steps = [task.Step("desktop_click", {"x": 1, "y": 2})]

    blocked = runner.run("click", steps)
    assert blocked.status == "blocked"
    assert "allow_destructive" in blocked.reason
    assert blocked.results[-1].attempts == 0
    assert calls == []

    allowed = runner.run("click", steps, allow_destructive=True)
    assert allowed.status == "done"
    assert calls == ["desktop_click"]


def test_on_fail_stop_skips_retry_and_replan():
    policy = task.ScriptedPolicy(
        [task.Step("open", expect="opened", on_fail="stop", max_retries=5)],
        replans=[[task.Step("open_alt")]],
    )
    calls = []

    result = task.TaskRunner(lambda tool, args: calls.append(tool) or "closed", policy=policy).run(
        "go"
    )

    assert result.status == "failed"
    assert calls == ["open"]
