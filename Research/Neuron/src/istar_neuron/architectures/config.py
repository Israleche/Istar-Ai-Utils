"""Declarative model configuration for the Neuron family.

The configuration is a plain dataclass so that it can be validated, hashed and
serialised without PyTorch.  It carries everything the analytic parameter
counter, the resource estimator and the reference PyTorch model need, so that
all three agree by construction.

Architecture support
--------------------
``dense``
    Transformer decoder with grouped-query attention (or MHA when
    ``num_key_value_heads == num_attention_heads``).

``hybrid``
    Interleaves *linear attention* layers (a gated delta-rule scan with a
    constant-size recurrent state) and *full attention* layers.  The full
    attention layers keep a growing KV cache; the linear layers keep a fixed
    state, which is what makes long contexts cheap.

Both variants expose the same knobs (GQA ratio, gated attention output,
QK-Norm, tied embeddings, optional MTP heads) so that ablations are
one-field changes.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field, replace
from typing import Any, Literal

LayerType = Literal["full_attention", "linear_attention"]
Architecture = Literal["dense", "hybrid"]


class ConfigValidationError(ValueError):
    """Raised when a model configuration is internally inconsistent."""


@dataclass(frozen=True)
class ModelConfig:
    """A single Neuron model architecture.

    All sizes are expressed in elements (not bytes).  ``head_dim`` may differ
    from ``hidden_size // num_attention_heads``; several strong open models
    deliberately decouple them, so the field is explicit rather than derived.
    """

    name: str
    architecture: Architecture = "dense"
    family: str = "neuron"

    # Tokenisation
    vocab_size: int = 32768
    tie_word_embeddings: bool = True

    # Backbone
    num_hidden_layers: int = 16
    hidden_size: int = 768
    intermediate_size: int = 2048

    # Attention
    num_attention_heads: int = 12
    num_key_value_heads: int = 4
    head_dim: int = 64
    attn_output_gate: bool = False
    qk_norm: bool = True

    # Feed-forward / normalisation
    activation: Literal["silu", "gelu"] = "silu"
    norm_type: Literal["rmsnorm", "layernorm"] = "rmsnorm"
    rms_norm_eps: float = 1e-6
    use_bias: bool = False

    # Positions
    max_position_embeddings: int = 8192
    rope_theta: float = 10000.0
    rope_scaling: dict[str, Any] | None = None

    # Linear attention (hybrid only)
    layer_types: tuple[LayerType, ...] = ()
    linear_num_key_heads: int = 4
    linear_num_value_heads: int = 4
    linear_key_head_dim: int = 64
    linear_value_head_dim: int = 64
    linear_conv_kernel_dim: int = 4

    # Multi-token prediction heads (used both for training loss and for
    # self-speculative decoding at inference time)
    mtp_num_hidden_layers: int = 0
    mtp_use_dedicated_embeddings: bool = False

    # Free-form provenance / notes (never interpreted by the code)
    notes: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    # ------------------------------------------------------------------ #
    # Derived quantities
    # ------------------------------------------------------------------ #
    @property
    def q_dim(self) -> int:
        """Width of the query projection output."""
        return self.num_attention_heads * self.head_dim

    @property
    def kv_dim(self) -> int:
        """Width of the key and value projections output."""
        return self.num_key_value_heads * self.head_dim

    @property
    def attn_out_dim(self) -> int:
        """Width of the attention output projection input (the query width)."""
        return self.q_dim

    @property
    def q_proj_dim(self) -> int:
        """Width of the query projection output.

        With ``attn_output_gate`` the query projection emits the queries and
        the gate side by side (the gate is applied to the attention output
        before the output projection), following the Qwen3-Next layout.
        """
        return self.q_dim * (2 if self.attn_output_gate else 1)

    @property
    def linear_key_dim(self) -> int:
        return self.linear_num_key_heads * self.linear_key_head_dim

    @property
    def linear_value_dim(self) -> int:
        return self.linear_num_value_heads * self.linear_value_head_dim

    @property
    def gqa_group_size(self) -> int:
        if self.num_attention_heads % self.num_key_value_heads != 0:
            raise ConfigValidationError(
                "num_attention_heads must be divisible by num_key_value_heads "
                f"({self.num_attention_heads} vs {self.num_key_value_heads})"
            )
        return self.num_attention_heads // self.num_key_value_heads

    @property
    def n_full_attention_layers(self) -> int:
        return sum(1 for layer in self.resolved_layer_types if layer == "full_attention")

    @property
    def n_linear_attention_layers(self) -> int:
        return sum(1 for layer in self.resolved_layer_types if layer == "linear_attention")

    @property
    def resolved_layer_types(self) -> tuple[LayerType, ...]:
        """The effective per-layer attention schedule.

        For a dense model every layer is a full-attention layer.  For a hybrid
        model the explicit ``layer_types`` tuple is used when provided; other-
        wise a regular pattern of ``linear_attention_interval`` full-attention
        layers is generated (the "3 linear + 1 full" recipe used by the
        Qwen3-Next / Qwen3.5 family).
        """
        if self.architecture == "dense":
            return tuple("full_attention" for _ in range(self.num_hidden_layers))
        if self.layer_types:
            if len(self.layer_types) != self.num_hidden_layers:
                raise ConfigValidationError(
                    "layer_types must have one entry per hidden layer "
                    f"({len(self.layer_types)} != {self.num_hidden_layers})"
                )
            return self.layer_types
        interval = int(self.metadata.get("linear_attention_interval", 3))
        if interval < 1:
            raise ConfigValidationError("linear_attention_interval must be >= 1")
        pattern: list[LayerType] = []
        for index in range(self.num_hidden_layers):
            pattern.append("full_attention" if (index + 1) % interval == 0 else "linear_attention")
        return tuple(pattern)

    # ------------------------------------------------------------------ #
    # Validation
    # ------------------------------------------------------------------ #
    def validate(self) -> "ModelConfig":
        """Validate internal consistency; returns ``self`` for chaining."""
        if self.architecture not in ("dense", "hybrid"):
            raise ConfigValidationError(f"unknown architecture {self.architecture!r}")
        if self.num_hidden_layers < 1:
            raise ConfigValidationError("num_hidden_layers must be >= 1")
        if self.hidden_size < 1:
            raise ConfigValidationError("hidden_size must be >= 1")
        if self.vocab_size < 8:
            raise ConfigValidationError("vocab_size must be >= 8")
        if self.num_attention_heads < 1 or self.num_key_value_heads < 1:
            raise ConfigValidationError("attention head counts must be >= 1")
        self.gqa_group_size  # raises when GQA is not divisible
        if self.head_dim < 1:
            raise ConfigValidationError("head_dim must be >= 1")
        if self.intermediate_size < 1:
            raise ConfigValidationError("intermediate_size must be >= 1")
        if self.activation not in ("silu", "gelu"):
            raise ConfigValidationError(f"unknown activation {self.activation!r}")
        if self.norm_type not in ("rmsnorm", "layernorm"):
            raise ConfigValidationError(f"unknown norm_type {self.norm_type!r}")
        if self.max_position_embeddings < 1:
            raise ConfigValidationError("max_position_embeddings must be >= 1")
        if self.mtp_num_hidden_layers < 0:
            raise ConfigValidationError("mtp_num_hidden_layers must be >= 0")
        if self.mtp_num_hidden_layers > 0 and self.architecture == "dense":
            # MTP on a dense backbone is legal, but it needs a dedicated
            # embedding head to be usable; we allow it and simply account for
            # the extra parameters in the counter.
            pass
        if self.architecture == "hybrid":
            if self.linear_num_key_heads < 1 or self.linear_num_value_heads < 1:
                raise ConfigValidationError("linear attention head counts must be >= 1")
            if self.linear_conv_kernel_dim < 1:
                raise ConfigValidationError("linear_conv_kernel_dim must be >= 1")
        return self

    # ------------------------------------------------------------------ #
    # Serialisation
    # ------------------------------------------------------------------ #
    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["layer_types"] = list(self.layer_types)
        return payload

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)

    def replace(self, **changes: Any) -> "ModelConfig":
        """Return a validated copy with ``changes`` applied."""
        return replace(self, **changes).validate()

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "ModelConfig":
        known = {field_name for field_name in cls.__dataclass_fields__}
        unknown = set(payload) - known
        if unknown:
            raise ConfigValidationError(f"unknown model configuration keys: {sorted(unknown)}")
        if "layer_types" in payload and payload["layer_types"] is not None:
            payload = dict(payload)
            payload["layer_types"] = tuple(payload["layer_types"])
        return cls(**payload).validate()


def full_attention_interval_config(**overrides: Any) -> ModelConfig:
    """Helper that forces the dense architecture."""
    overrides.setdefault("architecture", "dense")
    overrides.setdefault("layer_types", ())
    return ModelConfig(**overrides).validate()
