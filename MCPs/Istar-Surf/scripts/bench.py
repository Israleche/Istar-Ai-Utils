"""In-process micro-benchmarks for IstarSurf: latency and result size per module.

Measures representative pure-Python operations without an MCP server, an
Android device, an OCR engine or network access. Every input is a fixed
synthetic fixture, so a run is reproducible on any machine that can import the
package. Latency is p50, p95 and mean over N timed iterations (one untimed
warm-up call precedes them); result size is the character count of a
deterministic rendering of the result plus a rough token proxy of
characters / 4.

Optional modules (``istar_surf.models``, ``istar_surf.task``) are imported
only when present; otherwise their operation is reported as skipped.

Usage, from ``MCPs/Istar-Surf``::

    uv run python scripts/bench.py --iterations 50
    uv run python scripts/bench.py --json
    uv run python scripts/bench.py --csv
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import io
import json
import math
import statistics
import tempfile
import time
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from istar_surf import android, recording, vision

TOKENS_PER_CHAR = 0.25
BOUNDS_TEXT = "[10,20][110,220]"

UI_DUMP_XML = """<?xml version='1.0' encoding='UTF-8' standalone='yes' ?>
<hierarchy rotation="0">
  <node index="0" text="" resource-id="" class="android.widget.FrameLayout" package="com.example.app" content-desc="" clickable="false" enabled="true" bounds="[0,0][1080,2400]">
    <node index="0" text="Welcome back" resource-id="com.example.app:id/title" class="android.widget.TextView" package="com.example.app" content-desc="" clickable="false" enabled="true" bounds="[40,120][1040,220]" />
    <node index="1" text="Sign in" resource-id="com.example.app:id/sign_in" class="android.widget.Button" package="com.example.app" content-desc="Sign in button" clickable="true" enabled="true" bounds="[80,300][1000,420]" />
    <node index="2" text="" resource-id="com.example.app:id/email" class="android.widget.EditText" package="com.example.app" content-desc="Email address" clickable="true" enabled="true" bounds="[80,460][1000,560]" />
    <node index="3" text="" resource-id="com.example.app:id/password" class="android.widget.EditText" package="com.example.app" content-desc="Password" clickable="true" enabled="true" bounds="[80,600][1000,700]" />
    <node index="4" text="Forgot password?" resource-id="com.example.app:id/forgot" class="android.widget.TextView" package="com.example.app" content-desc="" clickable="true" enabled="true" bounds="[80,740][600,820]" />
    <node index="5" text="Continue" resource-id="com.example.app:id/continue" class="android.widget.Button" package="com.example.app" content-desc="" clickable="true" enabled="true" bounds="[80,900][1000,1020]" />
    <node index="6" text="Hello &amp; welcome" resource-id="" class="android.widget.TextView" package="com.example.app" content-desc="" clickable="false" enabled="true" bounds="[0,1100][1080,1180]" />
  </node>
</hierarchy>"""

SECRET_ARGS: dict[str, Any] = {
    "hwnd": 123456,
    "window": "Untitled - Notepad",
    "api_key": "sk-live-0123456789abcdef0123",
    "authorization": "Bearer abcdefghijklmnopqrstuvwxyz",
    "nested": {
        "password": "correct horse battery staple",
        "token": "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.c2lnbmF0dXJl",
        "items": [
            {"secret": "plain-looking value"},
            "some free text",
            42,
            3.5,
            None,
            True,
        ],
    },
    "text": "line one\nline two",
}

OCR_RESULT = vision.OcrResult(
    engine="synthetic",
    image_size=(1280, 720),
    lines=(
        vision.Line(
            "Sign in to continue",
            vision.Box(24, 40, 320, 28),
            0.97,
            (
                vision.Word("Sign", vision.Box(24, 40, 72, 28), 0.98),
                vision.Word("in", vision.Box(104, 40, 24, 28), 0.96),
                vision.Word("to", vision.Box(136, 40, 24, 28), 0.95),
                vision.Word("continue", vision.Box(168, 40, 176, 28), 0.94),
            ),
        ),
        vision.Line(
            "Password",
            vision.Box(24, 92, 160, 28),
            0.93,
            (vision.Word("Password", vision.Box(24, 92, 160, 28), 0.93),),
        ),
        vision.Line(
            "Cancel",
            vision.Box(24, 148, 96, 28),
            0.91,
            (vision.Word("Cancel", vision.Box(24, 148, 96, 28), 0.91),),
        ),
    ),
)

MODEL_REGISTRY = (
    {"id": "small-fast", "tier": "fast", "location": "local", "context_limit": 32_000},
    {
        "id": "medium",
        "tier": "balanced",
        "location": "remote",
        "context_limit": 128_000,
        "cost_hint": 1.0,
    },
    {
        "id": "large-reasoning",
        "tier": "reasoning",
        "location": "remote",
        "context_limit": 200_000,
        "cost_hint": 4.0,
    },
)
TASK_REQUEST = "analysis"

PLAN_TOOLS = ("desktop_click", "desktop_type_text", "uia_invoke")
PLAN_STEPS = (
    {"tool": "desktop_click", "args": {"hwnd": 123456, "x": 540, "y": 360}},
    {"tool": "desktop_type_text", "args": {"hwnd": 123456, "text": "user@example.com"}},
    {"tool": "uia_invoke", "args": {"hwnd": 123456, "name": "Sign in"}},
)


class SkipOperation(Exception):
    """Raised when an optional module or dependency is not available."""


@dataclass(frozen=True)
class Skip:
    """An operation that could not run, with the reason shown in the report."""

    operation: str
    reason: str

    @property
    def status(self) -> str:
        return "skipped"

    def as_dict(self) -> dict[str, Any]:
        return {"operation": self.operation, "status": self.status, "reason": self.reason}


@dataclass(frozen=True)
class Measurement:
    """Timed samples and result size for one operation."""

    operation: str
    iterations: int
    p50_ms: float
    p95_ms: float
    mean_ms: float
    chars: int
    tokens: int

    @property
    def status(self) -> str:
        return "measured"

    def as_dict(self) -> dict[str, Any]:
        return {
            "operation": self.operation,
            "status": self.status,
            "iterations": self.iterations,
            "p50_ms": round(self.p50_ms, 6),
            "p95_ms": round(self.p95_ms, 6),
            "mean_ms": round(self.mean_ms, 6),
            "chars": self.chars,
            "tokens": self.tokens,
        }


@dataclass(frozen=True)
class Report:
    """One measurement or skip per operation, in report order."""

    iterations: int
    items: tuple[Measurement | Skip, ...]

    def as_dict(self) -> dict[str, Any]:
        return {
            "iterations": self.iterations,
            "operations": [item.as_dict() for item in self.items],
        }


def percentile(samples: Sequence[float], fraction: float) -> float:
    """Nearest-rank percentile: the ceil(fraction * n)-th smallest sample."""
    if not samples:
        raise ValueError("samples must not be empty")
    if not 0.0 < fraction <= 1.0:
        raise ValueError("fraction must be in (0, 1]")
    ordered = sorted(samples)
    rank = max(1, math.ceil(fraction * len(ordered)))
    return ordered[min(rank, len(ordered)) - 1]


def result_chars(result: Any) -> int:
    """Character count of a deterministic rendering of *result*."""
    if isinstance(result, str):
        return len(result)
    try:
        return len(json.dumps(result, ensure_ascii=False, sort_keys=True, default=str))
    except (TypeError, ValueError):
        return len(repr(result))


def tokens_proxy(chars: int) -> int:
    """Rough token estimate: one token per four characters, rounded."""
    return round(chars * TOKENS_PER_CHAR)


def _optional_attribute(module_name: str, attribute: str) -> Any:
    """Import *module_name* only when it exists and return *attribute*."""
    try:
        spec = importlib.util.find_spec(module_name)
    except (ImportError, ValueError):
        spec = None
    if spec is None:
        raise SkipOperation(f"{module_name} is not installed")
    try:
        module = importlib.import_module(module_name)
    except ImportError as exc:
        missing = exc.name or "a dependency"
        raise SkipOperation(f"{module_name} could not be imported ({missing})") from None
    value = getattr(module, attribute, None)
    if value is None:
        raise SkipOperation(f"{module_name}.{attribute} is not implemented")
    return value


def _models_operation() -> Any:
    select = _optional_attribute("istar_surf.models", "select_for_task")
    registry_cls = _optional_attribute("istar_surf.models", "ModelRegistry")
    try:
        return select(TASK_REQUEST, registry_cls.from_dict(list(MODEL_REGISTRY)))
    except (TypeError, ValueError, KeyError) as exc:
        raise SkipOperation(
            f"select_for_task rejected the bench fixture ({type(exc).__name__})"
        ) from None


def _task_operation() -> Any:
    validate = _optional_attribute("istar_surf.task", "validate_plan")
    step_cls = _optional_attribute("istar_surf.task", "Step")
    try:
        steps = [step_cls(tool=s["tool"], args=s["args"]) for s in PLAN_STEPS]
        return validate(steps, known_tools=set(PLAN_TOOLS))
    except (TypeError, ValueError, KeyError) as exc:
        raise SkipOperation(
            f"validate_plan rejected the bench fixture ({type(exc).__name__})"
        ) from None


def _operations() -> Iterator[tuple[str, Callable[[], Any]]]:
    """Yield ``(name, callable)`` in report order; optional modules may skip."""
    yield "android.parse_ui_dump", lambda: android.parse_ui_dump(UI_DUMP_XML)
    yield "android.parse_bounds+center", lambda: android.parse_bounds(BOUNDS_TEXT).center
    yield "recording.redact_args", lambda: recording.redact_args(SECRET_ARGS)
    with tempfile.TemporaryDirectory(prefix="istar-surf-bench-") as tmp:
        recorder = recording.Recorder(Path(tmp) / "recording.jsonl")
        yield (
            "recording.Recorder.append",
            lambda: recorder.record(
                "bench.desktop_click",
                SECRET_ARGS,
                ok=True,
                summary="benched append",
                duration_ms=1.5,
            ),
        )
    yield "vision.find_text", lambda: vision.find_text(OCR_RESULT, "sign")
    yield "models.select_for_task", _models_operation
    yield "task.validate_plan", _task_operation


def measure(name: str, operation: Callable[[], Any], iterations: int) -> Measurement | Skip:
    """Time *operation* and size its result, or report why it was skipped."""
    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
        raise ValueError("iterations must be a positive integer")
    try:
        operation()  # warm-up: lazy imports and caches, not counted
    except SkipOperation as exc:
        return Skip(name, str(exc))
    durations: list[float] = []
    result: Any = None
    for _ in range(iterations):
        start = time.perf_counter()
        result = operation()
        durations.append((time.perf_counter() - start) * 1000.0)
    chars = result_chars(result)
    return Measurement(
        operation=name,
        iterations=iterations,
        p50_ms=percentile(durations, 0.50),
        p95_ms=percentile(durations, 0.95),
        mean_ms=statistics.fmean(durations),
        chars=chars,
        tokens=tokens_proxy(chars),
    )


def run_bench(iterations: int = 50) -> Report:
    """Measure every operation once and return measured and skipped entries."""
    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
        raise ValueError("iterations must be a positive integer")
    items = tuple(measure(name, operation, iterations) for name, operation in _operations())
    return Report(iterations=iterations, items=items)


def render_table(report: Report) -> str:
    width = max(len("operation"), max((len(item.operation) for item in report.items), default=0))
    lines = [
        f"{'operation':<{width}}  {'n':>4}  {'p50 ms':>8}  {'p95 ms':>8}  "
        f"{'mean ms':>8}  {'chars':>7}  {'tokens~':>7}"
    ]
    for item in report.items:
        if isinstance(item, Skip):
            lines.append(f"{item.operation:<{width}}  {'-':>4}  skipped: {item.reason}")
        else:
            lines.append(
                f"{item.operation:<{width}}  {item.iterations:>4}  {item.p50_ms:>8.4f}  "
                f"{item.p95_ms:>8.4f}  {item.mean_ms:>8.4f}  {item.chars:>7}  {item.tokens:>7}"
            )
    return "\n".join(lines)


def render_csv(report: Report) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(
        ("operation", "status", "n", "p50_ms", "p95_ms", "mean_ms", "chars", "tokens", "reason")
    )
    for item in report.items:
        if isinstance(item, Skip):
            writer.writerow((item.operation, item.status, "", "", "", "", "", "", item.reason))
        else:
            writer.writerow(
                (
                    item.operation,
                    item.status,
                    item.iterations,
                    f"{item.p50_ms:.4f}",
                    f"{item.p95_ms:.4f}",
                    f"{item.mean_ms:.4f}",
                    item.chars,
                    item.tokens,
                    "",
                )
            )
    return buffer.getvalue()


def render_json(report: Report) -> str:
    return json.dumps(report.as_dict(), indent=2, ensure_ascii=False)


def _positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError(f"invalid integer: {value!r}") from None
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Measure latency and result size of representative IstarSurf operations."
    )
    parser.add_argument(
        "--iterations",
        type=_positive_int,
        default=50,
        help="timed iterations per operation (default: 50)",
    )
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true", help="print a JSON document")
    output.add_argument("--csv", action="store_true", help="print CSV")
    args = parser.parse_args(argv)
    report = run_bench(args.iterations)
    if args.json:
        print(render_json(report))
    elif args.csv:
        print(render_csv(report), end="")
    else:
        print(render_table(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
