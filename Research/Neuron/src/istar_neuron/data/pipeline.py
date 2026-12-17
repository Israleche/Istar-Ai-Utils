"""Text normalisation, deduplication and packing primitives.

All of these are pure standard library so that the data pipeline can be
tested on a laptop and audited before a single byte is downloaded.

Deduplication parameters follow the published defaults of the web-crawl
pipelines (RefinedWeb / FineWeb / DataComp-LM): 13-gram shingles, 64
permutations, LSH banding with 13 bands of 5 rows, and a Jaccard threshold of
0.8 for the "too similar" decision.
"""

from __future__ import annotations

import hashlib
import re
import unicodedata
from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass

# --------------------------------------------------------------------------- #
# Normalisation
# --------------------------------------------------------------------------- #

_WHITESPACE = re.compile(r"[ \t\r\f\v]+")
_BLANK_LINES = re.compile(r"\n{3,}")
_CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def normalize_text(text: str, *, form: str = "NFKC") -> str:
    """Normalise unicode, whitespace and control characters.

    The transformation is intentionally conservative: it removes artefacts that
    break tokenizers or line-oriented processing but does **not** lowercase,
    strip accents or otherwise alter the linguistic content.
    """
    text = unicodedata.normalize(form, text)
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = _CONTROL.sub(" ", text)
    text = _WHITESPACE.sub(" ", text)
    text = "\n".join(line.strip() for line in text.split("\n"))
    text = _BLANK_LINES.sub("\n\n", text)
    return text.strip()


# --------------------------------------------------------------------------- #
# Exact and near deduplication
# --------------------------------------------------------------------------- #


def exact_dedup_key(text: str) -> str:
    """SHA-256 of the normalised text, used for exact-duplicate removal."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def shingles(text: str, size: int = 13) -> list[str]:
    """Return the set of character n-grams ("shingles") of ``text``.

    Character shingles (rather than word shingles) are used because they are
    robust to whitespace and punctuation perturbations, which is the dominant
    form of near-duplication in web crawls.
    """
    if size < 1:
        raise ValueError("shingle size must be >= 1")
    if len(text) < size:
        return [text] if text else []
    return {text[index : index + size] for index in range(len(text) - size + 1)}


def minhash_signature(text: str, *, num_perm: int = 65, shingle_size: int = 13) -> tuple[int, ...]:
    """Compute a MinHash signature of ``text``.

    A deterministic hash family is used (SHA-256 with per-permutation
    salts) so that the signature is reproducible across machines and runs,
    which a random-seeded permutation family would not be.
    """
    if num_perm < 1:
        raise ValueError("num_perm must be >= 1")
    values = shingles(text, shingle_size)
    if not values:
        return tuple([0] * num_perm)
    signature: list[int] = []
    for permutation in range(num_perm):
        salt = permutation.to_bytes(4, "little")
        best = None
        for shingle in values:
            digest = hashlib.sha256(salt + shingle.encode("utf-8")).digest()
            candidate = int.from_bytes(digest[:8], "little")
            if best is None or candidate < best:
                best = candidate
        signature.append(best if best is not None else 0)
    return tuple(signature)


def lsh_bands(
    signature: Sequence[int], *, num_bands: int = 13, rows_per_band: int = 5
) -> list[str]:
    """Split a MinHash signature into LSH band keys."""
    if num_bands * rows_per_band > len(signature):
        raise ValueError(
            f"signature of {len(signature)} values cannot be split into "
            f"{num_bands} bands of {rows_per_band} rows"
        )
    bands: list[str] = []
    for band in range(num_bands):
        chunk = signature[band * rows_per_band : (band + 1) * rows_per_band]
        digest = hashlib.sha256(
            band.to_bytes(2, "little") + b"".join(value.to_bytes(8, "little") for value in chunk)
        ).hexdigest()
        bands.append(digest)
    return bands


def estimate_jaccard(signature_a: Sequence[int], signature_b: Sequence[int]) -> float:
    """Estimate the Jaccard similarity of two documents from their signatures."""
    if len(signature_a) != len(signature_b):
        raise ValueError("signatures must have the same length")
    if not signature_a:
        return 1.0
    matches = sum(1 for a, b in zip(signature_a, signature_b) if a == b)
    return matches / len(signature_a)


@dataclass
class DeduplicationReport:
    """Outcome of a deduplication pass."""

    seen_exact: int = 0
    seen_near: int = 0
    kept: int = 0
    candidates_compared: int = 0

    @property
    def total_seen(self) -> int:
        return self.seen_exact + self.seen_near


class NearDeduper:
    """Streaming near-duplicate filter based on MinHash + LSH banding.

    The implementation keeps the band keys of every document it has already
    accepted.  A new document is considered a near-duplicate when it shares a
    band key with a previous document *and* the estimated Jaccard similarity
    is at least ``threshold``.
    """

    def __init__(
        self,
        *,
        num_perm: int = 65,
        num_bands: int = 13,
        rows_per_band: int = 5,
        shingle_size: int = 13,
        threshold: float = 0.8,
    ) -> None:
        self.num_perm = num_perm
        self.num_bands = num_bands
        self.rows_per_band = rows_per_band
        self.shingle_size = shingle_size
        self.threshold = threshold
        self._band_index: dict[str, list[tuple[int, ...]]] = {}
        self._report = DeduplicationReport()

    @property
    def report(self) -> DeduplicationReport:
        return self._report

    def is_duplicate(self, text: str) -> bool:
        """Return true when ``text`` is an exact or near duplicate."""
        signature = minhash_signature(text, num_perm=self.num_perm, shingle_size=self.shingle_size)
        bands = lsh_bands(signature, num_bands=self.num_bands, rows_per_band=self.rows_per_band)
        candidates: dict[int, tuple[int, ...]] = {}
        for band in bands:
            for candidate in self._band_index.get(band, []):
                candidates[candidate[0]] = candidate
        for index, candidate in candidates.items():
            self._report.candidates_compared += 1
            if estimate_jaccard(signature, candidate) >= self.threshold:
                self._report.seen_near += 1
                return True
        for band in bands:
            self._band_index.setdefault(band, []).append(signature)
        self._report.kept += 1
        return False


# --------------------------------------------------------------------------- #
# Packing
# --------------------------------------------------------------------------- #


def pack_sequences(
    token_streams: Iterable[Sequence[int]],
    *,
    sequence_length: int,
    eos_token_id: int,
    drop_last: bool = True,
) -> Iterator[list[int]]:
    """Pack token streams into fixed-length training sequences.

    Each document is terminated with ``eos_token_id`` so that the model can
    learn document boundaries.  Sequences are contiguous: no padding is
    emitted, which is the standard choice for decoder-only pretraining.
    """
    if sequence_length < 1:
        raise ValueError("sequence_length must be >= 1")
    buffer: list[int] = []
    for stream in token_streams:
        if not stream:
            continue
        buffer.extend(stream)
        buffer.append(eos_token_id)
        while len(buffer) >= sequence_length:
            yield buffer[:sequence_length]
            buffer = buffer[sequence_length:]
    if buffer and not drop_last:
        yield buffer + [eos_token_id] * (sequence_length - len(buffer))


def count_packed_tokens(token_streams: Iterable[Sequence[int]], *, eos_token_id: int) -> int:
    """Count the tokens that :func:`pack_sequences` would consume."""
    total = 0
    for stream in token_streams:
        if stream:
            total += len(stream) + 1
    return total


# --------------------------------------------------------------------------- #
# Splitting and sharding
# --------------------------------------------------------------------------- #


def split_documents(
    documents: Sequence[str], *, train: float = 0.99, validation: float = 0.005, test: float = 0.005
) -> dict[str, list[str]]:
    """Split documents into train/validation/test deterministically.

    The split is *hash based* rather than positional so that adding new
    documents to the corpus does not reshuffle the existing splits.
    """
    total = train + validation + test
    if abs(total - 1.0) > 1e-6:
        raise ValueError(f"split weights must sum to 1.0, got {total}")
    buckets: dict[str, list[str]] = {"train": [], "validation": [], "test": []}
    for document in documents:
        digest = hashlib.sha256(document.encode("utf-8")).digest()
        position = int.from_bytes(digest[:8], "little") / 2**64
        if position < train:
            buckets["train"].append(document)
        elif position < train + validation:
            buckets["validation"].append(document)
        else:
            buckets["test"].append(document)
    return buckets


def shard_documents(documents: Sequence[str], *, num_shards: int, shard_index: int) -> list[str]:
    """Return the documents that belong to ``shard_index`` of ``num_shards``.

    The assignment is hash based, so the same document always lands in the
    same shard regardless of the order in which documents are processed.
    """
    if num_shards < 1:
        raise ValueError("num_shards must be >= 1")
    if not 0 <= shard_index < num_shards:
        raise ValueError("shard_index out of range")
    selected: list[str] = []
    for document in documents:
        digest = hashlib.sha256(document.encode("utf-8")).digest()
        bucket = int.from_bytes(digest[:4], "little") % num_shards
        if bucket == shard_index:
            selected.append(document)
    return selected


def estimate_tokenized_bytes(
    documents: Iterable[str], *, tokens_per_word: float = 1.4, bytes_per_token: int = 2
) -> int:
    """Estimate the size of a tokenised corpus.

    ``tokens_per_word`` is the ratio between BPE tokens and whitespace words.
    English web text with a byte-level BPE tokenizer sits around 1.3-1.5;
    Spanish runs higher (1.6-1.9) because of accented characters and
    punctuation.
    """
    words = 0
    for document in documents:
        words += len(document.split())
    tokens = int(words * tokens_per_word)
    return tokens * bytes_per_token
