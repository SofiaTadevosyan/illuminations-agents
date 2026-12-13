# Delegation test (orchestrator procedure)

Goal: prove the full feedback loop with real subagent invocations:
downloader → detector → evaluator → orchestrator decision → detector (modified) → evaluator.
Use a budget of 2 experiments for this test. Small data, CPU, no training.
Log every decision in `logs/orchestrator_log.md` on a line starting with `DELEGATION-TEST`.

1. **downloader** — "Download 4 illuminated pages from at least 2 different UCLA
   Armenian manuscripts via IIIF (fewer if the network fails), then build
   `data/metadata.csv`, `data/dataset_summary.json` and `data/splits.json` (by manuscript)."
   If 0 images: log the decision and stop (blocked).
2. **detector** — EXP-001 on the `dev` split with the defaults of `configs/models.yaml`
   (YOLOE text prompts from `configs/labels.txt`, optional MobileSAM refinement).
   Save predictions, overlays and `run_log.csv`.
3. **evaluator** — validate and score EXP-001. If no verified ground truth exists, use
   annotation-free indicators and overlay inspection. Write `recommendation.md`.
4. **Decision** — read the evaluator's REPORT and `recommendation.md`; write
   `experiments/EXP-002/plan.md` whose change is the evaluator's top permitted
   recommendation, with `feedback_source: results/EXP-001/eval/recommendation.md`.
   Do not choose the change before reading the recommendation.
5. **detector** — EXP-002 implementing that plan (`config.yaml` must contain
   `changed_vs_previous` and `feedback_source`).
6. **evaluator** — reassess EXP-002 and compare it with EXP-001.
7. Final decision line (accept / continue / stop and why) and a 6-line summary of the
   delegations in order and which report drove each decision.
