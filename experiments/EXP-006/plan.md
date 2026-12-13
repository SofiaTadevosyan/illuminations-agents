# EXP-006: illumination level, per-label confidence

- level: illumination (same 5 dev images as EXP-002 / EXP-004)
- feedback_source: results/EXP-004/eval/recommendation.md (rank 1)
- change vs EXP-004: YOLOE predict conf 0.15 -> 0.05, then post-filter `human figure` detections below 0.15 (animal/plant/architecture kept down to 0.05). Prompts and per-label NMS unchanged. The filter is post-processing; record it in config.yaml and the run log.
- model: yoloe-26s-seg.pt (permitted in configs/models.yaml, family yoloe)
- hypothesis: the donkey, trees and buildings score just below 0.15 and are being cut off.
- it helped if (evaluator's criterion): animal and architecture are each found on at least one element listed in results/EXP-002/eval/errors.md, correct new detections outnumber the rest, and all 34 figures are kept.
- if it fails: YOLOE text prompts are probably at their limit for these classes. Next is rank 2 (Florence-2-base proposals + mobile_sam.pt).
- overlays: written to results/EXP-006/overlays/ right after each image is processed (live view).
- ground truth: none. Qualitative assessment and annotation-free indicators only.
