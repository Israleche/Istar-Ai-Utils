# 12 — Licensing, reproducibility, risks, open questions

## 1. Licence census (as read; re-verify at use time)

| Artefact | Licence | Derivative use | Redistribution |
|---|---|---|---|
| Qwen3.5 weights/code | Apache-2.0 | allowed (notice + state changes) | allowed |
| OLMo 3 | Apache-2.0 | allowed | allowed |
| SmolLM3 | Apache-2.0 | allowed | allowed |
| Gemma 3 | Gemma Terms of Use | restricted | restricted |
| Llama 3/4 | Llama Community Licence | restricted (acceptable-use, MAU clause) | restricted |
| Nemotron Nano 2 | NVIDIA Open Model Licence | conditions | conditions |
| DeepSeek-V3 | DeepSeek model licence ⚠️ | **verify current text before any derivative** | verify |
| Kimi / K2 | modified MIT ⚠️ | verify | verify |
| FineWeb-Edu / Dolma 3 | ODC-By | OK with attribution | OK |
| DCLM | CC-BY-4.0 | OK with attribution | OK |
| Nemotron-CC(-HQ) | NVIDIA Open Data ⚠️ | **review before redistributing; verify rephrasing terms** | likely no |
| CulturaX | CC-BY-4.0 (mixed) | OK with attribution | OK |
| The Stack v2 | per-repo | filter to permissive | OK for permissive |
| BitNet b1.58 weights | ⚠️ verify | — | — |

Soft-target rule for releases: **every teacher/dataset entering a redistributed
artefact is Apache-2.0/MIT/ODC-By/CC-BY**. Nemotron-CC-HQ is excluded from any
redistributable build until the licence is read in full (it is fine for the
private training mixture as annotated in `nano-mix-v1.yaml`).

## 2. Provenance contract

- `Manifest` per dataset: shard SHA-256, source licence, token counts, stage.
- `checkpoint`: model config hash, train config hash, step, seed, method (A/E/C).
- Model card (when we publish): states explicitly from-scratch vs distilled/SFT;
  teachers with revision hashes; dataset licences; decontamination report.
- Template: `research/decisions/` + the model-card stub in `examples/`.
- **No trademark clearance for "Istar Neuron" has been performed** — treat the
  name as provisional until legal review. ⚠️

## 3. Reproducibility contract

Deterministic level: fixed seed → same config → same loss curve (CPU, small
runs). Replicable: independent implementation reaches the same conclusion.
We control: seeds (`utils/seeding.py`), config hashing, manifest hashing,
checkpoint metadata, no wall-clock logic in training. We cannot control: ROCm
build, GPU clocks, cluster topology; these are recorded per run.

## 4. Risk register (severity × probability)

| # | Risk | Sev | Prob | Mitigation |
|---|---|---|---|---|
| R1 | All perf/compute numbers are assumptions, not measurements | High | High | Phase A/B; estimator prints "ANALYTICAL" everywhere |
| R2 | Teacher licence bars derivative distribution | High | Medium | Apache-2.0-only release path; licence review gate in F1/F2 |
| R3 | Spanish under-served (CulturaX quality, 10% share) | Med | High | Spanish eval slice; raise share to 15–20% if needed |
| R4 | Hybrid backbone wins and we shipped dense anyway | Med | Medium | hybrid branch is implemented; Phase D can still switch |
| R5 | SDPA falls back to math on ROCm → 3× slower | Med | Medium | Phase B3; switch to FA-ROCm fork |
| R6 | 7-day job window interrupts a run | Med | High | WSD + `checkpoint_every` + resume; tested |
| R7 | Benchmark contamination inflates scores | Med | Medium | 13-gram decontamination gate in harness |
| R8 | Shard spill into home (100 GB) | High | Low | everything staged via Lustre/`/dev/shm`; `common.sh` never uses $HOME |
| R9 | Premature "Nano does 500 tok/s" claim | High | Medium | ADR-012: qualified three-number protocol |
| R10 | Silent licence drift in teachers/data | Med | Low | re-verify at download; record hashes |
| R11 | Muon adopted on vignette evidence | Med | Low | ADR-005 acceptance criterion (≥0.02 nats + wall-clock) |
| R12 | Trademark "Istar Neuron" not cleared | Low | Medium | legal review before public release |

## 5. Open questions (answerable only by experiment or external action)

1. Real MFU of our loop on MI210 (B1).
2. SDPA backend actually selected (B3).
3. 2-GPU/4-node collective bandwidth (B4/B5).
4. GDN vs SDPA throughput on gfx90a (B6).
5. Hybrid at equal tokens (D3).
6. Muon wall-clock advantage (C3/D2).
7. Spanish BPE fertility at 32K (C4).
8. Whether a 300M model can be instruction-tuned to usefulness (F1–F3).
9. Whether speculative MTP reaches α≥0.6 on our eval (G2–G3).
10. Trademark and publication rights for the name and weights.
