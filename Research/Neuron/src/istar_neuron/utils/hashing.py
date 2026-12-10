"""Content hashing helpers used for data lineage and run reproducibility.

Everything here is standard-library only: the same SHA-256 digests must be
produced by the laptop that prepares a dataset and by the cluster node that
consumes it.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

_CHUNK = 1 << 20  # 1 MiB


def hash_bytes(payload: bytes) -> str:
    """Return the hex SHA-256 digest of ``payload``."""
    return hashlib.sha256(payload).hexdigest()


def hash_file(path: str | Path) -> str:
    """Return the hex SHA-256 digest of a file, read in 1 MiB chunks."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        while True:
            chunk = handle.read(_CHUNK)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def hash_json(payload: Any) -> str:
    """Return a stable SHA-256 digest of a JSON-serialisable object.

    The canonical form uses sorted keys and compact separators so that two
    semantically identical configs always hash identically regardless of key
    insertion order.
    """
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hash_bytes(canonical.encode("utf-8"))


def short_hash(payload: Any, length: int = 12) -> str:
    """Return a short, human-readable digest used for experiment identifiers."""
    if isinstance(payload, (str, bytes)):
        raw = payload.encode("utf-8") if isinstance(payload, str) else payload
        return hash_bytes(raw)[:length]
    return hash_json(payload)[:length]
