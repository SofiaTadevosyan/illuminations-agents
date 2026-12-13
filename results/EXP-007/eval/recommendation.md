# EXP-007 recommendation (last experiment of the session, budget 7 of 7)

**Accuracy not measurable: no ground truth.** EXP-007 does what EXP-002..006 could not. It finds architecture (6 correct, against 0 before) and the donkey and foal, and it keeps the human figures identical. But it **fails two hard requirements**:
- the acceptance time limit `max_seconds_per_image: 30` (max 36.9 s, 5 of 11 images over 30 s);
- the plan's own precision condition (14 correct vs 16 wrong or duplicate non-figure detections).

It also loses the peacock found in EXP-005.

## FINAL pipeline: keep the current `scripts/segment.py` (= EXP-004/005, YOLOE only)
- It is the only candidate that meets every **measurable** acceptance criterion on dev: max 5.6 s/img and 1303 MB, against limits of 30 s and 4000 MB. It met them on eval too (FINAL-eval: max 4.3 s, 1275 MB). Mask AP50, recall and F1 cannot be checked for any experiment.
- EXP-007 breaks the time criterion, and the failure is robust. It does not come from session load alone: even with YOLOE at EXP-004 speed the max is 35.7 s, and Florence-2 alone takes 30 s on LSU1_0035.
- Per class, EXP-007 is better for architecture (6 vs 0) and plant (4 correct trees vs 3 ambiguous corner flowers), and identical for human figures. For animal it is worse in precision (4 correct / 10 wrong vs 1 / 0) and loses the peacock. Accepting it would trade a hard criterion for gains that cannot be measured without ground truth.
- No EXP-007 variant has been run that meets the time limit, so none can be promoted now. Promoting an untested variant would break the "chosen through experimentation" rule.

Optional use, not as the final pipeline: `results/EXP-007/predictions.json` is a useful **pre-annotation source** for architecture and trees (ids 9, 22, 29, 39, 40, 41, 42, 54, 56, 57, 59, 74, 75). A human annotator could merge these with the EXP-005 / FINAL-eval pre-annotations when building ground truth.

## Ranked next steps for a future session
1. **Create verified ground truth (human task, unblocks everything).** Fix the class policy in `configs/labels.txt` for ornaments, headpieces and zoomorphic initials. Correct the pre-annotations and copy them to `data/annotations/`, using EXP-005 for figures and the correct EXP-007 ids above for architecture, trees, donkey and foal. Without this, choosing between EXP-004/005 and a hybrid stays a visual judgement.
2. **EXP-008 = EXP-007 made fast enough (detector).** Expected effect: Florence about 2 to 3 times faster, with max s/img under 30. It helped if the max is ≤ 30 s on all 11 dev images (with 10% margin, ≤ 27 s) and the 14 correct non-figure detections are kept. Changes:
   - Florence-2 `num_beams` 3 → 1 and `max_new_tokens` 1024 → 256 (generation settings, not preprocessing).
   - Run MobileSAM once per image with all boxes in a single call instead of one call per box (6.6 s mean now).
3. **Figure-overlap filter plus YOLOE fallback (post-processing, logged).**
   - Drop any Florence animal/plant/architecture mask with mask IoU ≥ 0.5 to a YOLOE human figure. Checked post hoc on EXP-007, this removes exactly ids 7, 19, 51, 71, 72 and 30, all judged wrong, and keeps the donkey (IoU 0.08) and foal (0.03). The count becomes 14 correct vs 10 wrong, which meets the plan condition.
   - Keep the EXP-004/005 YOLOE `animal`/`plant` detections at conf ≥ 0.15 alongside Florence, so the peacock is recovered.
   - Remaining known errors: `bird` on objects (8, 20, 27, 28) and plant on objects (53, 67). If precision is still short, verify these with `HuggingFaceTB/SmolVLM-500M-Instruct` crops, but only if time allows after step 2.

Steps 2 and 3 can be one experiment (EXP-008). If it meets the time limit and the precision condition, it becomes the candidate to replace `scripts/segment.py`. If it does not, the YOLOE-only pipeline stays final.
