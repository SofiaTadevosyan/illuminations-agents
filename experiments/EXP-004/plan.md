# EXP-004: illumination level, synonym prompts

- level: illumination (same 5 dev images as EXP-002)
- feedback_source: results/EXP-002/eval/recommendation.md (rank 1)
- change vs EXP-002: concrete synonym prompts mapped back to the four labels, with per-label NMS (IoU 0.5) after mapping. conf stays at 0.15.
- hypothesis: concrete nouns (horse, tree, building...) trigger the classes that the abstract labels never did.
- it helped if (evaluator's criterion): at least two of animal / plant / architecture are found on elements listed in results/EXP-002/eval/errors.md, and the current 15 figures are still found.
- ground truth: none. Qualitative assessment and annotation-free indicators only.
