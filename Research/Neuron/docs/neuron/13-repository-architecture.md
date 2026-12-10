# 13 — Repository architecture

```
Neuron/
├── pyproject.toml                  # package metadata; [project.scripts] console entry points
├── README.md                       # project front door (see file)
├── .env.example                    # environment contract (no secrets)
├── .gitignore                      # python, caches, runs/, shards, checkpoints
├── configs/
│   ├── models/                     # 4 architectures (nano, nano-hybrid, spark, neuron)
│   ├── training/                   # nano-pretrain.yaml (WSD), nano-muon-wsd.yaml (exp.), spark-prototype.yaml
│   ├── datasets/                   # nano-mix-v1.yaml (mixture, licences, weights)
│   ├── evaluation/                 # harness.yaml (tasks, decontamination, reporting)
│   ├── inference/                  # nano-serving.yaml (three-protocol measurement template)
│   └── hardware/                   # acarus-mi210.yaml (non-secret snapshot)
├── src/istar_neuron/
│   ├── architectures/              # config.py (dataclass ModelConfig), counting.py (oracle), torch_model.py
│   ├── data/                       # manifest, pipeline (dedup/tokenize/pack), synth (test corpus), prepare.py (CLI)
│   ├── distillation/               # kd.py (loss/logit utilities)
│   ├── evaluation/                 # harness.py (registry; tasks delegated to lm-evaluation-harness)
│   ├── inference/                  # roofline.py (bandwidth/compute bounds, NOT a benchmark)
│   ├── resources/                 # hardware.py (MI210 profile), estimator.py (CLI: train/inference/count)
│   ├── tokenization/               # byte_tokenizer.py (pipeline testing only)
│   ├── training/                   # trainer.py (single-GPU), trainer_distributed.py (DDP/optional FSDP),
│   │                               # muon.py (reference Muon), schedules.py, checkpoint.py
│   └── utils/                      # config_io (mini-YAML), hashing, logging, seeding
├── scripts/
│   ├── setup/                      # cluster/venv bring-up notes (templates)
│   ├── data/                       # corpus preparation helpers
│   ├── research/                   # source_stats.py, build_pareto.py (reproducible audits)
│   ├── benchmarks/                 # (empty on purpose; numbers live in runs/)
│   └── cluster/slurm/              # common.sh + 5 job templates + README.md
├── research/
│   ├── sources/sources.yaml        # registry + per-source evidence metadata
│   ├── notes/                      # 01–07 (deep dives; 05 = ROCm stack, preserved from earlier run)
│   ├── comparisons/                # multi-objective-comparison.md + multi-objective-results.json
│   ├── decisions/                  # ADR-001 … ADR-012
│   ├── experiments/                # experiment-plan.md (Phases A–H)
│   └── reports/                    # holds dated readiness/phase reports
├── docs/neuron/                    # this directory; 14 substantive docs + 4 state files
├── tests/                          # unit (52) / integration (5) / smoke (2)
└── examples/                       # minimal usage samples
```

## Data flow (training path)

```
manifest + raw JSONL ──► data.prepare ──► uint16 shards + prepare-report.json
      │                                        │
      └── sha256/licences recorded ────────────┘
                                             ▼
              TrainConfig(WSD, bf16) ──► Trainer ──► step-*\checkpoints/ + metrics.jsonl
```

## Data flow (inference path)

```
trained checkpoint ──► transformers (reference) ──► correctness vs counter
                    └─► vLLM (serving)            ──► aggregate throughput
                    └─► llama.cpp GGUF (HIP)      ──► single-stream latency (Nano target)
```

## Testing pyramid

69 tests: 44 core logic + 7 Muon mechanics + 4 config-loader regression + 12
architecture↔counter equivalence + 2 smoke (end-to-end on synthetic data). No
test touches the network, the cluster, or a HF download.

## What is intentionally not here

- No serving stack, no API, no agent framework.
- No experiment tracker (MLflow/W&B): `metrics.jsonl` + JSON manifests are
  sufficient and add no dependency.
- No heavy CI: one workflow would run `pytest`; absent until git init is approved.

## Releasing an Artefact (future)

1. Phase H complete + contamination gate passes.
2. Model card filled from template (teachers listed with hashes).
3. Tag `istar-neuron-nano-1.0.0` after legal review of the trademark.
4. Weights + dataset cards published; hashes recorded here in `reports/`.
