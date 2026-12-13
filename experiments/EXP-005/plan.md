# EXP-005: page level, synonym prompts

- level: page (same 6 dev images as EXP-001 / EXP-003)
- feedback_source: results/EXP-003/eval/recommendation.md (rank 1)
- change vs EXP-001: EXP-004 synonym prompts mapped to the four labels, with per-label NMS (IoU 0.5). conf stays at 0.15 (EXP-003's 0.05 is not carried over).
- model: yoloe-26s-seg.pt (permitted in configs/models.yaml, family yoloe)
- hypothesis: `person` scores higher than `human figure` on the kings, as it did on the illumination images.
- it helped if (evaluator's criterion): at least 6 of the 8 kings in LSU1_0035 are found, the right-hand fisherman in LSU1_0197 is labelled `human figure`, and no mask covers a block of text.
- overlays: written to results/EXP-005/overlays/ right after each image is processed (live view).
- ground truth: none. Qualitative assessment and annotation-free indicators only.
