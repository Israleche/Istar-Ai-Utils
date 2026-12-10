"""Regression tests for ``trainer_distributed.load_run_config``.

The SLURM scripts pass ``--config configs/models/neuron-nano.yaml`` by default.
That file nests the architecture under ``params:`` and uses recipe key names
that differ from TrainConfig (``lr`` vs ``peak_lr``).  A naive filter used to
produce a default (unnamed) ModelConfig and a default TrainConfig, silently
training the wrong architecture.  These tests pin the correct behaviour.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from istar_neuron.training.trainer_distributed import load_run_config

CONFIG_DIR = Path(__file__).resolve().parents[2] / "configs" / "models"


def _load(name: str):
    return load_run_config(CONFIG_DIR / name)


def test_nano_config_yields_declared_architecture():
    config, train = _load("neuron-nano.yaml")
    assert config.name == "neuron-nano"
    assert config.architecture == "dense"
    assert config.num_hidden_layers == 24
    assert config.hidden_size == 1024
    assert config.num_attention_heads == 16
    assert config.num_key_value_heads == 4
    assert config.vocab_size == 32768
    assert config.tie_word_embeddings is True
    assert train.peak_lr == pytest.approx(0.0012)
    assert train.warmup_steps == 400
    assert train.sequence_length == 2048
    assert train.global_batch_tokens == 524288
    assert train.accumulation_steps == 64


def test_spark_config_yields_declared_architecture():
    config, train = _load("neuron-spark.yaml")
    assert config.name == "neuron-spark"
    assert config.hidden_size == 1536
    assert config.head_dim == 128
    assert config.num_attention_heads == 12
    assert train.peak_lr == pytest.approx(0.001)
    assert train.sequence_length == 4096


def test_hybrid_config_preserves_hybrid_fields():
    config, _ = _load("neuron-nano-hybrid.yaml")
    assert config.architecture == "hybrid"
    assert config.attn_output_gate is True
    assert config.linear_num_key_heads == 8
    assert config.mtp_num_hidden_layers == 1


def test_load_run_config_rejects_missing_file():
    with pytest.raises(Exception):
        load_run_config(CONFIG_DIR / "does-not-exist.yaml")
