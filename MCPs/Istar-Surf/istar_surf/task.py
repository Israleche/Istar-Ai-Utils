"""Bounded plan-execute-verify-recover loop for agent tasks.

A task is a goal plus a plan of :class:`Step` objects. :class:`TaskRunner`
executes each step through an injected executor, verifies the returned value
against the step's expectation, and recovers according to the step's
``on_fail`` route: bounded retries, then at most one replan through an injected
policy, then an explicit failed result. The patterns applied are the ones a
small module can honour without a model: verify against observable evidence
instead of trusting a tool's success flag, retry only when the failure may be
transient, replan at most once, keep a global step budget, and trace every
attempt.

The module is pure and testable: no network, no model calls. ``Policy`` is a
protocol, so an LLM-backed planner can be injected without touching the runner,
and the executor is any callable, so the same loop works over the IstarSurf
tool surface or a test double. :class:`ScriptedPolicy` and
:class:`HeuristicPolicy` are deterministic implementations.

Guardrails: plans are validated before execution (known tools, duplicates,
malformed steps, size), total work is bounded by ``max_steps``, and tools listed
in ``confirm_tools`` are not executed unless the caller passes
``allow_destructive=True``.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol

from .recording import Recorder

DEFAULT_MAX_STEPS = 50
ON_FAIL_MODES = frozenset({"retry", "replan", "stop"})
MAX_ERROR = 500


@dataclass(frozen=True)
class Step:
    """One planned tool call and how to judge it.

    ``expect`` is the acceptance check: ``None`` accepts any value, a string
    must be a substring of ``str(value)``, a dict must be a shallow subset of a
    mapping value, and a callable receives ``(step, value)`` and returns a
    :class:`Verdict` or a bool.

    ``on_fail`` routes a failed step: ``retry`` retries up to ``max_retries``
    extra attempts and then asks the policy to replan once; ``replan`` skips the
    retries and asks for a replan immediately; ``stop`` ends the task at once.
    """

    tool: str
    args: dict[str, Any] = field(default_factory=dict)
    expect: str | dict[str, Any] | Callable[[Step, Any], Verdict | bool] | None = None
    on_fail: str = "retry"
    max_retries: int = 1
    note: str = ""


@dataclass(frozen=True)
class Verdict:
    """Outcome of verifying one step result.

    ``retryable`` says whether repeating the same call could plausibly help; a
    non-retryable verdict stops the retry loop but still allows the step's
    replan route.
    """

    ok: bool
    reason: str = ""
    retryable: bool = True


@dataclass(frozen=True)
class StepResult:
    """Execution record of one planned step; the last attempt decides it."""

    index: int
    step: Step
    ok: bool
    value: Any = None
    error: str | None = None
    attempts: int = 1
    duration_ms: float = 0.0


@dataclass(frozen=True)
class TaskResult:
    """Final outcome of a run.

    ``status`` is ``done`` (every step of the final plan succeeded), ``failed``
    (a step failed and no recovery remained) or ``blocked`` (a destructive step
    needed explicit permission). ``results`` keeps the per-step history,
    including failures that a replan recovered from.
    """

    status: str
    results: tuple[StepResult, ...] = ()
    reason: str = ""
    trace_path: str | None = None

    @property
    def ok(self) -> bool:
        """True when the task finished successfully."""
        return self.status == "done"


class Policy(Protocol):
    """Injected planning strategy; an LLM-backed one is a separate concern."""

    def plan(self, goal: str) -> list[Step]:
        """Return the initial plan for *goal*."""

    def replan(
        self, goal: str, history: Sequence[StepResult], failed: StepResult
    ) -> list[Step] | None:
        """Return replacement steps for the remainder, or None to give up."""


class ScriptedPolicy:
    """Deterministic policy returning pre-written plans.

    ``replans`` is consumed in order; each item replaces the remaining plan.
    Exhausted replans return None, which makes the runner stop.
    """

    def __init__(
        self, steps: Sequence[Step] = (), *, replans: Sequence[Sequence[Step] | None] = ()
    ) -> None:
        self._steps = list(steps)
        self._replans = [None if item is None else list(item) for item in replans]

    def plan(self, goal: str) -> list[Step]:
        return list(self._steps)

    def replan(
        self, goal: str, history: Sequence[StepResult], failed: StepResult
    ) -> list[Step] | None:
        if not self._replans:
            return None
        return self._replans.pop(0)


class HeuristicPolicy:
    """Rule-based policy that replans once, without any model.

    The first replan drops the failed step and any remaining step whose tool
    already succeeded, preserving the original order; a second failure returns
    None so the runner stops. It never invents new steps.
    """

    def __init__(self, steps: Sequence[Step]) -> None:
        self._steps = list(steps)
        self._used = False

    def plan(self, goal: str) -> list[Step]:
        return list(self._steps)

    def replan(
        self, goal: str, history: Sequence[StepResult], failed: StepResult
    ) -> list[Step] | None:
        if self._used:
            return None
        self._used = True
        done_tools = {item.step.tool for item in history if item.ok}
        remaining = [
            step
            for step in self._steps
            if step.tool not in done_tools and step is not failed.step and step != failed.step
        ]
        return remaining or None


class PlanError(ValueError):
    """A plan is malformed, duplicated, oversized or uses unknown tools."""


def _bounded(text: str) -> str:
    return text if len(text) <= MAX_ERROR else text[:MAX_ERROR] + "..."


def _normalize_tools(names: Iterable[str] | None, label: str) -> frozenset[str] | None:
    if names is None:
        return None
    if isinstance(names, str):
        raise TypeError(f"{label} must be an iterable of tool names, not a single string")
    tools = frozenset(names)
    for tool in tools:
        if not isinstance(tool, str) or not tool.strip():
            raise ValueError(f"{label} entries must be non-empty strings")
    return tools


def validate_plan(
    steps: Sequence[Step],
    *,
    known_tools: Iterable[str] | None = None,
    max_steps: int = DEFAULT_MAX_STEPS,
) -> list[Step]:
    """Return *steps* as a list or raise :class:`PlanError`.

    Rejects a plan longer than *max_steps*, entries that are not Steps, empty
    tool names, non-dict args, invalid ``on_fail``/``max_retries``/``expect``
    values, tools outside *known_tools* (when given) and duplicate steps (same
    tool and equal args). The input is not mutated.
    """
    if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps <= 0:
        raise ValueError("max_steps must be a positive integer")
    known = _normalize_tools(known_tools, "known_tools")
    try:
        plan = list(steps)
    except TypeError as error:
        raise PlanError("plan must be an iterable of Step objects") from error
    if len(plan) > max_steps:
        raise PlanError(f"plan has {len(plan)} steps, over the limit of {max_steps}")
    seen: list[tuple[str, dict[str, Any]]] = []
    for index, step in enumerate(plan):
        if not isinstance(step, Step):
            raise PlanError(f"step {index} is not a Step")
        if not isinstance(step.tool, str) or not step.tool.strip():
            raise PlanError(f"step {index} has no tool name")
        if not isinstance(step.args, dict):
            raise PlanError(f"step {index} ({step.tool}) args must be a dict")
        if step.on_fail not in ON_FAIL_MODES:
            raise PlanError(f"step {index} ({step.tool}) has invalid on_fail {step.on_fail!r}")
        if (
            isinstance(step.max_retries, bool)
            or not isinstance(step.max_retries, int)
            or step.max_retries < 0
        ):
            raise PlanError(f"step {index} ({step.tool}) max_retries must be a non-negative int")
        if step.expect is not None and not (
            isinstance(step.expect, (str, dict)) or callable(step.expect)
        ):
            raise PlanError(f"step {index} ({step.tool}) has an unsupported expect value")
        if not isinstance(step.note, str):
            raise PlanError(f"step {index} ({step.tool}) note must be a string")
        if known is not None and step.tool not in known:
            raise PlanError(f"step {index} uses unknown tool {step.tool!r}")
        for earlier_index, (tool, args) in enumerate(seen):
            if tool == step.tool and args == step.args:
                raise PlanError(f"step {index} duplicates step {earlier_index} ({tool})")
        seen.append((step.tool, dict(step.args)))
    return plan


def verify_step(step: Step, value: Any) -> Verdict:
    """Judge *value* against ``step.expect`` with the default matcher."""
    expect = step.expect
    if expect is None:
        return Verdict(True, "no expectation")
    if callable(expect):
        try:
            outcome = expect(step, value)
        except Exception as error:  # the matcher is arbitrary caller code
            return Verdict(
                False,
                _bounded(f"expect raised {type(error).__name__}: {error}"),
                retryable=False,
            )
        if isinstance(outcome, Verdict):
            return outcome
        if isinstance(outcome, bool):
            return Verdict(outcome, "callable matched" if outcome else "callable returned False")
        return Verdict(
            False,
            f"expect returned {type(outcome).__name__}, not Verdict or bool",
            retryable=False,
        )
    if isinstance(expect, str):
        if expect in str(value):
            return Verdict(True, "substring matched")
        return Verdict(False, f"expected substring {expect!r} in result")
    if isinstance(expect, dict):
        if not isinstance(value, Mapping):
            return Verdict(False, f"expected a mapping, got {type(value).__name__}")
        missing = {key: wanted for key, wanted in expect.items() if value.get(key) != wanted}
        if missing:
            return Verdict(False, f"missing or different keys: {sorted(map(str, missing))}")
        return Verdict(True, "dict subset matched")
    return Verdict(False, f"unsupported expect type {type(expect).__name__}", retryable=False)


class TaskRunner:
    """Execute, verify and recover a bounded plan.

    ``executor(tool, args)`` performs one tool call and may return any value or
    raise. ``policy`` plans when ``run`` is called without steps and supplies at
    most one replan per run. ``recorder`` (a :class:`istar_surf.recording.Recorder`)
    receives one redacted record per attempt. ``known_tools`` enables unknown
    tool validation and ``confirm_tools`` marks destructive tools: a step using
    one is not executed unless ``run(..., allow_destructive=True)``.
    """

    def __init__(
        self,
        executor: Callable[[str, dict[str, Any]], Any],
        *,
        policy: Policy | None = None,
        recorder: Recorder | None = None,
        known_tools: Iterable[str] | None = None,
        max_steps: int = DEFAULT_MAX_STEPS,
        confirm_tools: Iterable[str] | None = None,
    ) -> None:
        if not callable(executor):
            raise TypeError("executor must be callable")
        if policy is not None and not (
            callable(getattr(policy, "plan", None)) and callable(getattr(policy, "replan", None))
        ):
            raise TypeError("policy must provide plan() and replan()")
        if recorder is not None and not (
            callable(getattr(recorder, "record", None)) and hasattr(recorder, "path")
        ):
            raise TypeError("recorder must provide record() and path")
        if isinstance(max_steps, bool) or not isinstance(max_steps, int) or max_steps <= 0:
            raise ValueError("max_steps must be a positive integer")
        self._executor = executor
        self._policy = policy
        self._recorder = recorder
        self._known_tools = _normalize_tools(known_tools, "known_tools")
        self._max_steps = max_steps
        self._confirm_tools = _normalize_tools(confirm_tools, "confirm_tools") or frozenset()

    def validate_plan(self, steps: Sequence[Step]) -> list[Step]:
        """Validate *steps* with this runner's tool set and step limit."""
        return validate_plan(steps, known_tools=self._known_tools, max_steps=self._max_steps)

    def run(
        self,
        goal: str,
        steps: Sequence[Step] | None = None,
        *,
        allow_destructive: bool = False,
    ) -> TaskResult:
        """Run *steps* (or a policy plan for *goal*) to a bounded outcome."""
        if not isinstance(goal, str) or not goal.strip():
            raise ValueError("goal must be a non-empty string")
        if steps is None:
            if self._policy is None:
                raise ValueError("provide steps or a policy to plan them")
            try:
                steps = self._policy.plan(goal)
            except Exception as error:  # the policy is arbitrary caller code
                return TaskResult(
                    status="failed",
                    reason=_bounded(f"policy.plan failed: {type(error).__name__}: {error}"),
                    trace_path=self._trace_path(),
                )
        try:
            pending = self.validate_plan(steps)
        except PlanError as error:
            return TaskResult(
                status="failed",
                reason=f"invalid plan: {error}",
                trace_path=self._trace_path(),
            )

        results: list[StepResult] = []
        replanned = False
        while pending:
            if len(results) >= self._max_steps:
                return TaskResult(
                    status="failed",
                    results=tuple(results),
                    reason=f"step budget of {self._max_steps} exhausted",
                    trace_path=self._trace_path(),
                )
            step = pending.pop(0)
            index = len(results)
            if step.tool in self._confirm_tools and not allow_destructive:
                reason = f"destructive tool {step.tool!r} requires allow_destructive=True"
                blocked = StepResult(index=index, step=step, ok=False, error=reason, attempts=0)
                return TaskResult(
                    status="blocked",
                    results=(*results, blocked),
                    reason=reason,
                    trace_path=self._trace_path(),
                )

            result = self._attempt(step, index)
            results.append(result)
            if result.ok:
                continue
            if step.on_fail == "stop" or replanned or self._policy is None:
                return TaskResult(
                    status="failed",
                    results=tuple(results),
                    reason=result.error or "step failed",
                    trace_path=self._trace_path(),
                )
            replanned = True
            try:
                replacement = self._policy.replan(goal, tuple(results), result)
            except Exception as error:  # the policy is arbitrary caller code
                return TaskResult(
                    status="failed",
                    results=tuple(results),
                    reason=_bounded(f"policy.replan failed: {type(error).__name__}: {error}"),
                    trace_path=self._trace_path(),
                )
            if not replacement:
                return TaskResult(
                    status="failed",
                    results=tuple(results),
                    reason=f"replan produced no steps after: {result.error or 'failure'}",
                    trace_path=self._trace_path(),
                )
            try:
                pending = self.validate_plan(replacement)
            except PlanError as error:
                return TaskResult(
                    status="failed",
                    results=tuple(results),
                    reason=f"invalid replanned plan: {error}",
                    trace_path=self._trace_path(),
                )
        return TaskResult(
            status="done", results=tuple(results), reason="ok", trace_path=self._trace_path()
        )

    def _attempt(self, step: Step, index: int) -> StepResult:
        attempts_allowed = step.max_retries + 1 if step.on_fail == "retry" else 1
        result: StepResult | None = None
        attempt = 0
        while attempt < attempts_allowed:
            attempt += 1
            started = time.monotonic()
            value: Any = None
            error: str | None = None
            try:
                value = self._executor(step.tool, dict(step.args))
            except Exception as caught:  # the executor is arbitrary caller code
                error = _bounded(f"{type(caught).__name__}: {caught}")
            duration_ms = round((time.monotonic() - started) * 1000.0, 3)
            if error is None:
                verdict = verify_step(step, value)
            else:
                verdict = Verdict(False, error, retryable=True)
            self._trace(step, verdict, duration_ms)
            result = StepResult(
                index=index,
                step=step,
                ok=verdict.ok,
                value=value,
                error=None if verdict.ok else _bounded(verdict.reason) or "failed",
                attempts=attempt,
                duration_ms=duration_ms,
            )
            if verdict.ok or not verdict.retryable:
                break
        if result is None:  # attempts_allowed is always at least one
            raise AssertionError("no attempt was made")
        return result

    def _trace(self, step: Step, verdict: Verdict, duration_ms: float) -> None:
        if self._recorder is None:
            return
        summary = "ok" if verdict.ok else (verdict.reason or "failed")
        self._recorder.record(
            step.tool,
            step.args,
            ok=verdict.ok,
            summary=summary,
            duration_ms=duration_ms,
        )

    def _trace_path(self) -> str | None:
        return None if self._recorder is None else str(self._recorder.path)
