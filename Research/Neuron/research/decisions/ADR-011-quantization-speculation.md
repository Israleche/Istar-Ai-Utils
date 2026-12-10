# ADR-011 — Quantization and speculative decoding

- **Status:** ACCEPTED (quantization) / PROPOSED (MTP speculation)
- **Date:** 2026-11-11
- **Evidence:** EXTERNAL (BitNet, DeepSeek MTP, EAGLE-3) + ANALYTICAL

## Context

MI210 has no FP8/MXFP4. Two levers remain for inference cost: reduce bytes per
weight (quantization) and reduce sequential steps (speculative decoding). Both
must be evaluated on *our* harness, because vendor numbers are for other GPUs.

## Alternatives

**Quantization**

| Scheme | Bits/weight effective | Quality | Availability on gfx90a |
|---|---:|---|---|
| BF16 | 16 | reference | native |
| FP8 | 8 | not applicable | **hardware does not support it** |
| INT8 per-channel | ~8.1 | near-lossless | llama.cpp Q8_0 |
| INT4 group-128 | ~4.25 + scales ≈ 4.5 | measurable but acceptable | llama.cpp Q4_K_M/K-quants |
| Ternary (BitNet) | 1.58 | needs from-scratch training | no tuned GEMM ⚠️ |

**Speculation**

| Method | Needs | Reported gain | Fit |
|---|---|---|---|
| MTP (D=1) | one extra block in the model | 1.8× TPS, 85–90% 2nd-token acceptance (DeepSeek) | **best fit** |
| EAGLE-3 | separate draft model + training pipeline | up to 6.5×, ~1.4× over EAGLE-2; ROCm listed | fallback |
| Medusa heads | extra heads, simpler | weaker acceptance | fallback 2 |
| n-gram/lookahead | nothing | only repetitive text | complement |

## Evidence

- `bitnet158`: ternary reaches int4-PTQ quality with 0.4 GB non-embedding memory,
  but only when trained from scratch — it is not a post-hoc quantization.
- `deepseek-v3`: MTP depth 1 with shared embedding/head gives 85–90% second-token
  acceptance and 1.8× TPS single stream. Cost at Nano: +3.7% parameters.
- `eagle3`: the strongest draft-model method, supported on ROCm, but it requires
  a separate trained draft model.
- Acceptance mathematics (`specdec-math`): `E[accepted] = (1−α^(γ+1))/(1−α)`.

## Quantitative analysis (ANALYTICAL)

Nano at BF16 batch 1 ≈ 830 tok/s in the optimistic launch-bound model, 200–350
in PyTorch eager. INT4 cuts the weight read from 0.60 GB to ~0.17 GB, moving the
memory term from 0.46 ms to 0.13 ms/token — but if launch overhead is 0.75 ms,
the gain is only ~1.4× overall, not 4×. **Quantization helps the part of the
budget that is not the bottleneck.** MTP reduces the *number of steps*, which
attacks the actual bottleneck, which is why it is the higher-value experiment.

## Decision

1. **Ship BF16 as the reference; INT8 and INT4 (Q4_K_M-class) as serving variants**
   with measured quality deltas on our harness.
2. **Never claim a quantization gain without the effective bits/weight**
   (group size, scales, zero-points included).
3. **MTP depth 1 is trained after the base model converges** and is the primary
   speculation mechanism. Adopted only if measured acceptance ≥0.6 on our data.
4. **EAGLE-3 is the fallback** if MTP acceptance is too low.
5. **Ternary/BitNet is rejected for this generation** (no gfx90a kernel, requires
   from-scratch ternary training).

## Justification

MTP is the only speculation method that adds no second model, no extra serving
process and no extra VRAM beyond one block — and it has a production result at
frontier scale. Quantization is kept as a deployment lever with honest accounting,
not as a quality claim.

## Risks

- Speculative decoding on hybrid linear-attention models is reported unsolved
  (`minimax-m2-blog`) — another reason MTP is tied to the dense path.
- INT4 degradation at 300M is larger in relative terms than at 7B; must be
  measured per task, not assumed.

## Consequences

- `neuron-nano-hybrid.yaml` carries `mtp_num_hidden_layers: 1`;
  `MultiTokenPredictionHead` exists in `torch_model.py` and is counted by
  `counting.py`.
- Benchmark tables have `precision` and `quantization` columns that cannot be
  left empty.

## Reconsideration triggers

1. Measured INT4 quality loss >5% relative on our instruction eval → stay BF16/INT8.
2. MTP acceptance <0.5 → switch to EAGLE-3 or drop speculation.
