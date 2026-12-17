"""Dataset manifests and provenance.

A manifest is the single source of truth about what went into a training run.
It records, for every shard, the upstream source, its licence, its integrity
digest and the number of tokens it contributed, so that a run can be audited
without re-downloading anything.

Schema (version 1)::

    {
      "version": 1,
      "name": "neuron-nano-v1",
      "created_utc": "2026-11-11T00:00:00Z",
      "tokenizer": {"name": "neuron-bpe-32k", "sha256": "..."},
      "splits": {"train": 0.99, "validation": 0.005, "test": 0.005},
      "shards": [
        {
          "name": "fineweb-edu-sample-0000",
          "source": "huggingface://HuggingFaceFW/fineweb-edu",
          "license": "ODC-By-1.0",
          "sha256": "...",
          "bytes": 12345678,
          "documents": 1000,
          "tokens": 1234567,
          "language": "en",
          "stage": "pretrain",
          "mix_weight": 0.4
        }
      ]
    }
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterable

from istar_neuron.utils.hashing import hash_json

MANIFEST_VERSION = 1

REQUIRED_SHARD_FIELDS = (
    "name",
    "source",
    "license",
    "sha256",
    "tokens",
)

KNOWN_LICENSE_CLASSES = {
    "permissive": {"Apache-2.0", "MIT", "BSD-3-Clause", "BSD-2-Clause", "CC0-1.0", "ODC-By-1.0"},
    "open_weights_with_restrictions": {
        "Llama-3.x-Community",
        "gemma-terms-of-use",
        "Phi-license",
        "OpenRAIL-M",
    },
    "custom_review_required": set(),
}


class ManifestError(ValueError):
    """Raised when a manifest is malformed or violates a consistency rule."""


@dataclass
class ShardRecord:
    """One shard inside a manifest."""

    name: str
    source: str
    license: str
    sha256: str
    tokens: int
    bytes: int = 0
    documents: int = 0
    language: str = "und"
    stage: str = "pretrain"
    mix_weight: float = 0.0
    redistributable: bool = True
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "ShardRecord":
        missing = [key for key in REQUIRED_SHARD_FIELDS if key not in payload]
        if missing:
            raise ManifestError(f"shard is missing required fields: {missing}")
        known = set(cls.__dataclass_fields__)
        unknown = set(payload) - known
        if unknown:
            raise ManifestError(f"unknown shard fields: {sorted(unknown)}")
        return cls(**payload)


@dataclass
class Manifest:
    """A dataset manifest."""

    name: str
    shards: list[ShardRecord] = field(default_factory=list)
    version: int = MANIFEST_VERSION
    created_utc: str = ""
    tokenizer_name: str = ""
    tokenizer_sha256: str = ""
    splits: dict[str, float] = field(
        default_factory=lambda: {"train": 0.99, "validation": 0.005, "test": 0.005}
    )
    notes: str = ""

    # -- validation -------------------------------------------------------- #
    def validate(self) -> "Manifest":
        if self.version != MANIFEST_VERSION:
            raise ManifestError(
                f"unsupported manifest version {self.version} (expected {MANIFEST_VERSION})"
            )
        if not self.name:
            raise ManifestError("manifest must have a name")
        if not self.shards:
            raise ManifestError("manifest must contain at least one shard")
        seen: set[str] = set()
        for shard in self.shards:
            if shard.name in seen:
                raise ManifestError(f"duplicate shard name: {shard.name}")
            seen.add(shard.name)
            if shard.tokens < 0:
                raise ManifestError(f"shard {shard.name} has a negative token count")
            if len(shard.sha256) != 64:
                raise ManifestError(f"shard {shard.name} sha256 must be a 64-character hex digest")
            if not shard.license:
                raise ManifestError(f"shard {shard.name} must declare a license")
        total = sum(split for split in self.splits.values())
        if abs(total - 1.0) > 1e-6:
            raise ManifestError(f"split weights must sum to 1.0, got {total}")
        return self

    # -- serialisation ----------------------------------------------------- #
    def to_dict(self) -> dict[str, Any]:
        return {
            "version": self.version,
            "name": self.name,
            "created_utc": self.created_utc,
            "tokenizer": {"name": self.tokenizer_name, "sha256": self.tokenizer_sha256},
            "splits": self.splits,
            "notes": self.notes,
            "shards": [shard.to_dict() for shard in self.shards],
        }

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, sort_keys=True)

    def content_hash(self) -> str:
        """Hash of the manifest content, used to bind a run to its data."""
        payload = self.to_dict()
        payload.pop("created_utc", None)
        return hash_json(payload)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Manifest":
        if "version" not in payload:
            raise ManifestError("manifest is missing 'version'")
        tokenizer = payload.get("tokenizer", {}) or {}
        return cls(
            name=payload.get("name", ""),
            version=int(payload["version"]),
            created_utc=payload.get("created_utc", ""),
            tokenizer_name=tokenizer.get("name", ""),
            tokenizer_sha256=tokenizer.get("sha256", ""),
            splits=payload.get("splits", {"train": 0.99, "validation": 0.005, "test": 0.005}),
            notes=payload.get("notes", ""),
            shards=[ShardRecord.from_dict(shard) for shard in payload.get("shards", [])],
        )

    # -- accounting -------------------------------------------------------- #
    @property
    def total_tokens(self) -> int:
        return sum(shard.tokens for shard in self.shards)

    def tokens_by_stage(self) -> dict[str, int]:
        totals: dict[str, int] = {}
        for shard in self.shards:
            totals[shard.stage] = totals.get(shard.stage, 0) + shard.tokens
        return totals

    def licenses(self) -> list[str]:
        return sorted({shard.license for shard in self.shards})

    def non_redistributable(self) -> list[str]:
        return sorted(shard.name for shard in self.shards if not shard.redistributable)


def write_manifest(manifest: Manifest, path: str | Path) -> Path:
    """Validate and write a manifest as JSON."""
    manifest.validate()
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(manifest.to_json(), encoding="utf-8")
    return target


def read_manifest(path: str | Path) -> Manifest:
    """Read and validate a manifest from JSON."""
    source = Path(path)
    if not source.is_file():
        raise ManifestError(f"manifest not found: {source}")
    payload = json.loads(source.read_text(encoding="utf-8"))
    return Manifest.from_dict(payload).validate()


def mix_weights_by_stage(manifest: Manifest, stage: str = "pretrain") -> dict[str, float]:
    """Normalised mixing weights for one stage.

    The weights are proportional to the token count of each shard and are
    renormalised to sum to one, which is the simplest defensible mixing
    policy: proportional-to-availability with an explicit per-shard override
    through ``mix_weight`` when a shard must be up- or down-sampled.
    """
    shards = [shard for shard in manifest.shards if shard.stage == stage]
    if not shards:
        raise ManifestError(f"no shards for stage {stage!r}")
    weight_total = sum(max(shard.mix_weight, 0.0) for shard in shards)
    weights: dict[str, float] = {}
    if weight_total > 0:
        # Explicit overrides win; shards without a positive override get 0 so
        # that the weights still sum to one (they are mixed out of the stage).
        for shard in shards:
            weights[shard.name] = max(shard.mix_weight, 0.0) / weight_total
        return weights
    token_total = float(sum(shard.tokens for shard in shards))
    if token_total <= 0:
        raise ManifestError("cannot derive mix weights: all shards are empty")
    for shard in shards:
        weights[shard.name] = shard.tokens / token_total
    return weights


def iter_shards(manifest: Manifest, stage: str | None = None) -> Iterable[ShardRecord]:
    """Iterate over the shards of a manifest, optionally filtered by stage."""
    for shard in manifest.shards:
        if stage is None or shard.stage == stage:
            yield shard


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate a dataset manifest and report its accounting."
    )
    parser.add_argument("manifest", help="path to the manifest JSON file")
    parser.add_argument(
        "--stage",
        default="",
        help="also print the normalised mixing weights for this stage (e.g. pretrain)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    manifest = read_manifest(args.manifest)
    print(f"{manifest.name}: {len(manifest.shards)} shards, {manifest.total_tokens} tokens")
    for stage, tokens in sorted(manifest.tokens_by_stage().items()):
        print(f"  {stage}: {tokens} tokens")
    if args.stage:
        for name, weight in sorted(mix_weights_by_stage(manifest, args.stage).items()):
            print(f"  mix {name}: {weight:.4f}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
