"""Offline corpus preparation: normalise, deduplicate, tokenise, pack, shard.

This is the CPU-side stage that runs on ACARUS CPU nodes
(``scripts/cluster/slurm/tokenize_cpu.sh``).  It deliberately depends only on
the standard library so that it runs on a login node or a bare compute node
without a virtual environment.

Design notes
------------
* Tokenisation defaults to **byte level** (one id per UTF-8 byte, ids 0..255).
  That is lossless, needs no vocabulary file, and is enough to exercise the
  whole pipeline with tiny samples.  A real vocabulary (32K for Nano) is
  produced by the BPE trainer defined in ``configs/tokenization`` and plugged in
  with ``--tokenizer hf --tokenizer-path <dir>``.
* Near-duplicate removal uses the MinHash/LSH implementation in
  ``istar_neuron.data.pipeline`` (65 permutations, 13x5 bands), the same
  configuration used by RefinedWeb/FineWeb.
* Shards are raw little-endian ``uint16`` when the vocabulary fits in 65535
  (it does: 32768) and ``uint32`` otherwise, so the trainer can ``mmap`` them
  directly from Lustre or from ``/dev/shm``.

Usage
-----
    python -m istar_neuron.data.prepare \
        --manifest data/manifests/sources.json \
        --input-dir data/raw \
        --output-dir /lustre/p079/neuron/data/tokenized \
        --workers 16 --limit 1000
"""

from __future__ import annotations

import argparse
import array
import hashlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Iterator

from istar_neuron.data.pipeline import NearDeduper, normalize_text
from istar_neuron.utils.logging import get_logger, setup_logging

LOGGER = get_logger(__name__)

DEFAULT_EOS_ID = 0
PACK_SEPARATOR = "\n<|endoftext|>\n"


@dataclass
class PrepareReport:
    """Machine-readable summary written next to the shards."""

    input_files: int = 0
    documents_seen: int = 0
    documents_kept: int = 0
    duplicates_removed: int = 0
    tokens_total: int = 0
    train_tokens: int = 0
    val_tokens: int = 0
    tokenizer: str = "bytes"
    dtype: str = "uint16"
    shards: list[dict[str, Any]] = field(default_factory=list)
    licenses: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "input_files": self.input_files,
            "documents_seen": self.documents_seen,
            "documents_kept": self.documents_kept,
            "duplicates_removed": self.duplicates_removed,
            "tokens_total": self.tokens_total,
            "train_tokens": self.train_tokens,
            "val_tokens": self.val_tokens,
            "tokenizer": self.tokenizer,
            "dtype": self.dtype,
            "shards": self.shards,
            "licenses": self.licenses,
            "notes": self.notes,
        }


class ByteLevelEncoder:
    """Lossless byte tokeniser, ids 0..255."""

    name = "bytes"
    vocab_size = 256

    def encode(self, text: str) -> list[int]:
        return list(text.encode("utf-8", errors="replace"))

    def save(self, directory: Path) -> None:
        (directory / "tokenizer.json").write_text(
            json.dumps({"type": "bytes", "vocab_size": 256}, indent=2),
            encoding="utf-8",
        )


class HFTokenizerEncoder:
    """Adapter around ``tokenizers``/``transformers`` when a vocab exists."""

    def __init__(self, path: str) -> None:
        from tokenizers import Tokenizer  # type: ignore[import-not-found]

        self._tok = Tokenizer.from_file(str(Path(path) / "tokenizer.json"))
        self.name = f"hf:{path}"
        self.vocab_size = self._tok.get_vocab_size()

    def encode(self, text: str) -> list[int]:
        return list(self._tok.encode(text).ids)

    def save(self, directory: Path) -> None:
        # The vocabulary is an input artefact; copy the manifest only.
        directory.joinpath("tokenizer-source.txt").write_text(self.name, encoding="utf-8")


def load_encoder(kind: str, path: str | None) -> ByteLevelEncoder | HFTokenizerEncoder:
    if kind == "bytes":
        return ByteLevelEncoder()
    if kind == "hf":
        if not path:
            raise SystemExit("--tokenizer hf requires --tokenizer-path")
        return HFTokenizerEncoder(path)
    raise SystemExit(f"unknown tokenizer kind: {kind!r} (expected 'bytes' or 'hf')")


def _iter_inputs(input_dir: Path, limit: int) -> Iterator[Path]:
    files = sorted(p for p in input_dir.rglob("*.jsonl") if p.is_file())
    if not files:
        raise SystemExit(f"no *.jsonl files found under {input_dir}")
    return iter(files)


def _iter_documents(path: Path, limit: int) -> Iterator[str]:
    """Yield documents from a JSONL file with ``text``/``content`` fields."""
    produced = 0
    with path.open("r", encoding="utf-8", errors="replace") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                payload = json.loads(line)
            except json.JSONDecodeError:
                continue
            text = payload.get("text") or payload.get("content") or ""
            if not text:
                continue
            yield text
            produced += 1
            if limit and produced >= limit:
                return


def _tokenize_chunk(args: tuple[str, list[str], str, str | None]) -> list[int]:
    """Worker: normalise and encode a batch of documents, joining with EOS."""
    encoder_kind, documents, _eos, _path = args
    encoder = load_encoder(encoder_kind, _path)
    stream: list[int] = []
    for document in documents:
        stream.extend(encoder.encode(normalize_text(document)))
        stream.append(DEFAULT_EOS_ID)
    return stream


def _write_shard(path: Path, tokens: list[int], *, use_uint16: bool) -> dict[str, Any]:
    path.parent.mkdir(parents=True, exist_ok=True)
    typecode = "H" if use_uint16 else "I"
    buffer = array.array(typecode, tokens)
    if sys.byteorder != "little":  # pragma: no cover - exotic hosts only
        buffer.byteswap()
    with path.open("wb") as handle:
        buffer.tofile(handle)
    digest = hashlib.sha256(buffer.tobytes()).hexdigest()
    return {
        "path": path.name,
        "tokens": len(tokens),
        "bytes": path.stat().st_size,
        "sha256": digest,
    }


def prepare(
    *,
    manifest_path: str | None,
    input_dir: Path,
    output_dir: Path,
    workers: int = 1,
    limit: int = 0,
    tokenizer: str = "bytes",
    tokenizer_path: str | None = None,
    sequence_length: int = 2048,
    val_fraction: float = 0.005,
    dedup: bool = True,
) -> PrepareReport:
    report = PrepareReport(tokenizer=tokenizer)
    encoder = load_encoder(tokenizer, tokenizer_path)
    use_uint16 = encoder.vocab_size <= 65535
    report.dtype = "uint16" if use_uint16 else "uint32"

    if manifest_path:
        payload = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
        report.licenses = sorted(
            {
                str(item.get("license", "UNKNOWN"))
                for item in payload.get("sources", [])
                if isinstance(item, dict)
            }
        )
        if not report.licenses:
            report.notes.append("manifest contained no license information")

        if payload.get("non_redistributable"):
            report.notes.append(
                "manifest declares non-redistributable sources: the output shards "
                "inherit those restrictions"
            )

    deduper = NearDeduper() if dedup else None
    documents: list[str] = []

    for path in _iter_inputs(input_dir, limit):
        report.input_files += 1
        for text in _iter_documents(path, limit):
            report.documents_seen += 1
            if deduper is not None and deduper.is_duplicate(text):
                report.duplicates_removed += 1
                continue
            documents.append(text)
            if limit and len(documents) >= limit:
                break
        if limit and len(documents) >= limit:
            break

    report.documents_kept = len(documents)
    if not documents:
        report.notes.append("no documents survived filtering")
        _write_report(output_dir, report, encoder)
        return report

    split_at = max(1, int(len(documents) * (1.0 - val_fraction)))
    train_docs, val_docs = documents[:split_at], documents[split_at:]

    chunk_size = max(1, len(documents) // max(1, workers * 4))
    response: list[dict[str, Any]] = []
    for split_name, split_docs, counter in (
        ("train", train_docs, "train_tokens"),
        ("val", val_docs, "val_tokens"),
    ):
        if not split_docs:
            continue
        batches = [
            (tokenizer, split_docs[i : i + chunk_size], str(DEFAULT_EOS_ID), tokenizer_path)
            for i in range(0, len(split_docs), chunk_size)
        ]
        if workers > 1 and len(batches) > 1:
            with ProcessPoolExecutor(max_workers=workers) as pool:
                streams = list(pool.map(_tokenize_chunk, batches))
        else:
            streams = [_tokenize_chunk(batch) for batch in batches]

        flat: list[int] = []
        for stream in streams:
            flat.extend(stream)
        setattr(report, counter, len(flat))
        report.tokens_total += len(flat)

        shard_len = max(sequence_length, 1) * 1024
        for index in range(0, len(flat), shard_len):
            shard = flat[index : index + shard_len]
            name = f"{split_name}-{index // shard_len:05d}.bin"
            entry = _write_shard(output_dir / name, shard, use_uint16=use_uint16)
            entry["split"] = split_name
            response.append(entry)

    report.shards = response
    _write_report(output_dir, report, encoder)
    LOGGER.info(
        "prepared %s documents -> %s tokens in %s shards",
        report.documents_kept,
        report.tokens_total,
        len(report.shards),
    )
    return report


def _write_report(output_dir: Path, report: PrepareReport, encoder: Any) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    encoder.save(output_dir)
    target = output_dir / "prepare-report.json"
    target.write_text(json.dumps(report.to_dict(), indent=2), encoding="utf-8")
    return target


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Prepare (tokenise/pack/shard) a corpus.")
    parser.add_argument("--manifest", default="", help="dataset manifest (JSON) for provenance")
    parser.add_argument("--input-dir", required=True, help="directory with raw *.jsonl files")
    parser.add_argument("--output-dir", required=True, help="where shards and report are written")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--limit", type=int, default=0, help="0 means no limit")
    parser.add_argument("--tokenizer", choices=("bytes", "hf"), default="bytes")
    parser.add_argument("--tokenizer-path", default="")
    parser.add_argument("--sequence-length", type=int, default=2048)
    parser.add_argument("--val-fraction", type=float, default=0.005)
    parser.add_argument("--no-dedup", action="store_true", help="disable MinHash deduplication")
    parser.add_argument("--log-level", default="INFO")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    setup_logging(args.log_level)
    prepare(
        manifest_path=args.manifest or None,
        input_dir=Path(args.input_dir),
        output_dir=Path(args.output_dir),
        workers=max(1, args.workers),
        limit=args.limit,
        tokenizer=args.tokenizer,
        tokenizer_path=args.tokenizer_path or None,
        sequence_length=args.sequence_length,
        val_fraction=args.val_fraction,
        dedup=not args.no_dedup,
    )
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
