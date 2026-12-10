"""End-to-end smoke test: synthetic data -> training -> checkpoint -> resume.

This is the acceptance test for the repository's core promise: the whole
pipeline runs on a CPU with no downloads and no GPU.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import pytest

from istar_neuron.architectures.config import ModelConfig

torch = pytest.importorskip("torch")

from istar_neuron.data.synth import generate_documents  # noqa: E402
from istar_neuron.tokenization.byte_tokenizer import ByteTokenizer  # noqa: E402
from istar_neuron.training.trainer import (  # noqa: E402
    TokenStreamDataset,
    TrainConfig,
    Trainer,
)


def _tiny_model_config() -> ModelConfig:
    return ModelConfig.from_dict(
        {
            "name": "smoke-tiny",
            "vocab_size": 512,
            "num_hidden_layers": 2,
            "hidden_size": 64,
            "intermediate_size": 128,
            "num_attention_heads": 4,
            "num_key_value_heads": 2,
            "head_dim": 16,
        }
    )


def _dataset(sequence_length: int = 64) -> TokenStreamDataset:
    tokenizer = ByteTokenizer()
    stream: list[int] = []
    for document in generate_documents(64, seed=7):
        stream.extend(tokenizer.encode(document, add_eos=True))
    return TokenStreamDataset(stream, sequence_length=sequence_length, seed=7)


@pytest.mark.torch
@pytest.mark.slow
def test_training_smoke(tmp_path: Path) -> None:
    config = TrainConfig(
        steps=6,
        sequence_length=64,
        global_batch_tokens=256,
        micro_batch_tokens=128,
        peak_lr=1e-3,
        warmup_steps=2,
        decay_steps=6,
        log_every=1,
        checkpoint_every=3,
        output_dir=str(tmp_path / "run"),
        device="cpu",
        precision="fp32",
        seed=3,
    )
    trainer = Trainer(_tiny_model_config(), config, dataset=_dataset(64))
    records = trainer.run()
    assert len(records) == 6
    assert all(math.isfinite(record.loss) for record in records)
    metrics = (tmp_path / "run" / "metrics.jsonl").read_text(encoding="utf-8")
    lines = [json.loads(line) for line in metrics.strip().splitlines()]
    assert len(lines) == 6
    assert lines[-1]["tokens"] == 6 * 256


@pytest.mark.torch
@pytest.mark.slow
def test_checkpoint_roundtrip_preserves_parameters(tmp_path: Path) -> None:
    config = TrainConfig(
        steps=3,
        sequence_length=64,
        global_batch_tokens=256,
        micro_batch_tokens=128,
        output_dir=str(tmp_path / "run"),
        device="cpu",
        precision="fp32",
        seed=5,
    )
    trainer = Trainer(_tiny_model_config(), config, dataset=_dataset(64))
    trainer.run()
    checkpoint_path = trainer.save(tmp_path / "ckpt")
    reference = {name: param.detach().clone() for name, param in trainer.model.named_parameters()}

    restored_config = TrainConfig(**{**config.__dict__, "resume_from": str(checkpoint_path)})
    restored = Trainer(_tiny_model_config(), restored_config, dataset=_dataset(64))
    assert restored.step == trainer.step
    assert restored.tokens_seen == trainer.tokens_seen
    for name, param in restored.model.named_parameters():
        assert torch.equal(param, reference[name]), name
