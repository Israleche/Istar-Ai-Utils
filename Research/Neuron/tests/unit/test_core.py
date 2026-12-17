"""Unit tests for the pure-python core (no torch required)."""

from __future__ import annotations

import math
from pathlib import Path

import pytest

from istar_neuron.architectures.config import ConfigValidationError, ModelConfig
from istar_neuron.architectures.counting import count_parameters, non_embedding_parameters
from istar_neuron.data.manifest import (
    Manifest,
    ManifestError,
    ShardRecord,
    main,
    mix_weights_by_stage,
)
from istar_neuron.data.pipeline import (
    NearDeduper,
    estimate_jaccard,
    estimate_tokenized_bytes,
    lsh_bands,
    minhash_signature,
    normalize_text,
    pack_sequences,
    shard_documents,
    split_documents,
)
from istar_neuron.resources.estimator import (
    activation_bytes,
    estimate_inference,
    estimate_training,
    flops_per_token,
    speculative_speedup,
)
from istar_neuron.resources.hardware import get_profile
from istar_neuron.training.schedules import ScheduleConfig, lr_at_step, weight_decay_at_step
from istar_neuron.utils.config_io import ConfigError, parse_yaml
from istar_neuron.utils.hashing import hash_json


def tiny_config(**overrides) -> ModelConfig:
    params = {
        "name": "tiny",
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


# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #


class TestModelConfig:
    def test_defaults_validate(self) -> None:
        config = tiny_config()
        assert config.gqa_group_size == 2
        assert config.n_full_attention_layers == 2
        assert config.n_linear_attention_layers == 0

    def test_rejects_indivisible_gqa(self) -> None:
        with pytest.raises(ConfigValidationError):
            tiny_config(num_attention_heads=6, num_key_value_heads=4)

    def test_rejects_unknown_key(self) -> None:
        with pytest.raises(ConfigValidationError):
            ModelConfig.from_dict({"name": "x", "not_a_field": 1})

    def test_hybrid_pattern(self) -> None:
        config = ModelConfig(
            name="h",
            architecture="hybrid",
            vocab_size=512,
            num_hidden_layers=8,
            hidden_size=64,
            intermediate_size=128,
            num_attention_heads=4,
            num_key_value_heads=2,
            head_dim=16,
            metadata={"linear_attention_interval": 4},
        ).validate()
        assert config.n_full_attention_layers == 2
        assert config.n_linear_attention_layers == 6
        assert config.resolved_layer_types[3] == "full_attention"

    def test_roundtrip(self) -> None:
        config = tiny_config()
        restored = ModelConfig.from_dict(config.to_dict())
        assert restored.to_dict() == config.to_dict()


# --------------------------------------------------------------------------- #
# Parameter counting
# --------------------------------------------------------------------------- #


class TestCounting:
    def test_tiny_model_has_expected_parameters(self) -> None:
        config = tiny_config()
        breakdown = count_parameters(config)
        # embeddings 512*64 = 32768 (tied)
        # per layer: q 64*64=4096, k 64*32=2048, v 2048, o 64*64=4096, qk 32,
        #            mlp 3*64*128=24576, norms 128
        per_layer = 4096 + 2048 + 2048 + 4096 + 32 + 24576 + 128
        assert breakdown.embedding == 32768
        assert breakdown.lm_head == 0
        assert breakdown.attention == 2 * (4096 + 2048 + 2048 + 4096)
        assert breakdown.mlp == 2 * 24576
        # + the final RMSNorm before the LM head (hidden_size).
        assert breakdown.norms == 2 * (32 + 128) + 64
        assert breakdown.total == 32768 + 2 * per_layer + 64

    def test_untied_embeddings_double_the_head(self) -> None:
        tied = count_parameters(tiny_config(tie_word_embeddings=True))
        untied = count_parameters(tiny_config(tie_word_embeddings=False))
        assert untied.total - tied.total == 512 * 64

    def test_attention_gate_changes_q_projection(self) -> None:
        plain = count_parameters(tiny_config(attn_output_gate=False))
        gated = count_parameters(tiny_config(attn_output_gate=True))
        # q projection doubles (hidden -> 2*q_dim), output projection unchanged
        delta = 2 * 64 * 64
        assert gated.attention - plain.attention == delta

    def test_hybrid_adds_linear_attention_parameters(self) -> None:
        dense_config = tiny_config()
        hybrid_config = tiny_config(
            architecture="hybrid",
            metadata={"linear_attention_interval": 2},
            linear_num_key_heads=2,
            linear_num_value_heads=2,
            linear_key_head_dim=16,
            linear_value_head_dim=16,
        )
        dense = count_parameters(dense_config)
        hybrid = count_parameters(hybrid_config)
        # 2 layers with interval 2 -> 1 linear + 1 full attention layer.
        assert hybrid_config.n_linear_attention_layers == 1
        assert hybrid.linear_attention > 0
        # The linear-attention layer replaces one full-attention layer, so the
        # totals are comparable but not necessarily larger.
        assert hybrid.attention < dense.attention

    def test_non_embedding_excludes_embeddings(self) -> None:
        config = tiny_config()
        breakdown = count_parameters(config)
        assert non_embedding_parameters(config) == breakdown.total - breakdown.embedding


# --------------------------------------------------------------------------- #
# YAML subset parser
# --------------------------------------------------------------------------- #


class TestYamlParser:
    def test_nested_mapping(self) -> None:
        parsed = parse_yaml(
            """
            model:
              name: demo
              params:
                vocab_size: 128
                qk_norm: true
                lr: 0.001
            """
        )
        assert parsed["model"]["name"] == "demo"
        assert parsed["model"]["params"]["vocab_size"] == 128
        assert parsed["model"]["params"]["qk_norm"] is True
        assert parsed["model"]["params"]["lr"] == 0.001

    def test_sequences(self) -> None:
        parsed = parse_yaml(
            """
            list:
              - one
              - two
            mapping_list:
              - name: a
                value: 1
              - name: b
                value: 2
            """
        )
        assert parsed["list"] == ["one", "two"]
        assert parsed["mapping_list"][1]["name"] == "b"

    def test_comments_and_inline_flow(self) -> None:
        parsed = parse_yaml(
            """
            # a comment
            values: [1, 2, 3]  # trailing comment
            inline: {a: 1, b: two}
            """
        )
        assert parsed["values"] == [1, 2, 3]
        assert parsed["inline"] == {"a": 1, "b": "two"}

    def test_invalid_document_raises(self) -> None:
        with pytest.raises(ConfigError):
            parse_yaml("key without colon\n")

    def test_tab_indentation_rejected(self) -> None:
        with pytest.raises(ConfigError, match="tabs are not allowed"):
            parse_yaml("model:\n\tname: demo\n")

    def test_sequence_items_with_colons_stay_scalars(self) -> None:
        parsed = parse_yaml("urls:\n  - https://example.com/x\n  - C:\\data\n  - key: value\n")
        assert parsed["urls"] == ["https://example.com/x", "C:\\data", {"key": "value"}]


# --------------------------------------------------------------------------- #
# Data pipeline
# --------------------------------------------------------------------------- #


class TestPipeline:
    def test_normalize_removes_control_characters(self) -> None:
        assert normalize_text("a\x00b   c\n\n\n\nd") == "a b c\n\nd"

    def test_minhash_is_deterministic(self) -> None:
        a = minhash_signature("hola mundo", num_perm=32)
        b = minhash_signature("hola mundo", num_perm=32)
        assert a == b

    def test_similar_documents_have_high_jaccard(self) -> None:
        a = minhash_signature("el gato come pescado en la cocina de mi casa", num_perm=65)
        b = minhash_signature("el gato come pescado en la cocina de mi casa", num_perm=65)
        c = minhash_signature("completely different content about astrophysics", num_perm=65)
        assert estimate_jaccard(a, b) > 0.95
        assert estimate_jaccard(a, c) < 0.6

    def test_lsh_bands_shape(self) -> None:
        signature = minhash_signature("texto de ejemplo", num_perm=65)
        bands = lsh_bands(signature, num_bands=13, rows_per_band=5)
        assert len(bands) == 13
        assert len(set(bands)) == 13

    def test_near_deduper_flags_duplicates(self) -> None:
        deduper = NearDeduper(num_perm=65, num_bands=13, rows_per_band=5, shingle_size=5)
        text = "un documento de prueba con bastante texto repetido"
        assert deduper.is_duplicate(text) is False
        assert deduper.is_duplicate(text) is True
        assert deduper.report.seen_near == 1

    def test_pack_sequences_is_exact(self) -> None:
        streams = [[1, 2, 3], [4, 5]]
        packed = list(pack_sequences(streams, sequence_length=3, eos_token_id=0))
        # Each document is terminated by the EOS token before packing.
        assert packed == [[1, 2, 3], [0, 4, 5]]

    def test_pack_sequences_drops_remainder(self) -> None:
        packed = list(
            pack_sequences([[1, 2, 3, 4]], sequence_length=3, eos_token_id=0, drop_last=True)
        )
        assert packed == [[1, 2, 3]]

    def test_split_is_deterministic_and_complete(self) -> None:
        documents = [f"documento numero {index}" for index in range(500)]
        first = split_documents(documents)
        second = split_documents(documents)
        assert first == second
        assert sum(len(values) for values in first.values()) == len(documents)

    def test_sharding_is_stable(self) -> None:
        documents = [f"doc {index}" for index in range(200)]
        shard0 = shard_documents(documents, num_shards=4, shard_index=0)
        shard0_again = shard_documents(list(reversed(documents)), num_shards=4, shard_index=0)
        assert sorted(shard0) == sorted(shard0_again)

    def test_tokenized_bytes_estimate(self) -> None:
        documents = ["uno dos tres cuatro cinco"] * 100
        # 100 documents x 5 words = 500 words; 500 x 1.5 tokens x 2 bytes.
        assert estimate_tokenized_bytes(documents, tokens_per_word=1.5, bytes_per_token=2) == 1500


class TestManifest:
    def _manifest(self) -> Manifest:
        return Manifest(
            name="test",
            shards=[
                ShardRecord(
                    name="a",
                    source="huggingface://x/y",
                    license="ODC-By-1.0",
                    sha256="0" * 64,
                    tokens=1000,
                ),
                ShardRecord(
                    name="b",
                    source="huggingface://x/z",
                    license="CC-BY-4.0",
                    sha256="1" * 64,
                    tokens=3000,
                    stage="sft",
                ),
            ],
        )

    def test_validate_and_hash(self) -> None:
        manifest = self._manifest().validate()
        assert manifest.total_tokens == 4000
        assert manifest.content_hash() == self._manifest().content_hash()

    def test_duplicate_shard_rejected(self) -> None:
        manifest = self._manifest()
        manifest.shards.append(manifest.shards[0])
        with pytest.raises(ManifestError):
            manifest.validate()

    def test_bad_sha_rejected(self) -> None:
        manifest = self._manifest()
        manifest.shards[0].sha256 = "short"
        with pytest.raises(ManifestError):
            manifest.validate()

    def test_split_weights_must_sum_to_one(self) -> None:
        manifest = self._manifest()
        manifest.splits = {"train": 0.5, "validation": 0.1, "test": 0.1}
        with pytest.raises(ManifestError):
            manifest.validate()

    def test_mix_weights(self) -> None:
        weights = mix_weights_by_stage(self._manifest(), stage="pretrain")
        assert math.isclose(sum(weights.values()), 1.0)
        assert weights == {"a": 1.0}

    def test_mix_weights_partial_overrides_sum_to_one(self) -> None:
        manifest = Manifest(
            name="mix",
            shards=[
                ShardRecord(
                    name="a",
                    source="s3://a",
                    license="MIT",
                    sha256="0" * 64,
                    tokens=100,
                    mix_weight=0.5,
                ),
                ShardRecord(
                    name="b",
                    source="s3://b",
                    license="MIT",
                    sha256="1" * 64,
                    tokens=100,
                    mix_weight=0.0,
                ),
                ShardRecord(
                    name="c",
                    source="s3://c",
                    license="MIT",
                    sha256="2" * 64,
                    tokens=50,
                    mix_weight=0.25,
                ),
            ],
        )
        weights = mix_weights_by_stage(manifest)
        assert math.isclose(sum(weights.values()), 1.0)
        assert weights["b"] == 0.0
        assert math.isclose(weights["a"], 0.5 / 0.75)
        assert math.isclose(weights["c"], 0.25 / 0.75)

    def test_mix_weights_without_overrides_falls_back_to_tokens(self) -> None:
        manifest = Manifest(
            name="tokens",
            shards=[
                ShardRecord(name="a", source="s3://a", license="MIT", sha256="0" * 64, tokens=300),
                ShardRecord(name="b", source="s3://b", license="MIT", sha256="1" * 64, tokens=100),
            ],
        )
        weights = mix_weights_by_stage(manifest)
        assert math.isclose(sum(weights.values()), 1.0)
        assert math.isclose(weights["a"], 0.75)
        assert math.isclose(weights["b"], 0.25)

    def test_cli_main_reports_manifest(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = tmp_path / "manifest.json"
        path.write_text(self._manifest().to_json(), encoding="utf-8")
        assert main([str(path), "--stage", "pretrain"]) == 0
        output = capsys.readouterr().out
        assert "test: 2 shards, 4000 tokens" in output
        assert "mix a: 1.0000" in output


# --------------------------------------------------------------------------- #
# Estimator
# --------------------------------------------------------------------------- #


class TestEstimator:
    def test_flops_per_token_has_body_and_attention_terms(self) -> None:
        config = tiny_config()
        flops = flops_per_token(config, sequence_length=128)
        assert flops["body"] > 0
        assert flops["attention"] > 0
        assert math.isclose(flops["total"], flops["body"] + flops["attention"])

    def test_train_estimate_is_self_consistent(self) -> None:
        config = tiny_config()
        estimate = estimate_training(
            config,
            tokens=1_000_000,
            sequence_length=128,
            global_batch_tokens=8192,
            micro_batch_tokens=4096,
            num_gpus=1,
        )
        expected_gpu_seconds = estimate.tokens / estimate.tokens_per_second_total
        assert math.isclose(estimate.gpu_hours * 3600, expected_gpu_seconds, rel_tol=1e-9)
        assert estimate.memory.total > 0
        assert estimate.storage["total_gib"] > 0

    def test_more_gpus_reduce_walltime(self) -> None:
        config = tiny_config()
        one = estimate_training(config, tokens=1_000_000, num_gpus=1)
        four = estimate_training(config, tokens=1_000_000, num_gpus=4)
        assert four.gpu_hours < one.gpu_hours
        assert math.isclose(four.walltime_hours, four.gpu_hours / 4, rel_tol=1e-9)

    def test_inference_estimate_reports_roofline(self) -> None:
        config = tiny_config()
        result = estimate_inference(config, context_length=1024)
        assert result["decode_roofline_tok_s"] > result["decode_estimated_tok_s"]
        assert result["kv_cache_gib"] > 0

    def test_speculative_speedup(self) -> None:
        assert math.isclose(speculative_speedup(0.0, 4), 1.0)
        assert math.isclose(speculative_speedup(1.0, 4), 4.0)
        assert 1.0 < speculative_speedup(0.5, 4) < 4.0

    def test_hardware_profiles(self) -> None:
        assert get_profile("mi210").supports_fp8 is False
        assert get_profile("mi210").supports_mxfp4 is False
        assert get_profile("MI210").vram_gib == 64.0


# --------------------------------------------------------------------------- #
# Schedules
# --------------------------------------------------------------------------- #


class TestSchedules:
    def test_warmup_then_decay(self) -> None:
        config = ScheduleConfig(peak_lr=1.0, warmup_steps=10, decay_steps=100)
        assert lr_at_step(0, config) == pytest.approx(0.1)
        assert lr_at_step(9, config) == pytest.approx(1.0)
        # The decay spans steps 10..110; the floor is reached at the last one.
        assert lr_at_step(60, config) == pytest.approx(0.55, rel=1e-2)
        assert lr_at_step(110, config) == pytest.approx(0.1, rel=1e-6)

    def test_constant_schedule(self) -> None:
        config = ScheduleConfig(name="constant", peak_lr=0.5, warmup_steps=2, decay_steps=10)
        assert lr_at_step(100, config) == pytest.approx(0.5)

    def test_wsd_schedule_has_plateau(self) -> None:
        config = ScheduleConfig(
            name="wsd", peak_lr=1.0, warmup_steps=5, stable_steps=10, decay_steps=10
        )
        assert lr_at_step(5, config) == pytest.approx(1.0)
        assert lr_at_step(14, config) == pytest.approx(1.0)
        # Plateau ends at step 15, decay ends at step 25.
        assert lr_at_step(25, config) == pytest.approx(0.1, rel=1e-6)

    def test_weight_decay_decays_at_the_end(self) -> None:
        config = ScheduleConfig(warmup_steps=0, stable_steps=0, decay_steps=100)
        assert weight_decay_at_step(0, config) == pytest.approx(0.1)
        assert weight_decay_at_step(100, config) == pytest.approx(0.0, abs=1e-9)


# --------------------------------------------------------------------------- #
# Hashing
# --------------------------------------------------------------------------- #


class TestHashing:
    def test_hash_json_is_order_independent(self) -> None:
        assert hash_json({"a": 1, "b": 2}) == hash_json({"b": 2, "a": 1})

    def test_hash_json_changes_with_content(self) -> None:
        assert hash_json({"a": 1}) != hash_json({"a": 2})


class TestActivationBytes:
    def test_full_checkpointing_scales_linearly_with_micro_batch(self) -> None:
        config = tiny_config()
        a = activation_bytes(
            config, micro_batch_tokens=8192, precision="bf16", checkpointing="full"
        )
        b = activation_bytes(
            config, micro_batch_tokens=16384, precision="bf16", checkpointing="full"
        )
        # Both the stored inputs and the transient single-block recompute are
        # linear in the micro-batch size; the earlier implementation
        # double-counted and produced an absurd ~1.4 TB estimate.
        assert b == pytest.approx(2 * a, rel=1e-9)
        assert a < 4 * 1024**3

    def test_none_checkpointing_matches_reference_estimate(self) -> None:
        config = tiny_config()
        value = activation_bytes(
            config, micro_batch_tokens=2048, precision="bf16", checkpointing="none"
        )
        expected = (
            config.num_hidden_layers
            * (
                2 * (config.q_dim + 2 * config.kv_dim + config.attn_out_dim)
                + 2 * 3 * config.intermediate_size
            )
            * 2048
        )
        assert value == pytest.approx(expected, rel=1e-9)

    def test_unknown_checkpointing_raises(self) -> None:
        config = tiny_config()
        with pytest.raises(ValueError):
            activation_bytes(
                config, micro_batch_tokens=1024, precision="bf16", checkpointing="shred"
            )
