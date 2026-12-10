"""Distillation utilities.

The distillation strategy for Istar Neuron is documented in
``docs/neuron/14-distillation.md``.  The code here provides the two pieces
that are unambiguous and licence-safe:

* ``sequence_level_kd_loss`` - cross-entropy against a teacher's generated
  tokens (teacher outputs must come from a model whose licence permits
  distillation, and the provenance must be recorded in the run manifest).
* ``logit_kd_loss`` - KL divergence between student and teacher
  distributions, which requires access to the teacher's logits (a much
  stronger restriction; the default path is sequence-level KD).

Nothing in this module fetches a teacher model or downloads data.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class TeacherProvenance:
    """Provenance record that must accompany any distillation run.

    Every field has to be filled in before the resulting weights may be
    released: the licence of the teacher determines whether the derived model
    may be published at all.
    """

    teacher_id: str
    teacher_version: str
    teacher_license: str
    distillation_permitted: bool
    prompts_source: str
    sampling: str
    generated_at: str
    notes: str = ""

    def validate(self) -> "TeacherProvenance":
        if not self.teacher_id:
            raise ValueError("teacher_id is required")
        if not self.teacher_license:
            raise ValueError("teacher_license is required")
        if not self.distillation_permitted:
            raise ValueError(
                f"distillation from {self.teacher_id!r} is not permitted by "
                f"{self.teacher_license!r}; the run must not be published"
            )
        return self

    def to_dict(self) -> dict[str, Any]:
        return {
            "teacher_id": self.teacher_id,
            "teacher_version": self.teacher_version,
            "teacher_license": self.teacher_license,
            "distillation_permitted": self.distillation_permitted,
            "prompts_source": self.prompts_source,
            "sampling": self.sampling,
            "generated_at": self.generated_at,
            "notes": self.notes,
        }


def sequence_level_kd_loss(
    student_logits: Any, teacher_tokens: Any, *, ignore_index: int = -100
) -> Any:
    """Cross-entropy of the student against the teacher's sampled tokens.

    ``student_logits`` has shape ``(batch, seq, vocab)`` and ``teacher_tokens``
    has shape ``(batch, seq)``.
    """
    import torch
    import torch.nn.functional as F

    shift_logits = student_logits[:, :-1, :].contiguous()
    shift_targets = teacher_tokens[:, 1:].contiguous()
    return F.cross_entropy(
        shift_logits.view(-1, shift_logits.size(-1)).float(),
        shift_targets.view(-1),
        ignore_index=ignore_index,
    )


def logit_kd_loss(student_logits: Any, teacher_logits: Any, *, temperature: float = 1.0) -> Any:
    """KL divergence between student and teacher logit distributions."""
    import torch
    import torch.nn.functional as F

    student = F.log_softmax(student_logits / temperature, dim=-1)
    teacher = F.log_softmax(teacher_logits / temperature, dim=-1)
    return F.kl_div(
        student.view(-1, student.size(-1)),
        teacher.view(-1, teacher.size(-1)),
        reduction="batchmean",
        log_target=True,
    ) * (temperature**2)
