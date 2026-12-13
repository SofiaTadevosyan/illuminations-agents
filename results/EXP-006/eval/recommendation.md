# EXP-006 recommendation (illumination level), end of the 6-experiment budget

Accuracy not measurable: no ground truth. The success criterion is **not met**: lowering `conf` to 0.05 for animal, plant and architecture brought 2 correct plants (a tree and a corner flower), 1 false animal (a table), 1 plant on a crown and 2 page-wide architecture rectangles. The donkey is still missed. Correct and wrong new detections score in the same range (0.055 to 0.118), so changing the threshold does not help. **YOLOE text prompts are at their limit for animal and architecture.** Gains are flat, so stopping is justified.

## (a) Candidate to promote to `scripts/segment.py`: EXP-004 (not EXP-006)
- Same configuration as EXP-005: `yoloe-26s-seg.pt`, synonym prompts, per-label NMS 0.5, `conf` 0.15, no `label_min_score`.
- EXP-006 adds 2 correct and 4 unusable detections to EXP-004, so a promoted pipeline should keep `conf` 0.15. One configuration (EXP-004 = EXP-005) covers both tracks.
- On visual judgement EXP-004 has 34 figures (16 of 22 new ones correct against EXP-002) and 3 plants; it has no false detections and 4 merged or duplicate ones. Time max 2.1 s (5.3 s in this session), memory 1280 MB: within limits.

## (b) Next experiments if the user extends the budget (ranked)
1. **Florence-2-base region proposals + `mobile_sam.pt` for animal, plant and architecture; keep YOLOE (EXP-004 settings) for human figures.** Prompts for Florence-2 phrase grounding, e.g. "donkey", "tree", "building", "arch", "column"; MobileSAM masks the boxes. Expected effect: the donkey and foal (LSU1_0130), both trees (LSU1_0110) and the buildings in 4 of 5 images, which YOLOE does not propose cleanly even at 0.05. It helped if the donkey and at least 3 buildings get their own box (not page-wide), the 34 figures are kept, and time stays under 30 s per image (check memory with Florence-2 + SAM + YOLOE loaded together).
2. **Refine YOLOE figure boxes with `mobile_sam.pt`.** Expected effect: fewer spills onto the gold and fewer cut hems and feet. It cannot split merged boxes (ids 32, 34, 42).
3. **Verify low-score non-figure detections with a small VLM (`HuggingFaceTB/SmolVLM-500M-Instruct`)**: crop each detection below 0.15 and ask "is this a <label>?". Expected effect: keeps the tree and flower (ids 25, 26) and drops the table-as-animal and crown-as-plant (ids 16, 18). This only helps if rank 1 is not adopted; try it after rank 1.

## (c) Starting point for human correction: `data/pre_annotations/EXP-006/predictions.json`
(identical to `results/EXP-006/predictions.json`)
- It contains everything in EXP-004 plus 2 correct plants, and the 4 bad detections are cheap to delete.
- Delete ids 16 (table as animal), 17 and 35 (page-wide architecture rectangles), and 18 (crown as plant), and id 5 (duplicate head, EXP-004 id 5).
- Split the merged figure masks 32, 34 (LSU1_0130) and 42 (LSU1_0160). Decide on ids 4 and 6 (painted heads on the capitals).
- Add by hand: donkey and foal, the right-hand tree, buildings and arches, the 3 crouching figures and the remaining apostles and crowd members.
- Have the corrected files copied into `data/annotations/` by a human. Even 5 + 6 corrected dev images would make mask AP50, recall and F1 measurable and would unblock the acceptance check.
