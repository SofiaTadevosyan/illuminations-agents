---
name: annotation-validation
description: Validate reference annotations and prediction files (format, class names against configs/labels.txt, geometry, image matching) before any scoring, without modifying them. Used by the evaluator.
---

# Annotation validation

## Purpose
Make sure references and predictions are well-formed and comparable, so metrics mean something.

## Permitted operations
- Read `data/annotations/`, `data/examples/`, `results/EXP-###/predictions.json`, `configs/labels.txt`.
- Write `scripts/eval/validate.py` and `results/EXP-###/eval/validation.json`.
- Not permitted: fixing, filtering or renaming anything in annotations or
  predictions. Problems are reported, not corrected.

## Required inputs
Path to the annotation file(s), path to predictions, labels file.

## Instructions
0. Ground truth = `data/annotations/` only (verified). `data/pre_annotations/` is model
   output: validate it like predictions, never as ground truth.
1. Detect the format: COCO JSON, YOLO-seg txt, LabelMe/VIA JSON, or the format of
   `data/examples/` (if unknown, describe it and ask the orchestrator for the reference example).
2. Load classes from `configs/labels.txt` (first name before `|`, ignore `#`).
3. Check: every category name exists in labels.txt (report unknown names and
   a possible mapping, but do not apply it); boxes inside the image and w,h > 0;
   polygons ≥ 3 points and non-zero area; image ids match files in `data/images/`;
   no duplicate annotation ids; scores in [0,1] for predictions.
4. Count objects per class in references vs predictions.

## Expected outputs
`validation.json` (`valid: bool`, errors, warnings, counts per class); REPORT
stating whether scoring can proceed.
