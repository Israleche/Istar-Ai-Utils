"""Append-only recording of agent actions and best-effort replay.

The recorder writes one JSON object per line (JSONL): a partially written log
never loses earlier entries and each line can be inspected on its own. Records
carry a timestamp, the action name, redacted arguments, an ok/error summary and
a duration. The file is bounded by size-based rotation (one backup file).

Redaction runs before anything reaches disk: secret-looking argument keys and
values are replaced, and free text is stripped of control characters and
bounded. Redaction is deliberately conservative and therefore lossy - replay
sees the stored values, so a redacted secret cannot be recovered from a
recording.

Replay is best-effort, not deterministic: agent actions touch real external
state (windows, browsers, files), so the same recorded input can produce a
different outcome. :func:`replay` reports what actually happened per step and
can halt at the first error.
"""

from __future__ import annotations

import json
import math
import re
import threading
import time
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

REDACTED = "[REDACTED]"
TRUNCATED = "[TRUNCATED]"

DEFAULT_MAX_BYTES = 5 * 1024 * 1024
MAX_LINE_CHARS = 64 * 1024
MAX_RECORDS = 100_000
MAX_ACTION = 200
MAX_SUMMARY = 500
MAX_TEXT = 2000
MAX_DEPTH = 6
MAX_ITEMS = 100

# C0/C1 controls and bidirectional controls: recorded text must not be able to
# steer a terminal or disguise itself when the log is reviewed.
_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069\u200e\u200f\u2028\u2029]")

# Argument names whose value is never stored, whatever its shape.
_SECRET_KEY_RE = re.compile(
    r"password|passwd|token|secret|api[_-]?key|authorization|cookie",
    re.IGNORECASE,
)

# Secret-looking values inside otherwise harmless strings.
_SECRET_VALUE_PATTERNS = (
    re.compile(r"\bsk-[A-Za-z0-9_-]{16,}"),  # OpenAI/Anthropic-style keys
    re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}"),  # GitHub tokens
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),  # AWS access key id
    re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]{8,}"),  # bearer tokens
    re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{4,}"),  # JWTs
)


def redact_text(text: str) -> str:
    """Return *text* with controls removed, secrets replaced and length bounded."""
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    cleaned = _CONTROL_RE.sub("", text)
    for pattern in _SECRET_VALUE_PATTERNS:
        cleaned = pattern.sub(REDACTED, cleaned)
    if len(cleaned) > MAX_TEXT:
        return cleaned[:MAX_TEXT] + TRUNCATED
    return cleaned


def _clean_key(key: Any) -> str:
    return redact_text(str(key))[:MAX_ACTION]


def _redact_value(value: Any, depth: int, key: str | None) -> Any:
    if key is not None and _SECRET_KEY_RE.search(key):
        return REDACTED
    if depth > MAX_DEPTH:
        return TRUNCATED
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        # NaN/Infinity are not valid JSON; keep them as text instead.
        return value if math.isfinite(value) else str(value)
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, Mapping):
        return {
            _clean_key(k): _redact_value(v, depth + 1, str(k))
            for k, v in list(value.items())[:MAX_ITEMS]
        }
    if isinstance(value, (list, tuple)):
        return [_redact_value(item, depth + 1, None) for item in list(value)[:MAX_ITEMS]]
    # Arbitrary objects could leak secrets through __str__/__repr__.
    return f"<{type(value).__name__}>"


def redact_args(args: Mapping[str, Any] | None) -> dict[str, Any]:
    """Return a bounded, secret-free copy of tool arguments.

    Keys matching :data:`_SECRET_KEY_RE` are replaced wholesale; string values
    are scrubbed of secret-looking patterns; nested mappings and sequences are
    walked up to :data:`MAX_DEPTH` levels.
    """
    if args is None:
        return {}
    if not isinstance(args, Mapping):
        raise TypeError("args must be a mapping")
    return {
        _clean_key(key): _redact_value(value, 0, str(key))
        for key, value in list(args.items())[:MAX_ITEMS]
    }


def _valid_record(record: Any) -> bool:
    if not isinstance(record, dict):
        return False
    action = record.get("action")
    if not isinstance(action, str) or not action:
        return False
    ts = record.get("ts")
    if isinstance(ts, bool) or not isinstance(ts, (int, float)) or not math.isfinite(ts):
        return False
    if "args" in record and not isinstance(record["args"], dict):
        return False
    result = record.get("result")
    if result is not None:
        if not isinstance(result, dict) or not isinstance(result.get("ok"), bool):
            return False
        if not isinstance(result.get("summary", ""), str):
            return False
    duration = record.get("duration_ms")
    if duration is not None and (
        isinstance(duration, bool)
        or not isinstance(duration, (int, float))
        or not math.isfinite(duration)
    ):
        return False
    return True


class Recorder:
    """Thread-safe, append-only JSONL recorder with size-based rotation.

    One backup file is kept (``<name>.1``). Rotation is checked before each
    append, so a single record can push the file past ``max_bytes``. Appends
    are serialized per instance; two Recorders on the same path are not
    coordinated with each other (the same assumption guard.py's audit makes).
    A failed append never raises: it is counted in :attr:`errors`.
    """

    def __init__(self, path: str | Path, *, max_bytes: int = DEFAULT_MAX_BYTES) -> None:
        if isinstance(max_bytes, bool) or not isinstance(max_bytes, int) or max_bytes <= 0:
            raise ValueError("max_bytes must be a positive integer")
        self._path = Path(path)
        self._max_bytes = max_bytes
        self._lock = threading.Lock()
        self._errors = 0

    @property
    def path(self) -> Path:
        """The JSONL file being appended to."""
        return self._path

    @property
    def errors(self) -> int:
        """Appends that failed with OSError (recording never raises for them)."""
        return self._errors

    def record(
        self,
        action: str,
        args: Mapping[str, Any] | None = None,
        *,
        ok: bool = True,
        summary: str = "ok",
        duration_ms: float | None = None,
    ) -> dict[str, Any]:
        """Append one redacted record and return it.

        ``args`` is redacted before serialization; ``summary`` is scrubbed the
        same way. ``duration_ms`` is the caller-measured duration of the action.
        """
        if not isinstance(action, str) or not action.strip():
            raise ValueError("action must be a non-empty string")
        if not isinstance(summary, str):
            raise ValueError("summary must be a string")
        if duration_ms is not None:
            if (
                isinstance(duration_ms, bool)
                or not isinstance(duration_ms, (int, float))
                or not math.isfinite(duration_ms)
                or duration_ms < 0
            ):
                raise ValueError("duration_ms must be a finite non-negative number")
        entry: dict[str, Any] = {
            "ts": time.time(),
            "action": redact_text(action)[:MAX_ACTION],
            "args": redact_args(args),
            "result": {"ok": bool(ok), "summary": redact_text(summary)[:MAX_SUMMARY]},
            "duration_ms": None if duration_ms is None else round(float(duration_ms), 3),
        }
        line = json.dumps(entry, ensure_ascii=False)
        with self._lock:
            try:
                self._path.parent.mkdir(parents=True, exist_ok=True)
                self._rotate()
                with self._path.open("a", encoding="utf-8") as handle:
                    handle.write(line + "\n")
            except OSError:
                self._errors += 1
        return entry

    def _rotate(self) -> None:
        try:
            if self._path.exists() and self._path.stat().st_size >= self._max_bytes:
                self._path.replace(self._path.with_name(self._path.name + ".1"))
        except OSError:
            # Rotation failure is not fatal: the append below still runs.
            pass


def load_records(path: str | Path, *, limit: int = MAX_RECORDS) -> tuple[list[dict[str, Any]], int]:
    """Read a JSONL recording, skipping malformed lines.

    Returns ``(records, skipped)``. A line counts as malformed (and is skipped)
    when it is not valid JSON, not a JSON object, fails field validation, or
    exceeds :data:`MAX_LINE_CHARS`. Blank lines are padding and are ignored
    without counting. Reading stops after ``limit`` valid records.
    """
    if isinstance(limit, bool) or not isinstance(limit, int) or limit <= 0:
        raise ValueError("limit must be a positive integer")
    records: list[dict[str, Any]] = []
    skipped = 0
    with Path(path).open("r", encoding="utf-8", errors="replace") as handle:
        while len(records) < limit:
            line = handle.readline(MAX_LINE_CHARS + 1)
            if not line:
                break
            if len(line) > MAX_LINE_CHARS and not line.endswith("\n"):
                # Oversized line: discard the rest instead of loading it.
                while True:
                    chunk = handle.readline(MAX_LINE_CHARS + 1)
                    if not chunk or chunk.endswith("\n"):
                        break
                skipped += 1
                continue
            stripped = line.strip()
            if not stripped:
                continue
            try:
                record = json.loads(stripped)
            except ValueError:
                skipped += 1
                continue
            if not _valid_record(record):
                skipped += 1
                continue
            records.append(record)
    return records, skipped


@dataclass(frozen=True)
class StepResult:
    """Outcome of replaying one record."""

    index: int
    action: str
    ok: bool
    value: Any
    error: str | None
    duration_ms: float


@dataclass(frozen=True)
class ReplayReport:
    """Per-step report of a replay run."""

    steps: tuple[StepResult, ...]
    halted: bool

    @property
    def ok(self) -> bool:
        """True when every replayed step succeeded."""
        return all(step.ok for step in self.steps)

    @property
    def completed(self) -> int:
        """Number of steps that succeeded."""
        return sum(1 for step in self.steps if step.ok)


def replay(
    records: Iterable[Mapping[str, Any]],
    executor: Callable[[str, dict[str, Any]], Any],
    *,
    halt_on_error: bool = True,
    clock: Callable[[], float] = time.monotonic,
) -> ReplayReport:
    """Replay parsed records through ``executor(action, args)``, in order.

    The executor may return any value or raise. Replay is best-effort, not
    deterministic: actions hit live external state, so outcomes may differ
    from the original run and the report records what actually happened.
    Arguments are passed as stored, i.e. already redacted - a replay cannot
    recover a redacted secret and the caller must re-supply it.

    Every record is validated before the first executor call, so an invalid
    recording never runs half-way. Executor exceptions are captured per step;
    with ``halt_on_error`` the run stops at the first one. The function does
    not touch the filesystem and does not mutate the input records.
    """
    entries = list(records)
    for index, record in enumerate(entries):
        if not _valid_record(record):
            raise ValueError(f"invalid record at index {index}")

    steps: list[StepResult] = []
    halted = False
    for index, record in enumerate(entries):
        action = record["action"]
        args = dict(record.get("args") or {})
        started = clock()
        try:
            value = executor(action, args)
        except Exception as error:  # the executor is arbitrary caller code
            elapsed = (clock() - started) * 1000.0
            steps.append(
                StepResult(
                    index=index,
                    action=action,
                    ok=False,
                    value=None,
                    error=f"{type(error).__name__}: {error}"[:MAX_TEXT],
                    duration_ms=round(elapsed, 3),
                )
            )
            if halt_on_error:
                halted = True
                break
        else:
            elapsed = (clock() - started) * 1000.0
            steps.append(
                StepResult(
                    index=index,
                    action=action,
                    ok=True,
                    value=value,
                    error=None,
                    duration_ms=round(elapsed, 3),
                )
            )
    return ReplayReport(steps=tuple(steps), halted=halted)
