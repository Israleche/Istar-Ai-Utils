# 01 — Executive summary

**Date:** 2026-11-11 · **Status:** foundation phase (no training run yet) ·
**Owner:** Istar AI (single-agent engineering, preparing for larger runs)

## What we know

1. **The hardware rules the science.** MI210 (gfx90a, 64 GiB, ~1.3 TB/s, 181
   TFLOPS bf16, no FP8, no P2P) makes this a *bandwidth and latency* problem, not
   a FLOPs problem. Byte-level analysis shows decode of a 300M model is
   kernel-launch bound, not memory bound (`docs/neuron/04-architectures.md`,
   `research/notes/06-inference-specdec.md`). [ANALYTICAL]
2. **The best sub-1B open models in 2026 are hybrids** (Qwen3.5: 3× Gated
   DeltaNet : 1 gated attention, from 0.8B, Apache-2.0). At the same time MiniMax
   publicly reverted from 7:1 linear to full attention after scale-dependent
   reasoning deficits. [EXTERNAL, counter-evidence documented]
3. **At 300M the winning recipe is ordinary**: dense GQA transformer, tied
   embeddings, SwiGLU, RMSNorm with QK-norm, RoPE, bf16, WSD schedule, AdamW to
   start. Nothing exotic is justified before measurement. [ANALYTICAL + EXTERNAL]
4. **30B tokens on 4×MI210 is affordable** (~17 GPU-days at 25% MFU, estimator
   with the attention term; ~14 with the raw 6ND shortcut), an
   assumption to be replaced by Phase B). 3B-scale pretraining is not.
   [ANALYTICAL]
5. **500 tok/s for Nano is physically possible** on MI210 with a fused runtime
   and graph capture (memory floor 0.46 ms/token; ~0.75 ms of launch overhead);
   it is not reachable from PyTorch eager (200–350 tok/s). [ANALYTICAL]

## What we decided

- **Recommended:** dense GQA (E2) backbone; stage construction as
  pretrain-from-scratch (A) → multi-teacher distillation (E) → SFT/APO (C) —
  i.e. E8 phases (ADR-001, ADR-002).
- **Backup:** continued pretraining from an Apache-2.0 300M–1B base (ADR-001).
- **Rejected for now:** MoE at Nano/Spark (routing tax, no P2P), BitNet ternary
  (no gfx90a kernel), MLA (no benefit at Nano context/cache sizes), 4-GPU
  distributed runs until a communication micro-benchmark justifies them.

## What is ready vs missing

Ready: package, tokenizer, trainer (single and distributed DDP), configs, data
pipeline (verified end-to-end on synthetic docs), estimator, 69 tests green,
SLURM templates with quota-safe guards, 12 ADRs, research registry.

Missing: any cluster measurement, any benchmark number, git initialisation,
paragraph-level dedup, language-ID/PII/decontamination, GGUF converter,
multi-line SLURM jobs actually run.

## The single next action

Run **Phase A** on CPU, then obtain authorisation for **Phase B1–B3** (≤2 h on
one MI210) to replace the 25%-MFU assumption with a measurement
(`docs/neuron/14-action-roadmap-and-readiness.md`, `NEXT_ACTIONS.md`).

Detailed risk list: `12-licensing-reproducibility-risks.md`.
