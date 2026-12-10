# Experimental plan — Istar Neuron (Phases A–H)

Phases are ordered so each one only runs if the previous earned it. Nothing here
has been executed against the cluster; every budget is an estimate.

## Phase A — Environment and numerical correctness (CPU, `< 1 h`)

| Item | Hypothesis / question | Method | Success criterion |
|---|---|---|---|
| A1 | The analytic parameter counter is the oracle; the torch model matches it exactly | `pytest tests/integration/test_param_count_matches_torch.py` | both implementations agree to the parameter |
| A2 | Trainer with synthetic data descends | existing smoke test | loss finite and decreasing at 50 steps |
| A3 | Checkpoint round-trip preserves weights and optimizer state | smoke test | identical loss after resume at 1e-7 |
| A4 | Data pipeline produces correct splits | `prepare` end-to-end | train+val+tokens = input, hashes recorded |
| A5 | Configs load as shipped | `load_run_config` on all 4 model configs | no exception; dims match declared values |

Abandon: any failure → the repo is not ready for Phase B.

## Phase B — Microbenchmarks on one MI210 (requires authorisation, `< 2 h`)

| Item | Question | Budget | Success |
|---|---|---|---|
| B1 | Actual tokens/s for a 10M and 40M model, our trainer, ROCm build | 2 × 15 min | measured MFU used to re-derive ADR-008 table |
| B2 | Kernel launch overhead: time per `nn.Linear` vs per fused block | 15 min | justifies (or kills) the graph-capture requirement |
| B3 | `F.scaled_dot_product_attention` backend chosen on our torch build | 15 min | if math fallback → adopt FA-ROCm fork |
| B4 | RCCL all-reduce of 610 MB across 2 GPUs on one node | 15 min | measured scaling efficiency η₂ |
| B5 | 4×MI210 across 2 nodes all-reduce 610 MB (only if B4 looks good) | 30 min, `NEURON_ALLOW_4GPU=1` | η₄ ≥ 3.4× to unlock 4-GPU runs |
| B6 | GDN Triton kernel correctness and throughput vs dense SDPA | 30 min | within 20% of SDPA on 4K context, or hybrid branch closes |

Abandon: B1 < 15% MFU → investigate before any bigger run; B3 falls back to math
→ adopt the FlashAttention HIP fork.

## Phase C — Tiny models 10M–50M (4 GPU-hours total)

| Item | Hypothesis | Budget | Metric | Success |
|---|---|---:|---|---|
| C1 | Dense GQA 10M trains stably with bf16 + QK-norm | 0.5 GPU-h | loss curve, grad norm | no spikes, no NaN |
| C2 | QK-norm off vs on at 10M | 1 GPU-h | loss@10k steps | on ≤ off (sanity, not a benchmark) |
| C3 | Muon vs AdamW at 40M, equal tokens | 2 GPU-h | loss@equal-tokens | Δ ≥ 0.02 nats to enter Phase D |
| C4 | vocab 32K fertility on a Spanish sample | CPU only | fertility | es ≤ 1.6 or vocab sample rebalanced |

## Phase D — Prototypes 50M–305M (~200 GPU-hours, multiple 7-day windows)

D1: Nano 305M, 30B tokens, AdamW, WSD. Gate for E.
D2: same, Muon (only if C3 passes). Gate for E.
D3: hybrid 3:1 (only if B6 passes). Compare at equal tokens.
D4: NoPE 3:1 ablation at 100M (cheap, 5 GPU-hours).

Success for D1: coherent Spanish/English text, ≥ 0.85 of a same-sized reference's
loss on held-out web data (reference loss = measured, not invented).
Abandon: loss plateaus above the compute-optimal frontier by >0.1 nats after
diagnostics.

## Phase E — Larger candidates (not in current budget)

Spark 1.1B prototype (ADR-008), Neuron 3B — **require an allocation decision
first**. Doubt: does anything at 1.1B+ change the Nano conclusions? Only the
NoPE/hybrid ablation is likely to.

## Phase F — Post-training (needs D1 complete)

| Item | Method | Teacher | Notes |
|---|---|---|---|
| F1 | SFT on verified synthetic instruction pairs (tool use, structure) | Apache-2.0 teachers only | strongest lever for Nano |
| F2 | Multi-teacher logit distillation on held-out web | Qwen3.5-2B (Apache-2.0) | reference the exact revision |
| F3 | APO/DPO on preference pairs | generated locally | SmolLM3-style, no private CoT |

## Phase G — Inference optimisation

G1: GGUF conversion + llama.cpp HIP build → measure BF16 and Q4_K_M.
G2: MTP head trained post-hoc on D1 → measure acceptance α on our eval.
G3: if α ≥ 0.6 → report effective tok/s; if < 0.6 → drop MTP, keep G1.
G4: graph-capture path vs eager — this is the 500 tok/s gate (ADR-012).

## Phase H — Evaluation and release

H1: full harness on D1-final, contamination check, 3 seeds where generative.
H2: model card + dataset manifest + config snapshot published.
H3: benchmark protocol run (BF16, INT8, INT4) on one MI210.

## Ordered sequence (GPU-hour-minimal)

```
A → B1..B4 → C1..C4 → D1 (gate) → D4 (cheap, parallel CPU)
   → [if C3: D2]  [if B6: D3]
   → F1 → F2 → G1 → G2 → G4 → H1..H3
```

Estimated wall time on 2 GPUs, ignoring queueing: **~4–6 weeks** for D1 + D2 window.

## Ablation matrix (what is held constant)

| Axis | Held constant | Compared |
|---|---|---|
| Architecture | tokens, data order, seed | dense vs hybrid |
| Optimizer | tokens, schedule (WSD) | AdamW vs Muon |
| Attention layout | tokens, params (±5%) | NoPE 3:1 vs RoPE |
| Vocab | tokens, everything | 32K vs 48K (Spanish-stratified) |
| MTP | base model | post-hoc vs absent |

No two axes are varied simultaneously in Phase C or D.
