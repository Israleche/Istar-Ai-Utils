"""Model architectures: declarative configuration and analytic accounting.

The PyTorch reference implementation lives in :mod:`istar_neuron.architectures.torch_model`
and is imported lazily so that the pure-python core keeps working without
PyTorch installed.
"""

from __future__ import annotations

from istar_neuron.architectures.config import (
    Architecture,
    ConfigValidationError,
    LayerType,
    ModelConfig,
)
from istar_neuron.architectures.counting import (
    ParamBreakdown,
    count_parameters,
    count_parameters_total,
    non_embedding_parameters,
)

__all__ = [
    "Architecture",
    "ConfigValidationError",
    "LayerType",
    "ModelConfig",
    "ParamBreakdown",
    "count_parameters",
    "count_parameters_total",
    "non_embedding_parameters",
]
