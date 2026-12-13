# EXP-005 recommendation (page level), end of the 6-experiment budget

Accuracy not measurable: no ground truth. On visual judgement EXP-005 is the best page-level result so far: 11 of 11 detections sit on the right element with the right label, 7 of 8 kings are found, and nothing falls on text. The stated success criterion is met.

## (a) Candidate to promote to `scripts/segment.py`: the EXP-004 / EXP-005 configuration
- `yoloe-26s-seg.pt`, prompts `{human figure: [human figure, person], animal: [animal, horse, bird], plant: [plant, tree, flower], architecture: [architecture, building, column]}`, per-label NMS 0.5, `conf` 0.15, `imgsz` 1024, no `label_min_score`.
- EXP-004 (illumination level) and EXP-005 (page level) use this same configuration, so one pipeline serves both tracks.
- Why not EXP-003: its `conf` 0.05 brought 6 wrong or merged masks over text and headpieces. Why not EXP-001: it misses all 8 kings and calls a fisherman `animal`.
- Time (max 5.6 s) and memory (1303 MB) are well within limits. Accuracy acceptance cannot be checked.

## (b) Next experiments if the user extends the budget (ranked)
1. **Florence-2-base region proposals + `mobile_sam.pt` for animal, plant and architecture; keep YOLOE for human figures.** Florence-2 `<OD>` or `<CAPTION_TO_PHRASE_GROUNDING>` with "bird", "tree", "building", "arcade" gives boxes; MobileSAM turns them into masks. Expected effect: the birds, trees and arcade in LSU1_0010 and the building in LSU1_0197, which YOLOE misses at 0.15 and only merges at 0.05 (EXP-003, EXP-006). It helped if at least 3 of the 6 birds in LSU1_0010 are found, no mask covers text, and time stays under 30 s per image.
2. **Refine the YOLOE human-figure boxes with `mobile_sam.pt`** (box prompts, slightly enlarged boxes, e.g. +10% at the top). Post-processing only. Expected effect: crowns included on the kings (ids 2, 3, 4, 6, 7 now cut), less overlap between ids 10 and 11.
3. **`imgsz` 1536** (the model resizes internally; this is not preprocessing). Expected effect: small birds and the faded 8th king may reach 0.15. Check time.

## (c) Starting point for human correction: `data/pre_annotations/EXP-005/predictions.json`
(identical to `results/EXP-005/predictions.json`)
- Keep all 11. Extend crowns on ids 2, 3, 4, 6, 7; clean up the overlap between ids 10 and 11; add the peacock's legs and tail to id 1.
- Add by hand: the 8th king (LSU1_0035), the birds, trees and arcade (LSU1_0010), the building (LSU1_0197), the birds in LSU29_0007 and the creature in LSU17_0004.
- First define in `configs/labels.txt` (human decision) whether marginal ornaments count as `plant` and headpieces as `architecture`. Without that, page-level ground truth is ambiguous.
- This beats EXP-003 as a start: no deletions needed, versus 6 in EXP-003.
