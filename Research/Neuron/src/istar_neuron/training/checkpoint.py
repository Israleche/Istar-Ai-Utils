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
"""

from __future__ import annotations

import json
import random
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
    """Write a checkpoint directory containing tensors and metadata."""
    import torch

    target = Path(path)
    target.mkdir(parents=True, exist_ok=True)

    torch.save(model.state_dict(), target / "model.pt")
    if optimizer is not None:
        torch.save(optimizer.state_dict(), target / "optimizer.pt")
    meta.created_utc = meta.created_utc or _utc_now()
    (target / "meta.json").write_text(
        json.dumps(asdict(meta), indent=2, default=str), encoding="utf-8"
    )
    rng_path = target / "rng_state.pt"
    torch.save(_capture_rng_state(), rng_path)
    LOGGER.info("checkpoint written to %s", target)
    return target


def load_checkpoint(
    path: str | Path,
    *,
    model: Any,
    optimizer: Any = None,
    map_location: str = "cpu",
) -> CheckpointMeta:
    """Restore a checkpoint into ``model`` (and ``optimizer`` when given)."""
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
    LOGGER.info("checkpoint restored from %s (step=%d)", source, meta.step)
    return meta


def _utc_now() -> str:
    from datetime import datetime, timezone

    return datetime.now(timezone.utc).isoformat(timespec="seconds")
