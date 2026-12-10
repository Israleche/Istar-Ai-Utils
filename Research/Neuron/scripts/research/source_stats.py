"""Compute coverage statistics for research/sources/sources.yaml.

The audit figures in the final report must be reproducible, so they are derived
from the registry rather than typed by hand. Stdlib only: the registry is
parsed with a small block splitter, not a YAML parser, so this runs on a bare
login node.

Usage:
    python scripts/research/source_stats.py [--registry PATH] [--json]
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_REGISTRY = ROOT / "research" / "sources" / "sources.yaml"

FIELD_RE = re.compile(r"^    (\w+):\s*(.*)$", re.MULTILINE)


def parse_registry(text: str) -> list[dict[str, str]]:
    """Split the sources list into blocks and pull top-level scalars."""
    parts = text.split("\n  - id: ")
    entries: list[dict[str, str]] = []
    for part in parts[1:]:
        body = part if part.startswith(" ") else part
        record: dict[str, str] = {"id": body.splitlines()[0].strip()}
        for key, value in FIELD_RE.findall("\n" + body):
            record.setdefault(key, value.strip())
        entries.append(record)
    return entries


def summarise(entries: list[dict[str, str]]) -> dict[str, object]:
    evidence = Counter(e.get("evidence", "unknown") for e in entries)
    confidence = Counter(e.get("confidence", "unknown") for e in entries)
    urls = [e.get("url", "") for e in entries]
    return {
        "sources_total": len(entries),
        "unique_ids": len({e["id"] for e in entries}),
        "primary_examined": evidence.get("primary", 0) + evidence.get("code", 0),
        "by_evidence": dict(sorted(evidence.items())),
        "by_confidence": dict(sorted(confidence.items())),
        "papers": sum(1 for u in urls if "arxiv.org" in u),
        "model_or_dataset_cards": sum(1 for u in urls if "huggingface.co" in u),
        "tool_or_framework_repos": sum(1 for u in urls if "github.com" in u),
        "low_confidence_ids": [e["id"] for e in entries if e.get("confidence") == "low"],
        "decisions_referenced": sorted(
            {
                d.strip()
                for e in entries
                for d in (e.get("decisions", "") or "").strip("[]").split(",")
                if d.strip()
            }
        ),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, default=DEFAULT_REGISTRY)
    parser.add_argument("--json", action="store_true", help="emit JSON instead of text")
    args = parser.parse_args(argv)

    entries = parse_registry(args.registry.read_text(encoding="utf-8"))
    stats = summarise(entries)

    if args.json:
        print(json.dumps(stats, indent=2, ensure_ascii=False))
        return 0

    print(f"registry : {args.registry}")
    print(f"sources  : {stats['sources_total']} ({stats['unique_ids']} unique ids)")
    print(f"primary  : {stats['primary_examined']}")
    print(f"papers   : {stats['papers']}")
    print(f"hf cards : {stats['model_or_dataset_cards']}")
    print(f"repos    : {stats['tool_or_framework_repos']}")
    print(f"evidence : {stats['by_evidence']}")
    print(f"conf     : {stats['by_confidence']}")
    if stats["low_confidence_ids"]:
        print(f"low conf : {stats['low_confidence_ids']}")
    print(f"decisions: {stats['decisions_referenced']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
