"""Smoke test for the in-process benchmark script."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

BENCH_PATH = Path(__file__).resolve().parents[1] / "scripts" / "bench.py"

EXPECTED_OPERATIONS = (
    "android.parse_ui_dump",
    "android.parse_bounds+center",
    "recording.redact_args",
    "recording.Recorder.append",
    "vision.find_text",
    "models.select_for_task",
    "task.validate_plan",
)

OPTIONAL_MODULES = {
    "models.select_for_task": "istar_surf.models",
    "task.validate_plan": "istar_surf.task",
}


@pytest.fixture(scope="module")
def bench():
    spec = importlib.util.spec_from_file_location("istar_surf_bench", BENCH_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    # dataclasses resolves string annotations through sys.modules[cls.__module__]
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_report_lists_every_operation(bench):
    report = bench.run_bench(iterations=2)
    assert report.iterations == 2
    assert [item.operation for item in report.items] == list(EXPECTED_OPERATIONS)
    for item in report.items:
        assert item.status in {"measured", "skipped"}
        if isinstance(item, bench.Skip):
            assert item.reason


@pytest.mark.parametrize("name", EXPECTED_OPERATIONS)
def test_operation_has_numeric_fields(bench, name):
    if name in OPTIONAL_MODULES:
        module_name = OPTIONAL_MODULES[name]
        module = pytest.importorskip(module_name)
        if not hasattr(module, name.split(".", 1)[1]):
            pytest.skip(f"{module_name} does not implement this operation")
    report = bench.run_bench(iterations=2)
    item = next(entry for entry in report.items if entry.operation == name)
    assert isinstance(item, bench.Measurement)
    assert item.iterations == 2
    assert item.chars > 0
    assert item.tokens == round(item.chars / 4)
    assert item.p50_ms >= 0.0
    assert item.p95_ms >= item.p50_ms
    assert item.p50_ms <= item.mean_ms <= item.p95_ms
