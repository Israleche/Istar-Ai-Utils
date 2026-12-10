# 02 — Research methodology and evidence

## Research protocol (as executed)

Five passes: (1) discovery via web search and model cards; (2) deep reading of
primary sources — papers, model cards, official documentation, release notes;
(3) adversarial verification — looking for negative results and counter-evidence;
(4) synthesis — comparison matrices and ADRs; (5) focused re-check of the
recommendation against 2025–2026 releases.

Prior context: two earlier agents (MiniMax M3.1 Flash, DeepSeek V4.1 Flash)
started this mission; their research was lost, and seven research tracks were
re-run by hand (this session) because delegated subagents were quota-blocked.
Only one prior artefact survived intact and was preserved: `research/notes/05-rocm-stack.md`.

## Evidence levels used throughout this repository

| Level | Meaning | Where it appears |
|---|---|---|
| EXPERIMENTAL | We measured it ourselves | benchmark tables, test results |
| EXTERNAL | Published by another party; primary source read | most architectural claims |
| ANALYTICAL | Derived from first principles by us | FLOP/memory/latency model, Pareto |
| PROMISING | Early, coherent, not yet verified by us | hybrid branch, Muon |
| SPECULATIVE | No strong evidence | RLVR at 300M |
| NOT_MEASURED | Not run, explicitly unknown | every benchmark number |

## Source registry and coverage

`research/sources/sources.yaml` holds 42 entries; `scripts/research/source_stats.py`
computes the following (output reproduced on 2026-11-11):

| Metric | Count |
|---|---:|
| sources total | 42 |
| examined (primary or code) | 36 |
| arXiv papers | 20 |
| Hugging Face cards/blogs | 7 |
| code repositories | 9 |
| secondary sources | 1 |
| vendor docs | 1 |
| high-confidence | 33 |
| medium-confidence | 9 |

25 model families are named in `research/notes/01-open-model-landscape.md`; 20 of
them have a registry entry. This is **below** the aspirational 25 model families /
30 papers set in the brief; the gap is declared rather than papered over. What
was deliberately not done: we did not scrape Hugging Face for near-identical
variants, and we did not report cards we had not read.

## How to reproduce the audit

```bash
python scripts/research/source_stats.py
python scripts/research/build_pareto.py
PYTHONPATH=src pytest tests -q
```

## Known methodological weaknesses

- All benchmark numbers cited from model cards are author-reported and lack
  independent replication; none of them are used as a performance *guarantee*.
- The score matrix in `research/comparisons/multi-objective-comparison.md` is
  expert judgement; it is labelled as such and sensitivity-tested.
- We have **no measurements on ACARUS beyond those recorded in `S:\Proyectos\IstarDeploy-ACARUS`**
  (docs 21, 38, 39) and no measurements at any model size of our own.
