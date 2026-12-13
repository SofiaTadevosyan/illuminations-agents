---
name: model-inference
description: Run permitted lightweight pretrained models (YOLO, YOLOE with text prompts, SAM/MobileSAM/FastSAM refinement) on manuscript images and save COCO-style predictions and overlays. Used by the detector.
---

# Model inference

## Purpose
Produce class labels, boxes and masks with pretrained models, reading the
vocabulary from `configs/labels.txt` and the allowed models from `configs/models.yaml`.

## Permitted operations
- Load weights listed in `configs/models.yaml` (ultralytics downloads them).
- Write/modify scripts in `scripts/` and `experiments/EXP-###/`; write `results/EXP-###/`.
- Post-process model outputs: confidence/IoU thresholds, NMS, class mapping,
  SAM refinement of model boxes, mask-to-polygon conversion.
- Not permitted: training (`.train()`, `.tune()`), image preprocessing, masks
  or boxes not produced by a model, unlisted models.

## Required inputs
Image list (the `dev` split of `data/splits.json` unless told otherwise), experiment id,
model choice and thresholds (defaults in `configs/models.yaml`).

## Instructions
1. Load labels (ignore `#` lines; first name before `|` is the class, the rest are synonyms):
   ```python
   rows = [l.strip() for l in open("configs/labels.txt") if l.strip() and not l.startswith("#")]
   classes = [r.split("|")[0].strip() for r in rows]
   prompts = {r.split("|")[0].strip(): [s.strip() for s in r.split("|")] for r in rows}
   ```
2. Check the requested weights are in `models.yaml → families.*.allowed`; stop otherwise.
3. YOLOE text prompts:
   ```python
   from ultralytics import YOLOE
   m = YOLOE(w); m.set_classes(classes, m.get_text_pe(classes))
   r = m.predict(img, conf=conf, iou=iou, imgsz=imgsz, device="cpu", retina_masks=True)[0]
   ```
   (If synonyms are used as separate prompts, map their predictions back to the class.)
4. Closed-vocabulary YOLO: keep only COCO classes that map to a label (e.g. person → human figure) and log the mapping.
5. SAM refinement: `from ultralytics import SAM; SAM("mobile_sam.pt")(img, bboxes=boxes)`;
   keep the detector's class and score for each refined mask.
6. Save `results/EXP-###/predictions.json` in COCO format (images, categories in
   labels.txt order with id = index+1, annotations with bbox [x,y,w,h], polygon
   segmentation, score, `model` field), overlays in `results/EXP-###/overlays/`.
7. Measure cost per image in `results/EXP-###/run_log.csv` (image_id, seconds, peak_rss_mb):
   ```python
   import time, psutil; proc = psutil.Process(); t0 = time.perf_counter()
   ...  # inference for one image
   secs = time.perf_counter() - t0; peak = max(peak, proc.memory_info().rss / 2**20)
   ```
8. If the orchestrator asks for pre-annotations, copy predictions to
   `data/pre_annotations/EXP-###/predictions.json` (never to `data/annotations/`).

## Expected outputs
predictions.json, overlays, run_log.csv, the script used; REPORT with number of
detections per class and mean seconds per image.
