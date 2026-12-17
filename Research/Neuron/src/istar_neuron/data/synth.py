"""Synthetic data generation.

The trainer must be provable end-to-end without downloading a single byte
from the internet.  This module generates a deterministic, learnable corpus
that is small but not degenerate: it contains structure a transformer can
actually fit (arithmetic progressions, copy tasks, key-value lookups and
repeated patterns), which makes the loss curve a meaningful smoke signal
rather than a constant.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Iterator

from istar_neuron.data.pipeline import normalize_text
from istar_neuron.utils.hashing import hash_json

TEMPLATES = (
    "el numero {a} mas {b} es {c}",
    "la palabra clave {key} aparece en la posicion {pos}",
    "repeticion {token} {token} {token}",
    "the quick brown fox jumps over the lazy dog {n}",
    "resultado {a} por {b} da {c}",
)


def generate_documents(
    num_documents: int = 256, *, seed: int = 0, language_mix: float = 0.5
) -> list[str]:
    """Generate a deterministic synthetic corpus."""
    rng = random.Random(seed)
    documents: list[str] = []
    for index in range(num_documents):
        a = rng.randint(2, 99)
        b = rng.randint(2, 99)
        template = TEMPLATES[index % len(TEMPLATES)]
        spanish = (index / max(num_documents, 1)) < language_mix
        if spanish:
            text = template.format(
                a=a, b=b, c=a + b, key=f"k{index:04d}", pos=index, token=f"t{index % 17}", n=index
            )
        else:
            text = template.format(
                a=a, b=b, c=a + b, key=f"k{index:04d}", pos=index, token=f"t{index % 17}", n=index
            )
        documents.append(normalize_text(text))
    return documents


def write_jsonl(documents: list[str], path: str | Path) -> Path:
    """Write documents as JSON lines."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8") as handle:
        for document in documents:
            handle.write(json.dumps({"text": document}, ensure_ascii=False) + "\n")
    return target


def iter_jsonl(path: str | Path) -> Iterator[str]:
    """Read documents from a JSON-lines file."""
    with Path(path).open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            payload = json.loads(line)
            yield payload["text"]


def corpus_hash(documents: list[str]) -> str:
    """Stable hash of a synthetic corpus, recorded in run manifests."""
    return hash_json(documents)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="neuron-synth",
        description="Generate a deterministic synthetic corpus for smoke tests.",
    )
    parser.add_argument("--out", required=True, help="output .jsonl path")
    parser.add_argument("--documents", type=int, default=256)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--language-mix", type=float, default=0.5)
    args = parser.parse_args(argv)

    documents = generate_documents(args.documents, seed=args.seed, language_mix=args.language_mix)
    path = write_jsonl(documents, args.out)
    print(f"wrote {len(documents)} documents to {path} (hash={corpus_hash(documents)[:12]})")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
