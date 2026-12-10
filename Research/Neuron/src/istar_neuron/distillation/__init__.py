"""Distillation helpers (sequence-level and logit KD)."""

from __future__ import annotations

from istar_neuron.distillation.kd import (
    TeacherProvenance,
    logit_kd_loss,
    sequence_level_kd_loss,
)

__all__ = ["TeacherProvenance", "logit_kd_loss", "sequence_level_kd_loss"]
