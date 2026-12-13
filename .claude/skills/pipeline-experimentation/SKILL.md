---
name: pipeline-experimentation
description: Plan, implement and run one segmentation experiment (EXP-###) as a script combining permitted models, adapt it from evaluator feedback, and promote the best pipeline to scripts/segment.py. Used by the detector.
---

# Pipeline experimentation

## Purpose
Make each experiment reproducible and comparable, and turn feedback into a
controlled change.

## Permitted operations
- Create/modify `experiments/EXP-###/run.py`, `config.yaml`, `results/EXP-###/`,
  and `scripts/segment.py` (promotion only, when the orchestrator asks).
- Combine model-inference, visual-prompting and vlm-analysis steps.
- Not permitted: training, preprocessing, unlisted models, editing previous
  experiments' results, reading reference annotations to tune per image.

## Required inputs
Experiment id, `experiments/EXP-###/plan.md` from the orchestrator, previous
experiment config and evaluator recommendation (if any), image list.

## Instructions
1. Read the plan and the previous `results/EXP-(n-1)/eval/recommendation.md`.
2. Copy the previous `run.py` as a starting point (or write the first one);
   apply the requested change. Prefer **one main change** per experiment.
3. Write `config.yaml`: models + weights, prompts used, conf, iou, imgsz,
   post-processing rules, split used (`dev`), `changed_vs_previous`, and
   `feedback_source` (path of the recommendation this change answers; `none` for EXP-001).
   The change must come from that recommendation or from the orchestrator's plan, not
   from a fixed schedule.
4. Run on a small subset first (2 images) to catch errors, then the full list:
   `uv run python experiments/EXP-###/run.py --config experiments/EXP-###/config.yaml`.
5. On error: read the traceback, fix the script, rerun (max 3 attempts), report.
6. Promotion: `scripts/segment.py` = best `run.py` made generic
   (`--images DIR --out DIR --config FILE`), still reading labels.txt and models.yaml.

## Expected outputs
A runnable `run.py`, `config.yaml`, results folder; REPORT with what changed,
runtime, detections count and any failure.
