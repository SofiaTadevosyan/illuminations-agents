# EXP-007: hybrid — YOLOE for human figures, Florence-2 grounding + MobileSAM for animal/plant/architecture

- level: both tracks, the same 11 dev images as EXP-004 (5 illumination) and EXP-005 (6 page). The eval split is not touched.
- feedback_source: results/EXP-006/eval/recommendation.md (rank 1), confirmed by results/FINAL-eval/eval/recommendation.md (rank 2)
- change vs EXP-004/EXP-005 (current best, = scripts/segment.py):
  - human figure: unchanged. yoloe-26s-seg.pt, prompts [human figure, person], conf 0.15, iou 0.5, imgsz 1024, per-label NMS 0.5.
  - animal / plant / architecture: YOLOE no longer used. microsoft/Florence-2-base phrase grounding gives boxes, mobile_sam.pt turns each box into a mask, and the phrase is mapped back to its label in configs/labels.txt.
- models: yoloe-26s-seg.pt (yoloe), microsoft/Florence-2-base (vlm), mobile_sam.pt (sam), all listed in configs/models.yaml.
- hypothesis: grounding with concrete nouns finds the donkey, buildings, columns and trees that YOLOE text prompts never proposed (EXP-002..006), without the page-wide boxes from EXP-006.
- it helped if (from the evaluator's criteria):
  - architecture and animal are each found on at least one listed element (the LSU1_0130 donkey, buildings and columns);
  - correct new non-figure detections outnumber wrong or merged ones;
  - no box covers most of the page or a text block;
  - human-figure results stay identical to EXP-004/005;
  - time ≤ 30 s/img and peak memory ≤ 4000 MB.
- overlays: written to results/EXP-007/overlays/ right after each image is processed (live view).
- ground truth: none. Qualitative assessment and annotation-free indicators only.
