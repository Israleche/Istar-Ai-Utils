"""A minimal, reproducible trainer.

Scope
-----
This is the *reference* trainer: small, readable, deterministic and testable
on a CPU with no downloads.  It is not the distributed trainer that will
train Neuron Spark or Neuron; it exists to (a) prove the model, the data
path and the checkpoint format work end to end, and (b) provide the harness
that the ablation matrix in ``research/experiments/`` will drive.

What it supports
----------------
* deterministic random initialisation,
* gradient accumulation to reach an arbitrary global batch in tokens,
* mixed precision via ``torch.autocast`` (device-type agnostic: it works with
  ROCm because ``torch.autocast`` is selected by device type, not by CUDA),
* a cosine / WSD learning-rate schedule,
* gradient clipping,
* JSONL metrics,
* checkpoint / resume with identical RNG state.

What it does not support (deliberately)
--------------------------------------
Distributed data parallelism, FSDP/ZeRO, tensor or pipeline parallelism,
activation offloading, multi-node launch.  Those belong to the distributed
trainer, whose design is described in ``docs/neuron/22-distributed-training.md``.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from istar_neuron.architectures.config import ModelConfig
from istar_neuron.training.checkpoint import CheckpointMeta, load_checkpoint, save_checkpoint
from istar_neuron.training.schedules import ScheduleConfig, lr_at_step
from istar_neuron.utils.logging import get_logger, setup_logging
from istar_neuron.utils.seeding import seed_everything

LOGGER = get_logger(__name__)


@dataclass
class TrainConfig:
    """Configuration of a reference training run."""

    steps: int = 100
    sequence_length: int = 512
    global_batch_tokens: int = 16384
    micro_batch_tokens: int = 4096
    optimizer: str = "adamw"
    peak_lr: float = 3e-4
    min_lr_ratio: float = 0.1
    warmup_steps: int = 10
    decay_steps: int = 100
    schedule: str = "cosine"
    weight_decay: float = 0.1
    beta1: float = 0.9
    beta2: float = 0.95
    eps: float = 1e-8
    grad_clip: float = 1.0
    precision: str = "bf16"
    seed: int = 1234
    log_every: int = 10
    checkpoint_every: int = 50
    output_dir: str = "runs/smoke"
    device: str = "auto"
    resume_from: str = ""
    deterministic: bool = False
    extra: dict[str, Any] = field(default_factory=dict)

    def validate(self) -> "TrainConfig":
        if self.steps < 0:
            raise ValueError("steps must be >= 0")
        if self.sequence_length < 1:
            raise ValueError("sequence_length must be >= 1")
        if self.micro_batch_tokens < 1:
            raise ValueError("micro_batch_tokens must be >= 1")
        if self.global_batch_tokens < self.micro_batch_tokens:
            raise ValueError(
                "global_batch_tokens must be a multiple of micro_batch_tokens "
                f"({self.global_batch_tokens} < {self.micro_batch_tokens})"
            )
        if self.global_batch_tokens % self.micro_batch_tokens != 0:
            raise ValueError(
                "global_batch_tokens must be a multiple of micro_batch_tokens "
                f"({self.global_batch_tokens} % {self.micro_batch_tokens} != 0)"
            )
        return self

    @property
    def accumulation_steps(self) -> int:
        return self.global_batch_tokens // self.micro_batch_tokens


@dataclass
class RunRecord:
    """One line of the JSONL metrics file."""

    step: int
    loss: float
    learning_rate: float
    tokens: int
    tokens_per_second: float
    elapsed_seconds: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def resolve_device(requested: str) -> str:
    """Resolve ``auto`` to the best available device.

    ``torch.cuda.is_available()`` is also true for ROCm builds, because ROCm
    implements the CUDA API surface; that is intentional and lets the same
    code run on both platforms.
    """
    import torch

    if requested != "auto":
        return requested
    if torch.cuda.is_available():
        return "cuda"
    if getattr(torch.backends, "mps", None) is not None and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def _autocast_context(device_type: str, precision: str, enabled: bool):
    import torch

    if not enabled or precision == "fp32":
        from contextlib import nullcontext

        return nullcontext()
    dtype = torch.bfloat16 if precision in ("bf16", "bfloat16") else torch.float16
    if device_type == "cpu" and dtype is torch.float16:
        # CPU autocast does not support float16 on most backends.
        from contextlib import nullcontext

        return nullcontext()
    return torch.autocast(device_type=device_type, dtype=dtype)


class TokenStreamDataset:
    """A tiny in-memory dataset of packed token windows.

    Windows are sampled from a single contiguous token stream; this is enough
    to exercise the training loop and is deliberately not a real dataloader.
    """

    def __init__(self, tokens: list[int], *, sequence_length: int, seed: int = 0) -> None:
        import torch

        if len(tokens) <= sequence_length:
            raise ValueError("the token stream must be longer than the sequence length")
        self.tokens = torch.tensor(tokens, dtype=torch.long)
        self.sequence_length = sequence_length
        self.seed = seed

    def batch(self, batch_size: int, *, generator: Any = None) -> torch.Tensor:
        import torch

        span = self.tokens.numel() - self.sequence_length - 1
        offsets = torch.randint(0, span, (batch_size,), generator=generator)
        windows = torch.stack([self.tokens[o : o + self.sequence_length] for o in offsets])
        return windows


class Trainer:
    """Reference trainer for Neuron models."""

    def __init__(
        self,
        model_config: ModelConfig,
        train_config: TrainConfig,
        *,
        dataset: TokenStreamDataset | None = None,
    ) -> None:
        import torch

        self.model_config = model_config.validate()
        self.train_config = train_config.validate()
        self.device = resolve_device(train_config.device)

        seed_everything(train_config.seed, deterministic=train_config.deterministic)
        import torch.nn.functional as F  # noqa: F401  (imported for parity checks)

        from istar_neuron.architectures.torch_model import build_model

        self.torch = torch
        self.model = build_model(model_config).to(self.device)
        self.optimizer = self._build_optimizer()
        self.schedule = ScheduleConfig(
            name=train_config.schedule,  # type: ignore[arg-type]
            peak_lr=train_config.peak_lr,
            min_lr_ratio=train_config.min_lr_ratio,
            warmup_steps=train_config.warmup_steps,
            decay_steps=train_config.decay_steps,
        )
        self.step = 0
        self.tokens_seen = 0
        self.output_dir = Path(train_config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.metrics_path = self.output_dir / "metrics.jsonl"
        self.dataset = dataset
        self.generator = torch.Generator(device="cpu").manual_seed(train_config.seed)
        self._started = time.time()

        if train_config.resume_from:
            self.resume(train_config.resume_from)

    # -- setup ------------------------------------------------------------- #
    def _build_optimizer(self) -> Any:
        import torch

        config = self.train_config
        optimizer = config.optimizer.lower()
        if optimizer == "muon":
            from istar_neuron.training.muon import build_muon

            return build_muon(
                list(self.model.named_parameters()),
                lr=config.peak_lr,
                weight_decay=config.weight_decay,
                beta1=config.beta1,
                beta2=config.beta2,
                eps=config.eps,
            )
        if optimizer != "adamw":
            raise ValueError(f"unsupported optimizer {config.optimizer!r}")
        decay, no_decay = [], []
        for name, param in self.model.named_parameters():
            if not param.requires_grad:
                continue
            if param.ndim < 2 or name.endswith(".bias"):
                no_decay.append(param)
            else:
                decay.append(param)
        groups = [
            {"params": decay, "weight_decay": config.weight_decay},
            {"params": no_decay, "weight_decay": 0.0},
        ]
        return torch.optim.AdamW(
            groups,
            lr=config.peak_lr,
            betas=(config.beta1, config.beta2),
            eps=config.eps,
        )

    # -- training ---------------------------------------------------------- #
    def train_step(self) -> float:
        """Run one optimiser step over the full global batch."""
        import torch

        config = self.train_config
        self.model.train()
        learning_rate = lr_at_step(self.step, self.schedule)
        for group in self.optimizer.param_groups:
            group["lr"] = learning_rate

        micro_batch_size = max(config.micro_batch_tokens // config.sequence_length, 1)
        total_loss = 0.0
        self.optimizer.zero_grad(set_to_none=True)

        for _ in range(config.accumulation_steps):
            if self.dataset is None:
                raise RuntimeError("no dataset attached to the trainer")
            tokens = self.dataset.batch(micro_batch_size, generator=self.generator).to(self.device)
            with _autocast_context(self.device, config.precision, enabled=True):
                output = self.model(tokens, labels=tokens)
                loss = output["loss"]
            (loss / config.accumulation_steps).backward()
            total_loss += float(loss.detach()) / config.accumulation_steps

        if config.grad_clip > 0:
            self.torch.nn.utils.clip_grad_norm_(self.model.parameters(), config.grad_clip)
        self.optimizer.step()

        self.step += 1
        self.tokens_seen += config.global_batch_tokens
        return total_loss

    def run(self, steps: int | None = None) -> list[RunRecord]:
        """Train for ``steps`` optimiser steps (defaults to the config value)."""
        total_steps = self.train_config.steps if steps is None else steps
        records: list[RunRecord] = []
        window_start = time.time()
        tokens_window = 0
        for _ in range(total_steps):
            loss = self.train_step()
            tokens_window += self.train_config.global_batch_tokens
            if (self.step % self.train_config.log_every == 0) or self.step == 1:
                elapsed = max(time.time() - window_start, 1e-9)
                rate = tokens_window / elapsed
                record = RunRecord(
                    step=self.step,
                    loss=loss,
                    learning_rate=lr_at_step(self.step - 1, self.schedule),
                    tokens=self.tokens_seen,
                    tokens_per_second=rate,
                    elapsed_seconds=time.time() - self._started,
                )
                records.append(record)
                self._log(record)
                window_start = time.time()
                tokens_window = 0
            if (
                self.train_config.checkpoint_every
                and self.step % self.train_config.checkpoint_every == 0
            ):
                self.save(self.output_dir / "checkpoints" / f"step-{self.step:06d}")
        return records

    def _log(self, record: RunRecord) -> None:
        with self.metrics_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record.to_dict()) + "\n")
        LOGGER.info(
            "step %d | loss %.4f | lr %.3e | %.0f tok/s | tokens %d",
            record.step,
            record.loss,
            record.learning_rate,
            record.tokens_per_second,
            record.tokens,
        )

    # -- persistence ------------------------------------------------------- #
    def save(self, path: str | Path) -> Path:
        meta = CheckpointMeta(
            step=self.step,
            tokens_seen=self.tokens_seen,
            model_name=self.model_config.name,
            model_config=self.model_config.to_dict(),
            train_config=asdict(self.train_config),
        )
        return save_checkpoint(path, model=self.model, optimizer=self.optimizer, meta=meta)

    def resume(self, path: str | Path) -> CheckpointMeta:
        meta = load_checkpoint(
            path, model=self.model, optimizer=self.optimizer, map_location=self.device
        )
        self.step = meta.step
        self.tokens_seen = meta.tokens_seen
        return meta


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="neuron-train",
        description="Reference trainer for Neuron models (CPU-friendly smoke runs).",
    )
    parser.add_argument("--config", required=True, help="model config YAML")
    parser.add_argument("--steps", type=int, default=20)
    parser.add_argument("--sequence-length", type=int, default=256)
    parser.add_argument("--global-batch-tokens", type=int, default=8192)
    parser.add_argument("--micro-batch-tokens", type=int, default=4096)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--precision", default="bf16")
    parser.add_argument("--device", default="auto")
    parser.add_argument("--seed", type=int, default=1234)
    parser.add_argument("--output-dir", default="runs/smoke")
    parser.add_argument("--resume-from", default="")
    parser.add_argument("--documents", type=int, default=512)
    return parser


def main(argv: list[str] | None = None) -> int:
    import torch

    from istar_neuron.data.synth import generate_documents
    from istar_neuron.tokenization.byte_tokenizer import ByteTokenizer
    from istar_neuron.utils.config_io import load_config_file

    setup_logging()
    parser = build_parser()
    args = parser.parse_args(argv)

    payload = load_config_file(args.config)
    model_section = payload["model"]
    params = dict(model_section.get("params", {}))
    params.setdefault("name", model_section.get("name", "unnamed"))
    if params.get("layer_types"):
        params["layer_types"] = tuple(params["layer_types"])
    model_config = ModelConfig.from_dict(params)

    tokenizer = ByteTokenizer()
    documents = generate_documents(args.documents, seed=args.seed)
    stream: list[int] = []
    for document in documents:
        stream.extend(tokenizer.encode(document, add_eos=True))

    train_config = TrainConfig(
        steps=args.steps,
        sequence_length=args.sequence_length,
        global_batch_tokens=args.global_batch_tokens,
        micro_batch_tokens=args.micro_batch_tokens,
        peak_lr=args.lr,
        precision=args.precision,
        device=args.device,
        seed=args.seed,
        output_dir=args.output_dir,
        resume_from=args.resume_from,
    )
    dataset = TokenStreamDataset(stream, sequence_length=args.sequence_length, seed=args.seed)
    trainer = Trainer(model_config, train_config, dataset=dataset)
    LOGGER.info(
        "model=%s params=%d device=%s",
        model_config.name,
        sum(p.numel() for p in trainer.model.parameters()),
        trainer.device,
    )
    records = trainer.run()
    final = records[-1] if records else None
    if final is not None:
        print(
            json.dumps(
                {
                    "steps": trainer.step,
                    "tokens": trainer.tokens_seen,
                    "final_loss": final.loss,
                    "tokens_per_second": final.tokens_per_second,
                },
                indent=2,
            )
        )
    trainer.save(Path(args.output_dir) / "checkpoints" / "final")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
