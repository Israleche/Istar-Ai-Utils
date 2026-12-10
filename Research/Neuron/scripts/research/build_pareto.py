"""Multi-objective strategy comparison and Pareto analysis.

Scores are the project lead's *judgements*, labelled ANALYTICAL in the docs.
They are not measurements and must not be presented as such. What this script
contributes is (1) reproducible arithmetic, (2) explicit weights per family,
(3) a Pareto frontier, (4) a sensitivity sweep. If the weights change, re-run:

    python scripts/research/build_pareto.py

Output: prints the weighted ranking, the Pareto set and the sensitivity
results; writes research/comparisons/multi-objective-results.json
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "research" / "comparisons" / "multi-objective-results.json"

CRITERIA = [
    # criterion_id, description, higher_is_better
    ("quality", "expected model quality at the family's size", True),
    ("latency", "single-stream decode speed (batch 1)", True),
    ("train_eff", "training efficiency (loss per FLOP)", True),
    ("memory", "VRAM and storage footprint", True),
    ("rocm", "compatibility/maturity of kernels on gfx90a", True),
    ("licence", "legal freedom (weights, derivative use, redistribution)", True),
    ("simplicity", "engineering and maintenance simplicity", True),
    ("originality", "amount of original research contribution", True),
    ("scalability", "scales from Nano to Apex without a rewrite", True),
    ("time_to_model", "speed to a usable model", True),
]

# 1 (bad) .. 5 (excellent). Judgements, not measurements.
SCORES: dict[str, dict[str, float]] = {
    "E1 dens MHA (legacy)": {
        "quality": 3,
        "latency": 4,
        "train_eff": 5,
        "memory": 3,
        "rocm": 4,
        "licence": 5,
        "simplicity": 5,
        "originality": 1,
        "scalability": 2,
        "time_to_model": 5,
    },
    "E2 dens GQA moderno": {
        "quality": 3,
        "latency": 5,
        "train_eff": 5,
        "memory": 5,
        "rocm": 5,
        "licence": 5,
        "simplicity": 5,
        "originality": 2,
        "scalability": 3,
        "time_to_model": 5,
    },
    "E3 hibrido 3:1": {
        "quality": 4,
        "latency": 4,
        "train_eff": 4,
        "memory": 5,
        "rocm": 2,
        "licence": 4,
        "simplicity": 2,
        "originality": 4,
        "scalability": 4,
        "time_to_model": 2,
    },
    "E4 SSM dominante": {
        "quality": 2,
        "latency": 5,
        "train_eff": 5,
        "memory": 5,
        "rocm": 2,
        "licence": 4,
        "simplicity": 2,
        "originality": 4,
        "scalability": 3,
        "time_to_model": 2,
    },
    "E5 MoE ligero": {
        "quality": 4,
        "latency": 2,
        "train_eff": 3,
        "memory": 2,
        "rocm": 2,
        "licence": 4,
        "simplicity": 2,
        "originality": 3,
        "scalability": 4,
        "time_to_model": 3,
    },
    "E6 BitNet b1.58": {
        "quality": 2,
        "latency": 5,
        "train_eff": 3,
        "memory": 5,
        "rocm": 1,
        "licence": 4,
        "simplicity": 2,
        "originality": 5,
        "scalability": 3,
        "time_to_model": 1,
    },
    "E7 adaptar abierto": {
        "quality": 4,
        "latency": 4,
        "train_eff": 5,
        "memory": 4,
        "rocm": 5,
        "licence": 3,
        "simplicity": 4,
        "originality": 1,
        "scalability": 4,
        "time_to_model": 5,
    },
    "E8 etapas A->E->C": {
        "quality": 5,
        "latency": 4,
        "train_eff": 4,
        "memory": 4,
        "rocm": 5,
        "licence": 4,
        "simplicity": 3,
        "originality": 5,
        "scalability": 4,
        "time_to_model": 3,
    },
}

WEIGHTS: dict[str, dict[str, float]] = {
    # Nano prioritises single-stream latency; the weights below reflect that.
    "Nano": {
        "quality": 0.15,
        "latency": 0.20,
        "train_eff": 0.10,
        "memory": 0.10,
        "rocm": 0.12,
        "licence": 0.05,
        "simplicity": 0.10,
        "originality": 0.08,
        "scalability": 0.04,
        "time_to_model": 0.06,
    },
    # Spark = quality per unit of compute, with good portability.
    "Spark": {
        "quality": 0.28,
        "latency": 0.10,
        "train_eff": 0.15,
        "memory": 0.07,
        "rocm": 0.10,
        "licence": 0.05,
        "simplicity": 0.07,
        "originality": 0.08,
        "scalability": 0.05,
        "time_to_model": 0.05,
    },
    # Atlas/Apex = capability, reasoning and scalability.
    "Atlas": {
        "quality": 0.30,
        "latency": 0.02,
        "train_eff": 0.10,
        "memory": 0.05,
        "rocm": 0.10,
        "licence": 0.10,
        "simplicity": 0.03,
        "originality": 0.10,
        "scalability": 0.15,
        "time_to_model": 0.05,
    },
}


def weighted(scores: dict[str, float], weights: dict[str, float]) -> float:
    return sum(scores[c] * weights[c] for c in weights)


def pareto_front(scores: dict[str, dict[str, float]]) -> list[str]:
    """A strategy is dominated if another is >= on every criterion and > on one."""
    names = list(scores)
    front = []
    for a in names:
        dominated = False
        for b in names:
            if b == a:
                continue
            if all(scores[b][c] >= scores[a][c] for c in scores[a]) and any(
                scores[b][c] > scores[a][c] for c in scores[a]
            ):
                dominated = True
                break
        if not dominated:
            front.append(a)
    return front


def main() -> int:
    report: dict[str, object] = {
        "weights": WEIGHTS,
        "scores": SCORES,
        "pareto_front_all_criteria": pareto_front(SCORES),
        "by_family": {},
    }

    for family, weights in WEIGHTS.items():
        ranked = sorted(
            ((weighted(s, weights), name) for name, s in SCORES.items()),
            key=lambda item: -item[0],
        )
        front = pareto_front({n: SCORES[n] for n in SCORES})
        report["by_family"][family] = {
            "ranking": [{"strategy": name, "score": round(score, 3)} for score, name in ranked],
            "winner": ranked[0][1],
        }
        print(f"\n== {family} ==")
        for score, name in ranked:
            print(f"  {score:.3f}  {name}")

    print("\n== Pareto (all criteria, max-max) ==")
    for name in report["pareto_front_all_criteria"]:
        print(f"  {name}")

    print("\n== Sensitivity (Nano weights) ==")
    base_weights = dict(WEIGHTS["Nano"])
    for perturb in ("latency", "originality"):
        for factor in (0.5, 1.5):
            w = dict(base_weights)
            w[perturb] = base_weights[perturb] * factor
            total = sum(w.values())
            w = {k: v / total for k, v in w.items()}
            ranked = sorted(((weighted(s, w), n) for n, s in SCORES.items()), key=lambda i: -i[0])
            print(f"  {perturb}x{factor}: winner={ranked[0][1]}  score={ranked[0][0]:.3f}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nwrote {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
