"""Learning-rate and weight-decay schedules.

Implemented as pure functions of the optimiser step so that they can be unit
tested without a model, and so that a resumed run reproduces exactly the same
curve as an uninterrupted one.

Supported schedules
-------------------
``cosine``
    Linear warmup followed by a cosine decay to ``min_lr_ratio * peak_lr``.
    This is the default used by most modern small-model recipes.
``wsd`` (warmup-stable-decay)
    Linear warmup, a stable plateau, then a linear (or 1-sqrt) decay.  The
    plateau makes the schedule insensitive to the exact length of a run,
    which is convenient when the token budget is decided late.
``constant``
    Warmup then constant; used for controlled ablations.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

ScheduleName = Literal["cosine", "wsd", "constant"]


@dataclass(frozen=True)
class ScheduleConfig:
    """Configuration of a learning-rate schedule."""

    name: ScheduleName = "cosine"
    peak_lr: float = 3e-4
    min_lr_ratio: float = 0.1
    warmup_steps: int = 100
    decay_steps: int = 1000
    stable_steps: int = 0

    def validate(self) -> "ScheduleConfig":
        if self.name not in ("cosine", "wsd", "constant"):
            raise ValueError(f"unknown schedule {self.name!r}")
        if self.peak_lr <= 0:
            raise ValueError("peak_lr must be positive")
        if not 0.0 <= self.min_lr_ratio <= 1.0:
            raise ValueError("min_lr_ratio must be in [0, 1]")
        if self.warmup_steps < 0:
            raise ValueError("warmup_steps must be >= 0")
        if self.decay_steps < 1:
            raise ValueError("decay_steps must be >= 1")
        return self


def _warmup_factor(step: int, warmup_steps: int) -> float:
    if warmup_steps <= 0:
        return 1.0
    return min(1.0, (step + 1) / warmup_steps)


def lr_at_step(step: int, config: ScheduleConfig) -> float:
    """Return the learning rate for optimiser ``step`` (0-based)."""
    config.validate()
    min_lr = config.peak_lr * config.min_lr_ratio

    if step < config.warmup_steps:
        return config.peak_lr * _warmup_factor(step, config.warmup_steps)

    progress = step - config.warmup_steps
    if config.name == "constant":
        return config.peak_lr
    if config.name == "cosine":
        span = max(config.decay_steps, 1)
        cosine = 0.5 * (1.0 + math.cos(math.pi * min(progress / span, 1.0)))
        return min_lr + (config.peak_lr - min_lr) * cosine
    # warmup-stable-decay
    if progress < config.stable_steps:
        return config.peak_lr
    decay_progress = min((progress - config.stable_steps) / max(config.decay_steps, 1), 1.0)
    return min_lr + (config.peak_lr - min_lr) * (1.0 - decay_progress)


def weight_decay_at_step(step: int, config: ScheduleConfig, *, final_value: float = 0.1) -> float:
    """Weight-decay schedule.

    A common recipe (used by several 2025-2026 small-model releases) decays
    the weight decay to zero over the last 10 % of training, which removes the
    final transient caused by a non-zero decay on rarely-updated weights.
    """
    total = config.warmup_steps + config.stable_steps + config.decay_steps
    if total <= 0:
        return final_value
    remaining = total - step
    decay_window = max(int(0.1 * total), 1)
    if remaining > decay_window:
        return final_value
    return final_value * max(remaining, 0) / decay_window
