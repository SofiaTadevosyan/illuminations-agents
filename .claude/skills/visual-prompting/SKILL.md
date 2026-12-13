---
name: visual-prompting
description: Use YOLOE visual prompts (exemplar boxes from annotated example images) and SAM point/box prompts to find classes that text prompts miss. Used by the detector.
---

# Visual prompting

## Purpose
Exploit exemplars from `data/examples/` so the model finds visually specific
elements (e.g. stylised animals, ornamental plants, canon-table architecture) that text
prompts describe poorly.

## Permitted operations
- Read exemplar boxes from `data/examples/` (reference examples only).
- Store prompt sets in `prompts/visual/<name>.json`; write scripts and results.
- Not permitted: taking prompts from `data/annotations/` of images being evaluated
  (that is label leakage), drawing masks by hand, preprocessing images.

## Required inputs
Example image(s) with boxes and class names, target images, experiment id.

## Instructions
1. Build a prompt set: `{"refer_image": path, "bboxes": [[x1,y1,x2,y2],...], "cls": [idx,...], "classes": [...]}`
   where class names come from `configs/labels.txt`.
2. Run YOLOE with visual prompts:
   ```python
   from ultralytics import YOLOE
   from ultralytics.models.yolo.yoloe import YOLOEVPSegPredictor
   m = YOLOE("yoloe-26s-seg.pt")
   r = m.predict(target, refer_image=ps["refer_image"],
                 visual_prompts=dict(bboxes=np.array(ps["bboxes"]), cls=np.array(ps["cls"])),
                 predictor=YOLOEVPSegPredictor, conf=conf, device="cpu")
   ```
3. Optionally refine resulting boxes with SAM (see model-inference).
4. Combining with text-prompt results is allowed: merge by class with NMS and log the rule.
5. Save predictions exactly as in model-inference and record the prompt set path in
   `experiments/EXP-###/config.yaml`.

## Expected outputs
`prompts/visual/*.json`, predictions/overlays in `results/EXP-###/`; REPORT
comparing which classes gained or lost detections versus text prompts.
