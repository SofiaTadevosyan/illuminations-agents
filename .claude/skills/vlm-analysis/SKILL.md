---
name: vlm-analysis
description: Use a small vision-language model (≤4B, listed in configs/models.yaml) to describe illuminations, propose which labels are present, or verify/relabel detected regions. Used by the detector.
---

# VLM analysis

## Purpose
Add semantic understanding where detectors are weak: which labels are present
on a page, and whether a detected crop really is the predicted class.

## Permitted operations
- Run VLMs from `models.yaml → families.vlm.allowed` on CPU (install with `uv sync --extra vlm`).
- Use VLM answers to choose prompts, filter or relabel model detections, or
  propose boxes that are then segmented by SAM.
- Crops of detected boxes may be sent to the VLM (this is a query, not preprocessing
  of the dataset; original images are never altered or saved modified).
- Not permitted: VLM-written masks, unlisted or > 4B models, fine-tuning.

## Required inputs
Images or `predictions.json`, labels from `configs/labels.txt`, experiment id.

## Instructions
1. Load the model with `transformers` (`AutoProcessor`, `AutoModelForVision2Seq`
   or the model card's class), `device="cpu"`, `torch_dtype=float32`.
2. Page-level labels — prompt: "Which of these elements appear in this Armenian
   manuscript illumination? Answer with a comma-separated subset of: {labels}".
   Parse only names that exist in labels.txt.
3. Region verification — for each detection crop: "Is this a {class}? Answer yes or no."
   Keep, drop or relabel according to a rule fixed before the run.
4. Save raw answers to `results/EXP-###/vlm_answers.jsonl` and log time per query.
5. Store prompt templates in `prompts/vlm/*.txt` so they can be edited between experiments.

## Expected outputs
`vlm_answers.jsonl`, updated predictions (new file, never overwrite a previous
experiment), REPORT with agreement rate between VLM and detector and runtime cost.
