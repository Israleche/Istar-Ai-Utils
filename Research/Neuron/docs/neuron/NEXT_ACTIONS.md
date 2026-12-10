# NEXT ACTIONS

Exact resume instructions. Read `RECOVERY_STATUS.md` and `PROJECT_STATE.md` first.

## 0. Verify a clean state (2 minutes, CPU only)

```bash
wsl -e bash -lc "cd /mnt/s/Proyectos/Istar-AI/Neuron && \
  PYTHONPATH=src /home/isra/neuron-venv/bin/python -m pytest tests -q"
# expected: 69 passed
```

## 1. Phase A — final sanity (CPU, < 5 minutes)

Confirm: configs load via `load_run_config`; estimator returns 304,140,288 for
`configs/models/neuron-nano.yaml`; end-to-end `prepare` on a tiny JSONL works.
All already exercised during authoring — re-run to prove the environment survived.

## 2. Request authorisation — Phase B (one MI210, ≤ 2 h)

Blocked on explicit approval. The exact ask:

> Request to run, on ONE MI210 partition, a ≤2-hour diagnostic + microbenchmark
> allocation (`diag_node.sh` + B1/B2/B3/B4): torch/ROCm sanity, SDPA backend
> probe, tokens/s for 10M and 40M models, launch-overhead probe, one 610 MB
> all-reduce between the two local GPUs. NO training, NO multi-node traffic, no
> corpus downloads. Output: a report replacing the 25%-MFU assumption in
> ADR-008/08-cost-model-and-feasibility.md.

Dispatch only with approval. Do **not** run `train_distributed_4gpu.sh` until
B4/B5 justify it.

## 3. Tokenizer and Spanish gate (CPU, ~1 day)

Train 32K byte-level BPE on a stratified English/Spanish/code/maths sample of
the mixture (CPU nodes OK — this is what they are for). Measure fertility on a
Spanish holdout; if > 1.6, rebalance the sample rather than enlarge the vocab.

## 4. Data slice and decontamination (CPU, ~1 day)

Prepare a <10 GB DCLM/Edu slice; run 13-gram decontamination against
MMLU/GSM8K/IFEval/HumanEval; write the report into `research/reports/`.

## 5. Phase C (4 GPU-hours, authorised)

C1–C4 as defined in `research/experiments/experiment-plan.md`.

## 6. Decision gates

- Muon: only from C3/D2 evidence (ADR-005 criterion).
- Hybrid: only from B6 + D3 evidence (ADR-002).
- Vocabulary: from C4.
- 4-GPU: from B5.

## Owner decisions pending

- `git init` for this repository (intentionally deferred).
- Trademark clearance for the release name.
- Teacher-licence review before any F2 distillation that is to be redistributed.
- Legal review for DeepSeek/Kimi/Gemma/Llama/Nemotron anything beyond private study.
