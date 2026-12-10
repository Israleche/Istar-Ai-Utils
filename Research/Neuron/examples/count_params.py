#!/usr/bin/env python3
"""Count the parameters of a Neuron architecture exactly as the code does.

Usage:
    PYTHONPATH=src python examples/count_params.py configs/models/neuron-nano.yaml
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from istar_neuron.architectures.config import ModelConfig
from istar_neuron.architectures.counting import count_parameters, non_embedding_parameters
from istar_neuron.utils.config_io import load_config


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    path = Path(argv[1])
    raw = load_config(path)
    model_section = raw.get("model", raw) if isinstance(raw, dict) else raw
    if isinstance(model_section, dict) and isinstance(model_section.get("params"), dict):
        merged = {k: v for k, v in model_section.items() if k != "params"}
        merged.update(model_section["params"])
        model_section = merged
    config = ModelConfig.from_dict(model_section)
    count = count_parameters(config)
    print(
        json.dumps(
            {
                "config": str(path),
                "model": config.name,
                "total": count.total,
                "embedding": count.embedding,
                "lm_head": count.lm_head,
                "attention": count.attention,
                "mlp": count.mlp,
                "norms": count.norms,
                "linear_attention": count.linear_attention,
                "mtp": count.mtp,
                "non_embedding": non_embedding_parameters(config),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
