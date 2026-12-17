"""Checkpointing.

The checkpoint format is designed for *exact* resumption:

* model parameters and buffers,
* optimiser state,
* the optimiser step counter,
* the RNG states of Python, NumPy and PyTorch (CPU and, when present, the
  accelerator),
* the model configuration and the training configuration.

Everything is stored with ``torch.save``.  For the large models this will be
replaced by a sharded, distributed checkpoint format (DCP / torch.distributed
.checkpoint); the interface stays the same.

A checkpoint directory is *trusted local training state*: it is written by this
process and read back by this process.  ``rng_state.pt`` holds live Python
objects (``random.getstate()`` tuples, NumPy state, torch tensors) that
``weights_only=True`` cannot deserialise, so it is loaded with
``weights_only=False``.  Never load a checkpoint directory received from
someone else: like any ``torch.load`` pickle it can execute code.

Writes are staged in a sibling directory and swapped in only when every file
has been written, so an interrupted save never destroys the previous good
checkpoint.
"""

from __future__ import annotations

import json
import random
import shutil
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from istar_neuron.utils.logging import get_logger

LOGGER = get_logger(__name__)


@dataclass
class CheckpointMeta:
    """Metadata stored next to the tensors."""

    step: int = 0
    tokens_seen: int = 0
    model_name: str = ""
    model_config: dict[str, Any] = field(default_factory=dict)
    train_config: dict[str, Any] = field(default_factory=dict)
    created_utc: str = ""
    extra: dict[str, Any] = field(default_factory=dict)


def _capture_rng_state() -> dict[str, Any]:
    state: dict[str, Any] = {"python": random.getstate()}
    try:
        import numpy as np
    except ImportError:  # pragma: no cover - optional dependency
        pass
    else:
        state["numpy"] = np.random.get_state()
    try:
        import torch
    except ImportError:  # pragma: no cover - optional dependency
        pass
    else:
        state["torch"] = torch.get_rng_state()
        if torch.cuda.is_available():  # pragma: no cover - no CUDA in CI
            state["torch_cuda"] = torch.cuda.get_rng_state_all()
    return state


def _restore_rng_state(state: dict[str, Any]) -> None:
    if "python" in state:
        random.setstate(state["python"])
    try:
        import numpy as np
    except ImportError:  # pragma: no cover - optional dependency
        pass
    else:
        if "numpy" in state:
            np.random.set_state(state["numpy"])
    try:
        import torch
    except ImportError:  # pragma: no cover - optional dependency
        pass
    else:
        if "torch" in state:
            torch.set_rng_state(state["torch"])
        if torch.cuda.is_available() and "torch_cuda" in state:  # pragma: no cover
            torch.cuda.set_rng_state_all(state["torch_cuda"])


def save_checkpoint(
    path: str | Path,
    *,
    model: Any,
    optimizer: Any,
    meta: CheckpointMeta,
) -> Path:
    """Write a checkpoint directory containing tensors and metadata.

    The checkpoint is written to a sibling staging directory and renamed into
    place only when complete: an interruption (or a failing ``torch.save``)
    leaves the previous checkpoint untouched.
    """
    import torch

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    staging = target.with_name(f".{target.name}.tmp")
    backup = target.with_name(f".{target.name}.old")
    for leftover in (staging, backup):
        if leftover.exists():
            shutil.rmtree(leftover)
    staging.mkdir(parents=True)

    try:
        torch.save(model.state_dict(), staging / "model.pt")
        if optimizer is not None:
            torch.save(optimizer.state_dict(), staging / "optimizer.pt")
        # RNG before metadata: meta.json is what marks the checkpoint as
        # complete, so it must be the last file written.
        torch.save(_capture_rng_state(), staging / "rng_state.pt")
        meta.created_utc = meta.created_utc or _utc_now()
        (staging / "meta.json").write_text(
            json.dumps(asdict(meta), indent=2, default=str), encoding="utf-8"
        )
    except BaseException:
        shutil.rmtree(staging, ignore_errors=True)
        raise

    if target.exists():
        target.rename(backup)
    try:
        staging.rename(target)
    except BaseException:
        if backup.exists() and not target.exists():
            backup.rename(target)
        raise
    if backup.exists():
        shutil.rmtree(backup)
    LOGGER.info("checkpoint written to %s", target)
    return target


def load_checkpoint(
    path: str | Path,
    *,
    model: Any,
    optimizer: Any = None,
    map_location: str = "cpu",
) -> CheckpointMeta:
    """Restore a checkpoint into ``model`` (and ``optimizer`` when given).

    ``rng_state.pt`` is loaded with ``weights_only=False`` because it stores
    live Python/NumPy/torch RNG objects; the checkpoint directory is trusted
    local state (see the module docstring).  When the RNG state is missing a
    warning is emitted: the run resumes but not bit-exactly.
    """
    import torch

    source = Path(path)
    if not source.is_dir():
        raise FileNotFoundError(f"checkpoint directory not found: {source}")

    meta_path = source / "meta.json"
    if not meta_path.is_file():
        raise FileNotFoundError(f"checkpoint metadata not found: {meta_path}")
    payload = json.loads(meta_path.read_text(encoding="utf-8"))
    meta = CheckpointMeta(
        step=payload.get("step", 0),
        tokens_seen=payload.get("tokens_seen", 0),
        model_name=payload.get("model_name", ""),
        model_config=payload.get("model_config", {}),
        train_config=payload.get("train_config", {}),
        created_utc=payload.get("created_utc", ""),
        extra=payload.get("extra", {}),
    )

    model.load_state_dict(
        torch.load(source / "model.pt", map_location=map_location, weights_only=True)
    )
    optimizer_path = source / "optimizer.pt"
    if optimizer is not None and optimizer_path.is_file():
        optimizer.load_state_dict(
            torch.load(optimizer_path, map_location=map_location, weights_only=True)
        )
    rng_path = source / "rng_state.pt"
    if rng_path.is_file():
        _restore_rng_state(torch.load(rng_path, map_location=map_location, weights_only=False))
    else:
        LOGGER.warning(
            "checkpoint %s has no rng_state.pt: resuming with a fresh RNG stream, "
            "the run will not be bit-exact",
            source,
        )
    LOGGER.info("checkpoint restored from %s (step=%d)", source, meta.step)
    return meta


def _utc_now() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat(timespec="seconds")
