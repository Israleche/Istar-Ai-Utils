"""Byte-level tokenizer used for smoke tests and offline validation.

This is deliberately *not* the production tokenizer: byte-level tokenisation
costs one token per byte, which is roughly 3-4x more tokens than a trained
BPE for English and makes perplexity numbers incomparable with published
results.  It exists so that the trainer, the packing logic and the
check-pointing code can be exercised end to end with zero downloads and zero
third-party dependencies.

The production tokenizer decision is documented in
``docs/neuron/12-datasets.md`` and ``research/notes/04-datasets.md``.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path


@dataclass
class ByteTokenizer:
    """A reversible byte-level tokenizer (256 symbols + special tokens)."""

    vocab_size: int = 256
    bos_token_id: int = 256
    eos_token_id: int = 257
    pad_token_id: int = 258

    def encode(self, text: str, *, add_eos: bool = False) -> list[int]:
        tokens = [byte for byte in text.encode("utf-8")]
        if add_eos:
            tokens.append(self.eos_token_id)
        return tokens

    def decode(self, tokens: list[int]) -> str:
        payload = bytes(token for token in tokens if token < 256)
        return payload.decode("utf-8", errors="replace")

    def save(self, path: str | Path) -> Path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "type": "byte",
            "vocab_size": self.vocab_size,
            "bos_token_id": self.bos_token_id,
            "eos_token_id": self.eos_token_id,
            "pad_token_id": self.pad_token_id,
        }
        target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return target

    @classmethod
    def load(cls, path: str | Path) -> "ByteTokenizer":
        payload = json.loads(Path(path).read_text(encoding="utf-8"))
        if payload.get("type") != "byte":
            raise ValueError(f"not a byte tokenizer: {path}")
        return cls(
            vocab_size=payload["vocab_size"],
            bos_token_id=payload["bos_token_id"],
            eos_token_id=payload["eos_token_id"],
            pad_token_id=payload["pad_token_id"],
        )
