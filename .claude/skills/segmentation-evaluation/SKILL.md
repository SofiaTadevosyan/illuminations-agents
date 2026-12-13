---
name: segmentation-evaluation
description: Score an experiment against verified ground truth — mask AP@50, AP@50:95, per-class results, precision/recall/F1 at IoU 0.5, mask IoU, inference time and peak memory — check acceptance criteria and update the leaderboard. Used by the evaluator.
---

# Segmentation evaluation

## Purpose
Give the orchestrator comparable numbers per experiment and a clear
"acceptance met / not met" against `configs/experiment.yaml`.

## Permitted operations
- Write/modify `scripts/eval/evaluate.py`; write `results/EXP-###/eval/metrics.json`;
  append to `results/leaderboard.csv` (or `results/demo_leaderboard.csv` for `EXP-D*` demo ids).
- Not permitted: editing predictions or ground truth, changing score thresholds after
  the fact to raise results (report a threshold sweep separately if useful), running models,
  using `data/pre_annotations/` as ground truth.

## Required inputs
`results/EXP-###/predictions.json` and `run_log.csv` (validated by annotation-validation),
verified ground truth in `data/annotations/` (COCO), `data/splits.json`,
`configs/labels.txt`, `configs/experiment.yaml`, experiment id.

## Instructions
1. Restrict ground truth and predictions to the requested split (`dev` by default).
2. **Mask AP** with pycocotools (`COCOeval(gt, dt, "segm")`): report AP@50 and
   AP@50:95, overall and per class (`eval.eval["precision"]` indexed by category).
   Also report box AP@50 (`"bbox"`) for reference.
3. **At IoU 0.5** (greedy matching per image and class, highest score first, using the
   detector's own confidence threshold): TP, FP, FN, precision, recall, F1 — per class and overall.
4. **Mask IoU**: (a) mean IoU of matched pairs, and (b) per-class pixel IoU over each
   image (union of all GT masks vs union of all predicted masks of that class), which
   **penalises missed objects**; report both, never (a) alone.
5. **Cost**: mean and max seconds per image and peak memory (MB) from `run_log.csv`.
6. Compare with `acceptance` in `configs/experiment.yaml`; output each criterion as met/not met.
7. Append to `results/leaderboard.csv` (live-demonstration ids `EXP-D*` go to
   `results/demo_leaderboard.csv` instead, never to the historical board): exp_id, split, models, mask_AP50, mask_AP50_95,
   precision, recall, F1, pixel_IoU, s_per_img, peak_mb, accepted.
8. No verified ground truth for the split: do not compute accuracy metrics. Report only
   annotation-free indicators (detections per class, mean score, mask coverage,
   overlaps, time, memory) and state "accuracy not measurable: no ground truth".

## Expected outputs
`metrics.json` (`overall`, `per_class`, `cost`, `acceptance`), updated `leaderboard.csv`;
REPORT with key metric, acceptance status and change versus the previous best experiment.
