"""Inference models (roofline, speculative decoding)."""

from __future__ import annotations

from istar_neuron.inference.roofline import DecodeBudget, decode_cost_table

__all__ = ["DecodeBudget", "decode_cost_table"]
