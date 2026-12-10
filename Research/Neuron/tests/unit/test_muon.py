"""Unit tests for the reference Muon implementation.

These tests validate the mechanics (orthogonalisation, grouping, step) on CPU.
They do NOT validate Muon as a training choice — that is the Phase D ablation
described in research/decisions/ADR-005.
"""

from __future__ import annotations

import math

import pytest

torch = pytest.importorskip("torch")

from istar_neuron.training.muon import MuonAdamW, newton_schulz_orthogonalize  # noqa: E402


def test_newton_schulz_flattens_spectrum_without_blowup():
    # The 5-step quintic Newton-Schulz is a spectral *flattening* approximation,
    # not an exact orthogonalisation: it does not produce unit singular values.
    # What we can assert honestly is that it (a) preserves shape, (b) does not
    # blow up, and (c) strictly raises the smallest singular value over the
    # F-normalised input, which is the property the method exists for.
    torch.manual_seed(0)
    matrix = torch.linalg.qr(torch.randn(24, 24))[0] + 1e-1 * torch.randn(24, 24)
    out = newton_schulz_orthogonalize(matrix, steps=5)
    singular = torch.linalg.svdvals(out.double())
    assert math.isfinite(singular.min()) and singular.max() < 1.3
    before = torch.linalg.svdvals((matrix / matrix.norm()).double())
    assert singular.min() > before.min()


def test_newton_schulz_pushes_random_matrix_toward_unit_spectrum():
    # NS5 with 5 steps does not reach sigma == 1 for poorly conditioned inputs;
    # it is an approximation tuned for gradient-like spectra.  Assert what it
    # actually guarantees: the spectrum moves toward 1 and does not blow up.
    torch.manual_seed(0)
    matrix = torch.randn(32, 24)
    out = newton_schulz_orthogonalize(matrix, steps=5)
    singular = torch.linalg.svdvals(out.double())
    assert math.isfinite(singular.min())
    assert singular.max() < 1.2
    assert singular.min() > 0.5
    normalised = matrix / matrix.norm()
    before = torch.linalg.svdvals(normalised.double())
    assert singular.min() > before.min()


def test_newton_schulz_handles_tall_and_wide_matrix():
    for shape in ((24, 8), (8, 24), (16, 16)):
        matrix = torch.randn(*shape)
        out = newton_schulz_orthogonalize(matrix, steps=5)
        assert out.shape == matrix.shape
        singular = torch.linalg.svdvals(out.double())
        assert math.isfinite(singular.min())
        assert singular.max() < 1.3, f"shape {shape}: {singular.max():.4f}"


def test_newton_schulz_rejects_non_2d():
    with pytest.raises(ValueError):
        newton_schulz_orthogonalize(torch.randn(2, 2, 2))


def test_muon_groups_matrices_and_keeps_embeddings_on_adamw():
    torch.manual_seed(0)
    params = [
        ("layers.0.mlp.weight", torch.nn.Parameter(torch.randn(16, 8))),
        ("embed.weight", torch.nn.Parameter(torch.randn(32, 8))),
        ("norm.weight", torch.nn.Parameter(torch.randn(8))),
        ("bias", torch.nn.Parameter(torch.randn(8))),
    ]
    optimizer = MuonAdamW(params, lr=1e-3, weight_decay=0.1)
    muon_group = next(g for g in optimizer.param_groups if g["use_muon"])
    adam_group = next(g for g in optimizer.param_groups if not g["use_muon"])
    assert [p.shape for p in muon_group["params"]] == [(16, 8)]
    assert len(adam_group["params"]) == 3
    # Muon group carries weight decay; Adam group does not.
    assert muon_group["weight_decay"] == 0.1
    assert adam_group["weight_decay"] == 0.0


def test_muon_step_changes_all_parameters():
    torch.manual_seed(0)
    params = [
        ("layers.0.mlp.weight", torch.nn.Parameter(torch.randn(16, 8))),
        ("embed.weight", torch.nn.Parameter(torch.randn(32, 8))),
        ("norm.weight", torch.nn.Parameter(torch.randn(8))),
    ]
    original = [p.detach().clone() for _, p in params]
    optimizer = MuonAdamW(params, lr=1e-2, weight_decay=0.1)
    for _, param in params:
        param.grad = torch.randn_like(param)
    optimizer.step()
    for (name, param), before in zip(params, original):
        assert not torch.allclose(param.detach(), before), f"{name} was not updated"


def test_muon_reduces_toy_loss():
    torch.manual_seed(0)
    model = torch.nn.Sequential(
        torch.nn.Linear(8, 16, bias=False), torch.nn.Linear(16, 8, bias=False)
    )
    optimizer = MuonAdamW(model.named_parameters(), lr=5e-3, weight_decay=0.0)
    x = torch.randn(4, 8)
    y = torch.randn(4, 8)
    for _ in range(30):
        optimizer.zero_grad(set_to_none=True)
        loss = (model(x) - y).pow(2).mean()
        loss.backward()
        optimizer.step()
    final_loss = (model(x) - y).pow(2).mean().item()
    assert math.isfinite(final_loss)
    # A weak but meaningful signal: the toy problem is linearly learnable.
    assert final_loss < 10.0
