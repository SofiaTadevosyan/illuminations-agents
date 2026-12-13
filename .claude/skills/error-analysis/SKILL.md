---
name: error-analysis
description: Analyse the errors of an experiment (missed classes, false positives, poor mask boundaries, confusions), compare with earlier experiments, and write a concrete recommendation for the next experiment. Used by the evaluator.
---

# Error analysis

## Purpose
Turn metrics into the next decision of the feedback loop.

## Permitted operations
- Read predictions, references, overlays, metrics, earlier `eval/` folders and configs.
- Write `scripts/eval/error_analysis.py`, `results/EXP-###/eval/errors.md`,
  `results/EXP-###/eval/recommendation.md`, and diagnostic images in `results/EXP-###/eval/viz/`.
- Not permitted: changing predictions, annotations or detector scripts.

## Required inputs
`metrics.json`, predictions, references, `results/leaderboard.csv`, experiment configs,
`configs/experiment.yaml`.

## Instructions
1. Classify errors: missed (FN) by class and size; false positives by class;
   class confusions (IoU ≥ 0.5 but wrong class); localisation (0.1 ≤ IoU < 0.5);
   mask quality (good box, poor mask).
   Without verified ground truth, base the analysis on annotation-free indicators and on
   visual inspection of overlays (missed figures, boxes on text, duplicate masks), and say so.
2. Inspect 3–5 worst images visually (Read the overlay and a side-by-side viz).
3. Compare with the previous and the best experiment: what improved, what got worse,
   and which acceptance criteria in `configs/experiment.yaml` are still unmet.
4. Write `recommendation.md` with at most 3 ranked, permitted changes, each with
   expected effect, e.g. "add synonyms 'nimbus' for halo", "switch SAM to sam2.1_t",
   "VLM verification for `angel`", "raise conf for `ornament` (many FP)".
   If gains are flat, say so explicitly — the orchestrator may stop.

## Expected outputs
`errors.md`, `recommendation.md`, viz images; REPORT listing the top error types
and the ranked recommendation.
