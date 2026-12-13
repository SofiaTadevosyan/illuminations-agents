# EXP-003: page level, lower confidence threshold

- level: page (same 6 dev images as EXP-001)
- feedback_source: results/EXP-001/eval/recommendation.md (rank 1)
- change vs EXP-001: conf 0.15 -> 0.05. Nothing else.
- hypothesis: correct objects are being cut off by the threshold, so more figures and birds appear, with some false detections.
- it helped if (evaluator's criterion): LSU1_0035 is no longer empty, and most new detections sit on a listed element with the right class.
- ground truth: none. Qualitative assessment and annotation-free indicators only.
