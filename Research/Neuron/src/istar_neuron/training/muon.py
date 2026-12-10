"""Reference-quality Muon optimizer (Newton-Schulz orthogonalised momentum).

Evidence and scope
------------------
Muon was published by Moonshot AI/Tsinghua (arXiv 2502.16982, 24 Feb 2025).  The
two fixes that make it scale are (1) weight decay and (2) a per-parameter update
scale so the update RMS matches AdamW across matrix shapes: the RMS of an
orthogonalised ``m x n`` matrix is ``sqrt(1 / max(m, n))``, so multiplying the
update by ``0.2 * sqrt(max(m, n))`` targets the ~0.2 RMS AdamW produces.

This module is a *reference* implementation for the Phase D ablation recorded in
``research/decisions/ADR-005``.  It favours correctness and readability over
fused kernels: expect it to be slower per step than AdamW, so the ablation must
compare loss per wall-clock, not only loss per token.

Rules used (common to public Muon implementations):

* matrix parameters (``ndim >= 2``) except embeddings and the LM head -> Muon;
* everything else (embeddings, LM head, norms, biases) -> AdamW;
* weight decay is mandatory inside the Muon group.

``newton_schulz_orthogonalize`` is a pure function so it can be unit-tested in
isolation.  Note that the 5-step quintic iteration is a spectral *flattening*
approximation tuned for gradient-like spectra: it raises the smallest singular
value and keeps the largest bounded, but it does not produce an exactly unit
spectrum, and this module does not claim it does.
"""

from __future__ import annotations

import math
from typing import Any, Iterable

import torch

_MUON_COEFFICIENTS = (3.4445, -4.7750, 2.0315)
_RMS_TARGET = 0.2


def newton_schulz_orthogonalize(
    matrix: torch.Tensor, steps: int = 5, eps: float = 1e-7
) -> torch.Tensor:
    """Approximate the semi-orthogonal factor of ``matrix`` via Newton-Schulz.

    Expects a 2-D tensor.  Uses the quintic Newton-Schulz coefficients from the
    public reference implementations, iterated in float32.
    """
    if matrix.ndim != 2:
        raise ValueError(f"expected a 2-D tensor, got {matrix.ndim}-D")
    if steps < 1:
        raise ValueError("steps must be >= 1")

    a, b, c = _MUON_COEFFICIENTS
    work = matrix.float()
    transposed = work.size(0) > work.size(1)
    if transposed:
        work = work.mT
    # Keep the spectral norm <= 1 before iterating (required for convergence).
    work = work / (work.norm() + eps)
    for _ in range(steps):
        gram = work @ work.mT
        work = a * work + (b * gram + c * (gram @ gram)) @ work
    if transposed:
        work = work.mT
    return work


class MuonAdamW(torch.optim.Optimizer):
    """Muon for hidden matrices, AdamW for embeddings/heads/norms."""

    _HEAD_TOKENS = ("embed", "lm_head", "wte", "w_out")

    def __init__(
        self,
        named_parameters: Iterable[tuple[str, torch.nn.Parameter]],
        *,
        lr: float,
        weight_decay: float,
        momentum: float = 0.95,
        adam_betas: tuple[float, float] = (0.9, 0.95),
        adam_eps: float = 1e-8,
    ) -> None:
        matrix, adam = [], []
        for name, param in named_parameters:
            if not param.requires_grad:
                continue
            lowered = name.lower()
            is_head = any(token in lowered for token in self._HEAD_TOKENS)
            if param.ndim >= 2 and not is_head:
                matrix.append(param)
            else:
                adam.append(param)

        defaults = dict(
            lr=lr,
            weight_decay=weight_decay,
            momentum=momentum,
            adam_betas=tuple(adam_betas),
            adam_eps=adam_eps,
            use_muon=False,
        )
        groups: list[dict[str, Any]] = []
        if matrix:
            groups.append(dict(params=matrix, use_muon=True))
        if adam:
            groups.append(dict(params=adam, use_muon=False, weight_decay=0.0))
        super().__init__(groups, defaults)

    @torch.no_grad()
    def step(self, closure: Any = None):
        loss = closure() if closure is not None else None
        for group in self.param_groups:
            lr = group["lr"]
            weight_decay = group["weight_decay"]
            if group["use_muon"]:
                momentum = group["momentum"]
                for param in group["params"]:
                    grad = param.grad
                    if grad is None:
                        continue
                    state = self.state[param]
                    if "momentum_buffer" not in state:
                        state["momentum_buffer"] = grad.detach().clone()
                    else:
                        state["momentum_buffer"].mul_(momentum).add_(grad.detach())
                    update = newton_schulz_orthogonalize(state["momentum_buffer"], steps=5)
                    update = update * (_RMS_TARGET * math.sqrt(max(update.size(0), update.size(1))))
                    if weight_decay:
                        param.mul_(1.0 - lr * weight_decay)
                    param.add_(update.to(param.dtype), alpha=-lr)
                continue
            beta1, beta2 = group["adam_betas"]
            eps = group["adam_eps"]
            for param in group["params"]:
                grad = param.grad
                if grad is None:
                    continue
                state = self.state[param]
                if "step" not in state:
                    state["step"] = 0
                    state["exp_avg"] = torch.zeros_like(param)
                    state["exp_avg_sq"] = torch.zeros_like(param)
                state["step"] += 1
                exp_avg, exp_avg_sq = state["exp_avg"], state["exp_avg_sq"]
                exp_avg.mul_(beta1).add_(grad.detach(), alpha=1.0 - beta1)
                exp_avg_sq.mul_(beta2).addcmul_(grad.detach(), grad.detach(), value=1.0 - beta2)
                if weight_decay:
                    param.mul_(1.0 - lr * weight_decay)
                bias_correction1 = 1.0 - beta1 ** state["step"]
                bias_correction2 = 1.0 - beta2 ** state["step"]
                denom = (exp_avg_sq.sqrt() / math.sqrt(bias_correction2)).add_(eps)
                param.addcdiv_(exp_avg, denom, value=-lr / bias_correction1)
        return loss


def build_muon(
    named_parameters,
    *,
    lr: float,
    weight_decay: float,
    beta1: float = 0.9,
    beta2: float = 0.95,
    eps: float = 1e-8,
    momentum: float = 0.95,
) -> MuonAdamW:
    """Entry point used by ``trainer._build_optimizer``."""
    return MuonAdamW(
        named_parameters,
        lr=lr,
        weight_decay=weight_decay,
        momentum=momentum,
        adam_betas=(beta1, beta2),
        adam_eps=eps,
    )
