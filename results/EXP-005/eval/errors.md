# EXP-005 errors (page level, dev, 6 images), compared with EXP-001 and EXP-003

**Accuracy not measurable: no ground truth** (`data/annotations/` is empty).
"Indicators" are computed. "Visual judgement" is one reviewer's reading of each original and overlay, not a measurement.
Numbered outlines are in `viz/`; numbers are annotation ids in `predictions.json`.
Prediction-vs-prediction matching (mask IoU, not accuracy) is in `compare_EXP-001.json` and `compare_EXP-003.json`.

## Verdict on "it helped if" (EXP-003 recommendation rank 1): met
- At least 6 of 8 kings in LSU1_0035: **met**, 7 of 8 (ids 2 to 8, one per king, no duplicates). The missed king is the faded one at bottom right.
- Right-hand fisherman in LSU1_0197 labelled `human figure`: **met**. Id 10 (0.42, prompt `person`) has the same mask as EXP-001's `animal` detection (mask IoU 0.90).
- No mask covers a block of text: **met**. No detection falls on text. LSU17_0004, LSU29_0007 and LSU36_0009 have no detections.

The detector's claims are confirmed: 11 detections, 7 of 8 kings, the fisherman fixed. The EXP-001 "animal" on LSU1_0197 is not a lost object: it is the same mask, now labelled `human figure`.

## Only the stated change was made
- `run.py` is shared by EXP-005 and EXP-006 and differs from EXP-004's only in the optional `label_min_score` filter (empty here) and the live overlay/run_log writing. Timing excludes overlay writing.
- The config differs from EXP-001 only in the prompts and `label_nms_iou` 0.5. Per-label NMS removed 0 detections.
- All 4 EXP-001 detections are kept (mask IoU 0.90 to 1.0). One is relabelled from animal to human figure.

## Indicators
| | EXP-001 | EXP-003 | EXP-005 |
|---|---|---|---|
| conf | 0.15 | 0.05 | 0.15 |
| detections | 4 | 13 | 11 |
| images without detections | 4 of 6 | 0 of 6 | 3 of 6 |
| human figure / animal / plant / architecture | 2 / 2 / 0 / 0 | 5 / 6 / 0 / 2 | 10 / 1 / 0 / 0 |
| mean score | low (0.155 to 0.354) | - | 0.379 (0.155 to 0.782) |
| max s per image (limit 30) | 2.487 | 1.871 | 5.611, met |
| peak memory MB (limit 4000) | 1293 | 1288 | 1303, met |

All 10 figures come from the prompt `person`. The only animal is the EXP-001 peacock, from the prompt `animal`.

## Visual judgement of all 11 detections
| judgement | count | ids |
|---|---|---|
| correct element and label | 11 | 1 (peacock, LSU1_0010); 2 to 8 (kings, LSU1_0035); 9, 10, 11 (Christ and fishermen, LSU1_0197) |
| wrong label / merged / false / on text | 0 | - |

"Correct" means element and label, not a clean outline:
- Crowns are cut off on ids 2, 3, 4, 6 and missed entirely on id 7. Only ids 5 and 8 include the crown.
- Ids 10 and 11 overlap. Id 10's mask is ragged around the head and takes in part of the left fisherman's arm.
- The peacock mask still leaves out legs and the tail below the beam (as in EXP-001).

## Compared with EXP-003 (conf 0.05)
- All 3 kings from EXP-003 are kept, now at 0.39 to 0.49 instead of about 0.07. The prompt `person` scores the same figures 5 to 7 times higher.
- EXP-003's 6 wrong, merged or false detections (ids 2, 3, 10, 11, 12, 13: text pages, headpieces, the number table) are gone.
- Lost compared with EXP-003: nothing judged correct.

## Still missed
- 1 king (faded, bottom right of LSU1_0035).
- All birds except the peacock (4 partridges and a heron in LSU1_0010, the magpie, the bird on the right; 2 birds and 2 bird initials in LSU29_0007). The `bird` prompt fires on none of them at 0.15.
- All plants and architecture: trees and sprays in LSU1_0010, the canon-table arcade, the red door or building in LSU1_0197, headpiece and marginal ornaments (whether these count as plant or architecture is still undefined in `configs/labels.txt`).
- The ink creature in LSU17_0004.

## Time
Per-image time is about 2 times EXP-001/EXP-003 (mean 3.65 s vs 1.63 s). Run settings and code path of `predict` are the same, and the smoke run on the same images gave different times (LSU1_0010: 3.68 s vs 2.61 s), so this is most likely session load or Drive I/O (the timed block includes reading the image). It does not affect the criterion: the maximum, 5.6 s, is 5 times under the 30 s limit.

## Limitations
- 6 images, one reviewer, no ground truth. 3 of 6 pages have no detection at all.
- The class scope for ornaments and headpieces is not defined, so "missed" plants and architecture on those pages are uncertain.
