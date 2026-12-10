"""Data-parallel trainer for 1..4 MI210 GPUs (DDP, no tensor parallelism).

Why DDP and not FSDP or TP on this hardware
-------------------------------------------
* The two MI210 of a node have **no P2P/xGMI** (verified: ``docs/39``).  Every
  collective goes through PCIe, so the cheapest correct strategy is to keep the
  whole model replicated and reduce gradients once per step.  At 300M-1.1B
  parameters the model fits comfortably in 64 GiB.
* Tensor parallelism would add a NCCL/RCCL communicator per layer over a link
  that is already the bottleneck.  It is explicitly rejected (ADR-004/ADR-009).
* FSDP is supported through ``--sharding fsdp`` for models that stop fitting,
  but it is not the default because it increases collective traffic.

Launch
------
``torchrun``-style environment is injected by the SLURM script:

    export RANK=$SLURM_PROCID WORLD_SIZE=$SLURM_NTASKS LOCAL_RANK=$SLURM_LOCALID
    export MASTER_ADDR=$(scontrol show hostnames "$SLURM_NODELIST" | head -n1)
    export MASTER_PORT=29500
    python -m istar_neuron.training.trainer_distributed \
        --config configs/training/nano-pretrain.yaml \
        --steps 200 --output-dir "$OUTPUT" --device cuda

The module never submits jobs and never selects a partition.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import time
from dataclasses import asdict, fields
from pathlib import Path
from typing import Any

from istar_neuron.architectures.config import ModelConfig
from istar_neuron.training.checkpoint import CheckpointMeta, load_checkpoint, save_checkpoint
from istar_neuron.training.schedules import ScheduleConfig, lr_at_step
from istar_neuron.training.trainer import (
    RunRecord,
    TokenStreamDataset,
    TrainConfig,
    _autocast_context,
    resolve_device,
)
from istar_neuron.utils.config_io import load_config
from istar_neuron.utils.logging import get_logger, setup_logging
from istar_neuron.utils.seeding import seed_everything

LOGGER = get_logger(__name__)


# --------------------------------------------------------------------------- #
# Config plumbing
# --------------------------------------------------------------------------- #
_MODEL_FIELDS = {field.name for field in fields(ModelConfig)}
_TRAIN_FIELDS = {field.name for field in fields(TrainConfig)}


def _filter(payload: dict[str, Any], allowed: set[str]) -> dict[str, Any]:
    return {key: value for key, value in payload.items() if key in allowed}


_TRAIN_ALIASES = {
    "lr": "peak_lr",
    "learning_rate": "peak_lr",
    "checkpoint_every_steps": "checkpoint_every",
    "log_every_steps": "log_every",
}


def _normalise_train_section(training: dict[str, Any]) -> dict[str, Any]:
    """Map the recipe keys used in configs/models/*.yaml onto TrainConfig fields.

    Keys that have no counterpart are reported rather than silently dropped, so a
    typo in a training recipe cannot hide inside a "successful" run.
    """
    mapped: dict[str, Any] = {}
    dropped: list[str] = []
    for key, value in dict(training).items():
        target = _TRAIN_ALIASES.get(key, key)
        if target in _TRAIN_FIELDS:
            mapped[target] = value
        else:
            dropped.append(key)
    if dropped:
        LOGGER.warning("ignoring unsupported training keys: %s", ", ".join(sorted(dropped)))
    return mapped


def _normalise_model_section(section: Any) -> dict[str, Any]:
    """Flatten the ``{name, architecture, family, params: {...}}`` shape.

    Model YAML files nest the architecture under ``params:`` while
    ``ModelConfig`` keeps its fields flat.  Without this, loading
    ``configs/models/*.yaml`` produced a default (unnamed) configuration.
    """
    if not isinstance(section, dict):
        raise TypeError(f"model section must be a mapping, got {type(section).__name__}")
    nested = section.get("params")
    if isinstance(nested, dict):
        merged = {key: value for key, value in section.items() if key != "params"}
        merged.update(nested)
        return merged
    return dict(section)


def _load_model_payload(path: str | Path) -> dict[str, Any]:
    payload = load_config(path)
    section = payload.get("model") if isinstance(payload, dict) else None
    if isinstance(section, dict):
        return _normalise_model_section(section)
    if isinstance(payload, dict) and isinstance(payload.get("params"), dict):
        return _normalise_model_section(payload)
    return payload


def model_config_from_dict(payload: dict[str, Any]) -> ModelConfig:
    data = _filter(payload, _MODEL_FIELDS)
    if "layer_types" in data and isinstance(data["layer_types"], list):
        data["layer_types"] = tuple(data["layer_types"])
    if "name" not in data:
        data["name"] = str(payload.get("model_name", "unnamed"))
    return ModelConfig(**data)


def load_run_config(path: str | Path) -> tuple[ModelConfig, TrainConfig]:
    """Load a training YAML that either embeds or references the model config."""
    payload = load_config(path)
    model_section = payload.get("model")
    if isinstance(model_section, str):
        model_payload = _load_model_payload(model_section)
    elif isinstance(model_section, dict):
        model_payload = _normalise_model_section(model_section)
    elif "model_config" in payload and isinstance(payload["model_config"], str):
        model_payload = _load_model_payload(payload["model_config"])
    else:
        model_payload = _normalise_model_section(payload)

    training = payload.get("training") if isinstance(payload.get("training"), dict) else payload
    model_config = model_config_from_dict(model_payload)
    train_config = TrainConfig(**_normalise_train_section(dict(training))).validate()
    return model_config, train_config


# --------------------------------------------------------------------------- #
# Distributed helpers
# --------------------------------------------------------------------------- #
def _dist_env() -> tuple[int, int, int]:
    rank = int(os.environ.get("RANK", os.environ.get("SLURM_PROCID", "0")))
    world_size = int(os.environ.get("WORLD_SIZE", os.environ.get("SLURM_NTASKS", "1")))
    local_rank = int(os.environ.get("LOCAL_RANK", os.environ.get("SLURM_LOCALID", "0")))
    return rank, world_size, local_rank


def _init_process_group(backend: str, rank: int, world_size: int) -> Any:
    import torch
    import torch.distributed as dist

    if world_size <= 1 or dist.is_initialized():
        return dist
    os.environ.setdefault("MASTER_ADDR", "127.0.0.1")
    os.environ.setdefault("MASTER_PORT", "29500")
    dist.init_process_group(backend=backend, rank=rank, world_size=world_size)
    if backend in ("nccl", "rccl") and torch.cuda.is_available():
        torch.cuda.set_device(rank % max(1, torch.cuda.device_count()))
    return dist


def _wrap_model(model: Any, *, sharding: str, local_rank: int) -> Any:
    import torch
    from torch.nn.parallel import DistributedDataParallel

    if sharding == "fsdp":
        from torch.distributed.fsdp import FullyShardedDataParallel

        return FullyShardedDataParallel(model)
    device = torch.device("cuda", local_rank) if torch.cuda.is_available() else torch.device("cpu")
    return DistributedDataParallel(
        model.to(device), device_ids=[local_rank] if torch.cuda.is_available() else None
    )


def _synthetic_stream(
    sequence_length: int, *, steps: int, batch_tokens: int, seed: int
) -> list[int]:
    """Deterministic local token stream (no dataset download, no network)."""
    total = max((steps + 2) * batch_tokens, 4 * sequence_length)
    state = seed or 1
    stream = []
    for _ in range(total):
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        stream.append(state % 32000)
    return stream


# --------------------------------------------------------------------------- #
# Trainer
# --------------------------------------------------------------------------- #
def train_distributed(
    model_config: ModelConfig,
    train_config: TrainConfig,
    *,
    backend: str = "nccl",
    sharding: str = "ddp",
    tokens: list[int] | None = None,
) -> dict[str, Any]:
    import torch

    rank, world_size, local_rank = _dist_env()
    is_main = rank == 0
    dist = _init_process_group(backend, rank, world_size)

    seed_everything(train_config.seed + rank)
    device = resolve_device(train_config.device)
    model = build_model(model_config)
    if world_size > 1:
        model = _wrap_model(model, sharding=sharding, local_rank=local_rank)
    else:
        model = model.to(device)

    optimizer = torch.optim.AdamW(
        model.parameters(),
        lr=train_config.peak_lr,
        betas=(train_config.beta1, train_config.beta2),
        eps=train_config.eps,
        weight_decay=train_config.weight_decay,
    )

    schedule = ScheduleConfig(
        name="cosine" if train_config.schedule == "cosine" else train_config.schedule,
        peak_lr=train_config.peak_lr,
        min_lr_ratio=train_config.min_lr_ratio,
        warmup_steps=train_config.warmup_steps,
        decay_steps=max(train_config.decay_steps, train_config.steps),
    )

    if tokens is None:
        tokens = _synthetic_stream(
            train_config.sequence_length,
            steps=train_config.steps,
            batch_tokens=train_config.global_batch_tokens,
            seed=train_config.seed,
        )
    dataset = TokenStreamDataset(
        tokens, sequence_length=train_config.sequence_length, seed=train_config.seed
    )

    accumulation = train_config.accumulation_steps
    micro_sequences = max(1, train_config.micro_batch_tokens // train_config.sequence_length)
    output_dir = Path(train_config.output_dir)
    if is_main:
        output_dir.mkdir(parents=True, exist_ok=True)
    metrics_path = output_dir / f"metrics-rank{rank}.jsonl"

    generator = torch.Generator().manual_seed(train_config.seed)
    start_step = 0
    if train_config.resume_from:
        start_step = load_checkpoint(
            train_config.resume_from, model=model, optimizer=optimizer
        ).step

    model.train()
    started = time.monotonic()
    last_loss = math.nan
    tokens_done = start_step * train_config.global_batch_tokens

    with metrics_path.open("a", encoding="utf-8") as metrics:
        for step in range(start_step, train_config.steps):
            lr = lr_at_step(step, schedule)
            for group in optimizer.param_groups:
                group["lr"] = lr

            optimizer.zero_grad(set_to_none=True)
            loss_value = 0.0
            for micro in range(accumulation):
                batch = dataset.batch(micro_sequences, generator=generator).to(device)
                sync_context = (
                    model.no_sync()
                    if (world_size > 1 and micro < accumulation - 1 and hasattr(model, "no_sync"))
                    else _nullcontext()
                )
                with (
                    sync_context,
                    _autocast_context(device, train_config.precision, device != "cpu"),
                ):
                    output = model(batch, labels=batch)
                    loss = output["loss"] if isinstance(output, dict) else output
                    loss = loss / accumulation
                loss.backward()
                loss_value += float(loss.detach())

            if train_config.grad_clip > 0:
                torch.nn.utils.clip_grad_norm_(model.parameters(), train_config.grad_clip)
            optimizer.step()
            torch.cuda.synchronize() if device == "cuda" else None

            tokens_done += train_config.global_batch_tokens
            last_loss = loss_value
            elapsed = time.monotonic() - started
            record = RunRecord(
                step=step,
                loss=loss_value,
                learning_rate=lr,
                tokens=tokens_done,
                tokens_per_second=tokens_done / elapsed if elapsed > 0 else 0.0,
                elapsed_seconds=elapsed,
            )
            metrics.write(json.dumps(record.to_dict()) + "\n")

            if is_main and (step + 1) % max(1, train_config.log_every) == 0:
                LOGGER.info(
                    "step %s/%s loss %.4f lr %.3e tok/s %.1f",
                    step + 1,
                    train_config.steps,
                    loss_value,
                    lr,
                    record.tokens_per_second,
                )
            if (step + 1) % max(1, train_config.checkpoint_every) == 0:
                _save(
                    step + 1,
                    tokens_done,
                    model_config,
                    train_config,
                    model,
                    optimizer,
                    is_main,
                    rank,
                )

    if train_config.checkpoint_every and train_config.steps % train_config.checkpoint_every != 0:
        _save(
            train_config.steps,
            tokens_done,
            model_config,
            train_config,
            model,
            optimizer,
            is_main,
            rank,
        )

    if world_size > 1 and dist.is_initialized():
        dist.barrier()
        dist.destroy_process_group()

    return {
        "steps": train_config.steps,
        "final_loss": last_loss,
        "tokens": tokens_done,
        "world_size": world_size,
        "backend": backend,
        "output_dir": str(output_dir),
    }


def _nullcontext() -> Any:
    from contextlib import nullcontext

    return nullcontext()


def _save(
    step: int,
    tokens_seen: int,
    model_config: ModelConfig,
    train_config: TrainConfig,
    model: Any,
    optimizer: Any,
    is_main: bool,
    rank: int,
) -> None:
    if not is_main:
        return
    meta = CheckpointMeta(
        step=step,
        tokens_seen=tokens_seen,
        model_name=model_config.name,
        model_config=asdict(model_config),
        train_config=asdict(train_config),
        extra={"rank": rank},
    )
    target = Path(train_config.output_dir) / f"step-{step:07d}"
    save_checkpoint(
        target,
        model=model.module if hasattr(model, "module") else model,
        optimizer=optimizer,
        meta=meta,
    )


def build_model(config: ModelConfig) -> Any:
    """Lazy import so the module can be introspected without torch installed."""
    from istar_neuron.architectures.torch_model import build_model as _build

    return _build(config)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Data-parallel Neuron trainer (DDP/FSDP).")
    parser.add_argument(
        "--config", required=True, help="training YAML (may reference the model YAML)"
    )
    parser.add_argument("--steps", type=int, default=None, help="override the number of steps")
    parser.add_argument("--output-dir", default=None, help="override the run directory")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--backend", default=os.environ.get("NEURON_DDP_BACKEND", "nccl"))
    parser.add_argument("--sharding", choices=("ddp", "fsdp"), default="ddp")
    parser.add_argument("--resume-from", default="")
    parser.add_argument("--log-level", default="INFO")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    setup_logging(args.log_level)
    model_config, train_config = load_run_config(args.config)
    overrides: dict[str, Any] = {"device": args.device}
    if args.steps is not None:
        overrides["steps"] = args.steps
        overrides["decay_steps"] = args.steps
    if args.output_dir:
        overrides["output_dir"] = args.output_dir
    if args.resume_from:
        overrides["resume_from"] = args.resume_from
    train_config = TrainConfig(**{**asdict(train_config), **overrides}).validate()

    summary = train_distributed(
        model_config,
        train_config,
        backend=args.backend,
        sharding=args.sharding,
    )
    if _dist_env()[0] == 0:
        LOGGER.info("training finished: %s", json.dumps(summary))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
