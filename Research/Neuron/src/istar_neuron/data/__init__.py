"""Data pipeline: manifests, normalisation, deduplication, packing."""

from __future__ import annotations

from istar_neuron.data.manifest import (
    Manifest,
    ManifestError,
    ShardRecord,
    mix_weights_by_stage,
    read_manifest,
    write_manifest,
)
from istar_neuron.data.pipeline import (
    NearDeduper,
    count_packed_tokens,
    estimate_tokenized_bytes,
    lsh_bands,
    minhash_signature,
    normalize_text,
    pack_sequences,
    shard_documents,
    shingles,
    split_documents,
)

__all__ = [
    "Manifest",
    "ManifestError",
    "NearDeduper",
    "ShardRecord",
    "count_packed_tokens",
    "estimate_tokenized_bytes",
    "lsh_bands",
    "minhash_signature",
    "mix_weights_by_stage",
    "normalize_text",
    "pack_sequences",
    "read_manifest",
    "shard_documents",
    "shingles",
    "split_documents",
    "write_manifest",
]
