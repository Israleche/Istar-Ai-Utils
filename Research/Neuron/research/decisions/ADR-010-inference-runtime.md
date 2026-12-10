# ADR-010 — Inference runtime

- **Status:** ACCEPTED
- **Date:** 2026-11-11
- **Evidence:** EXTERNAL (tool docs, ROCm support) + ANALYTICAL (roofline)

## Context

The same weights must be served three ways: for correctness checks, for
single-stream latency records, and for multi-user serving. No single runtime is
best at all three, and on ROCm the maturity gap between them is large.

## Alternatives

| Runtime | Strength | Weakness here | Verdict |
|---|---|---|---|
| Transformers (eager) | correctness, debuggability | 200–350 tok/s at 300M, Python per token | reference only |
| vLLM (ROCm) | batching, PagedAttention, CUDA graphs | designed for throughput, heavier startup | **serving** |
| SGLang | structured generation, RadixAttention | ROCm support narrower | optional |
| llama.cpp (HIP) | lowest per-token overhead, GGUF quant, graph execution | needs a HIP build; no training | **latency records** |
| ONNX Runtime | portable | ROCm EP immature for LLMs ⚠️ | rejected |
| Custom HIP kernels | maximum control | months of work | out of scope |

## Evidence

- `llamacpp` documents a HIP backend and GGUF quantization; its graph execution
  is the practical way to reach 500 tok/s at 300M because it eliminates
  per-token Python (see `06-inference-specdec.md` §2–3).
- `vllm` documents a ROCm backend and day-0 support for recent architectures,
  but its design centre is aggregate throughput with batching, not batch-1 latency.
- Our own bake-off (`acarus38`) showed a ×7.8 throughput change purely from
  moving weights from Lustre to tmpfs — i.e. IO and runtime configuration
  dominate naive measurements, which is why the protocol in
  `06-inference-specdec.md` §7 exists.

## Decision

1. **Correctness/reference: plain Transformers** with our own model class, which
   is also what the numerical tests use.
2. **Serving: vLLM** (ROCm build matching the site's ROCm), once a model is
   released.
3. **Latency records: llama.cpp HIP build** with GGUF conversion, because only it
   gives us a credible shot at the 500 tok/s target.
4. Every reported number states runtime, version, precision, batch, context
   lengths, and whether graphs were captured.

## Justification

Separating the three purposes avoids the classic error of quoting a serving
throughput as a user-visible speed. Each runtime is used where its design centre
actually is.

## Risks

- Building llama.cpp against HIP on the cluster is a per-node build task →
  `scripts/setup/` documents the procedure; it is not attempted in this mission.
- GGUF conversion of our architecture requires a converter; not implemented yet
  (`NOT_STARTED`, tracked in `NEXT_ACTIONS.md`).

## Consequences

- Benchmark scripts take a `--runtime` flag rather than assuming one.
- No benchmark may be reported without the runtime field filled in.

## Reconsideration triggers

1. vLLM's ROCm build reaches batch-1 parity with llama.cpp → drop the second path.
2. llama.cpp cannot be built for gfx90a on AlmaLinux 9.4 with ROCm 7.2.2.
