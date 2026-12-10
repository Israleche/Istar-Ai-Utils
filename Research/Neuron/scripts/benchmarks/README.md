# Benchmark protocol for Istar Neuron

**No numbers live in this directory.** Every measurement is written by a run into
`runs/<id>/` and summarised in `research/reports/<date>-<slug>.md`. Benchmark
tables in docs must reference a run id, never a guess.

## Mandatory protocol (all variants)

Capture: GPU model, ROCm version, runtime + version, precision, quantization,
batch size, concurrency, input length, output length, sampling parameters,
warmup, whether graphs were captured, date. Without these fields the number is
not comparable and must be labelled `NOT_MEASURED`.

## Nano measurement set (three numbers, always together)

| Variant | Runtime | Purpose |
|---|---|---|
| `transformers_eager` | this repo | correctness reference; expected 200–350 tok/s |
| `llamacpp_hip_bf16` | llama.cpp HIP, graph capture | the speed claim |
| `llamacpp_hip_q4km_mtp1` | llama.cpp HIP, Q4_K_M + MTP-1 | the optimised claim |

See `configs/inference/nano-serving.yaml` for the canonical template.

## Acceptance before any "Nano ships" claim

- contamination gate passes (`configs/evaluation/harness.yaml`),
- harness pinned to a commit; raw outputs archived,
- three variants above reported with all mandatory fields,
- Spanish and English eval slices both published.

## Sanity checks that belong here later

- kernel launch overhead measurement (replaces the ~4 µs assumption),
- SDPA backend probe (`math` vs fused),
- collective bandwidth for 2/4-GPU DDP.

Until those runs exist, treat every latency statement in this repository as an
**estimate**, and mark claims with the ADR-012 qualified sentence.
