"""Integration tests that require PyTorch.

These verify that the analytic parameter counter and the reference PyTorch
model agree exactly - the check that makes the resource estimates trustworthy
without having to instantiate a 300M model on a GPU.
"""

from __future__ import annotations

import pytest

from istar_neuron.architectures.config import ModelConfig
from istar_neuron.architectures.counting import count_parameters

torch = pytest.importorskip("torch")

from istar_neuron.architectures.torch_model import build_model  # noqa: E402


def _config(**overrides) -> ModelConfig:
    params = {
        "name": "integration-tiny",
        "vocab_size": 512,
        "num_hidden_layers": 2,
        "hidden_size": 64,
        "intermediate_size": 128,
        "num_attention_heads": 4,
        "num_key_value_heads": 2,
        "head_dim": 16,
    }
    params.update(overrides)
    return ModelConfig.from_dict(params)


@pytest.mark.torch
@pytest.mark.parametrize(
    "overrides",
    [
        {},
        {"num_key_value_heads": 4},  # MHA
        {"num_key_value_heads": 1},  # MQA
        {"attn_output_gate": True},
        {"qk_norm": False},
        {"tie_word_embeddings": False},
        {"mtp_num_hidden_layers": 1},
        {"use_bias": True},
    ],
)
def test_analytic_count_matches_torch(overrides: dict) -> None:
    config = _config(**overrides)
    model = build_model(config)
    analytic = count_parameters(config).total
    actual = sum(p.numel() for p in model.parameters())
    assert analytic == actual, f"analytic count {analytic} != torch count {actual} for {overrides}"


@pytest.mark.torch
def test_hybrid_count_matches_torch() -> None:
    config = _config(
        architecture="hybrid",
        metadata={"linear_attention_interval": 2},
        linear_num_key_heads=2,
        linear_num_value_heads=2,
        linear_key_head_dim=16,
        linear_value_head_dim=16,
    )
    model = build_model(config)
    analytic = count_parameters(config).total
    actual = sum(p.numel() for p in model.parameters())
    assert analytic == actual


@pytest.mark.torch
def test_forward_produces_finite_loss() -> None:
    config = _config()
    model = build_model(config)
    tokens = torch.randint(0, config.vocab_size, (2, 32))
    output = model(tokens, labels=tokens)
    assert torch.isfinite(output["loss"]).item()
    assert output["logits"].shape == (2, 32, config.vocab_size)


@pytest.mark.torch
def test_backward_updates_parameters() -> None:
    config = _config()
    model = build_model(config)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-2)
    tokens = torch.randint(0, config.vocab_size, (2, 16))
    before = model.embed_tokens.weight.detach().clone()
    output = model(tokens, labels=tokens)
    output["loss"].backward()
    grads = [p.grad for p in model.parameters() if p.grad is not None]
    assert grads, "no gradients were produced"
    assert any(torch.isfinite(g).all() for g in grads)
    optimizer.step()
    assert not torch.equal(before, model.embed_tokens.weight)


@pytest.mark.torch
def test_generate_is_deterministic() -> None:
    config = _config()
    torch.manual_seed(0)
    model = build_model(config).eval()
    prompt = torch.randint(0, config.vocab_size, (1, 8))
    first = model.generate(prompt, max_new_tokens=4)
    second = model.generate(prompt, max_new_tokens=4)
    assert torch.equal(first, second)
