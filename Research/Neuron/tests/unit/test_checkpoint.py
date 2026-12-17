"""Unit tests for checkpoint staging and exact-resume bookkeeping.

They run without PyTorch installed: a minimal fake ``torch`` module is injected
into ``sys.modules`` so the tests exercise the checkpoint layout, write order
and atomic swap, not torch itself.
"""

from __future__ import annotations

import logging
import random
import sys
import types
from pathlib import Path

import pytest

from istar_neuron.training import checkpoint as checkpoint_module
from istar_neuron.training.checkpoint import CheckpointMeta, load_checkpoint, save_checkpoint


class _FakeTorch(types.ModuleType):
    def __init__(self) -> None:
        super().__init__("torch")
        self.saved: list[str] = []
        self.fail_on_save: int | None = None
        self.meta_present_at_save: dict[str, bool] = {}
        self.cuda = types.SimpleNamespace(is_available=lambda: False)

    def save(self, obj: object, path: str | Path) -> None:
        if self.fail_on_save is not None and len(self.saved) >= self.fail_on_save:
            raise RuntimeError("simulated interruption")
        target = Path(path)
        self.meta_present_at_save[target.name] = (target.parent / "meta.json").exists()
        target.write_bytes(b"fake-tensor")
        self.saved.append(target.name)

    def load(
        self,
        path: str | Path,
        map_location: str | None = None,
        weights_only: bool | None = None,
    ) -> dict[str, str]:
        return {"fake": Path(path).name}


class _FakeModel:
    def __init__(self) -> None:
        self.loaded: object = None

    def state_dict(self) -> dict[str, int]:
        return {"weight": 1}

    def load_state_dict(self, state: object) -> None:
        self.loaded = state


@pytest.fixture()
def fake_torch(monkeypatch: pytest.MonkeyPatch) -> _FakeTorch:
    fake = _FakeTorch()
    monkeypatch.setitem(sys.modules, "torch", fake)
    monkeypatch.setattr(
        checkpoint_module, "_capture_rng_state", lambda: {"python": random.getstate()}
    )
    return fake


def _save(target: Path, step: int) -> Path:
    return save_checkpoint(
        target, model=_FakeModel(), optimizer=None, meta=CheckpointMeta(step=step)
    )


def test_rng_is_written_before_meta(tmp_path: Path, fake_torch: _FakeTorch) -> None:
    _save(tmp_path / "ckpt", step=1)
    assert fake_torch.saved == ["model.pt", "rng_state.pt"]
    assert fake_torch.meta_present_at_save["rng_state.pt"] is False


@pytest.mark.parametrize("fail_offset", [0, 1])
def test_failed_save_keeps_previous_checkpoint(
    tmp_path: Path, fake_torch: _FakeTorch, fail_offset: int
) -> None:
    target = tmp_path / "ckpt"
    _save(target, step=1)
    before = {path.name: path.read_bytes() for path in target.iterdir()}

    fake_torch.fail_on_save = len(fake_torch.saved) + fail_offset
    with pytest.raises(RuntimeError, match="simulated interruption"):
        _save(target, step=2)

    after = {path.name: path.read_bytes() for path in target.iterdir()}
    assert after == before
    assert not (tmp_path / ".ckpt.tmp").exists()
    meta = load_checkpoint(target, model=_FakeModel())
    assert meta.step == 1


def test_second_save_replaces_first(tmp_path: Path, fake_torch: _FakeTorch) -> None:
    target = tmp_path / "ckpt"
    _save(target, step=1)
    _save(target, step=2)
    assert load_checkpoint(target, model=_FakeModel()).step == 2
    assert not (tmp_path / ".ckpt.old").exists()


def test_load_warns_when_rng_state_missing(
    tmp_path: Path, fake_torch: _FakeTorch, caplog: pytest.LogCaptureFixture
) -> None:
    target = tmp_path / "ckpt"
    _save(target, step=3)
    (target / "rng_state.pt").unlink()
    with caplog.at_level(logging.WARNING):
        meta = load_checkpoint(target, model=_FakeModel())
    assert meta.step == 3
    assert any("rng_state.pt" in record.message for record in caplog.records)
