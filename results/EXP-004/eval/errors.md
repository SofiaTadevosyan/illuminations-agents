# EXP-004 errors (illumination level, dev, 5 images), compared with EXP-002

**Accuracy not measurable: no ground truth** (`data/annotations/` holds only `.gitkeep`).
"Indicators" are computed. "Visual judgement" is one reviewer's reading of each original and overlay, not a measurement.
Numbered outlines are in `viz/`; numbers are annotation ids in `predictions.json`.

## Verdict on "it helped if": partly met
- At least two of animal / plant / architecture found on listed elements: **not met** (only plant: 3 corner flowers in LSU1_0110).
- The 15 EXP-002 figures still found: **met** (15 of 15).

## Only the stated change was made
- Configs differ in the prompts and the per-label NMS, plus the experiment name and notes; weights, `conf`, `iou` and `imgsz` are the same. `run.py` differs only in the code for that mapping and NMS.
- The per-label NMS removed 0 detections, so the prompts explain the differences.
- The 15 kept figures have nearly the same masks (overlap with the EXP-002 mask 0.956 to 1.0; this compares two predictions, not accuracy).

## Indicators
| | EXP-002 | EXP-004 |
|---|---|---|
| detections | 15 | 37 |
| images without detections | 1 of 5 | 0 of 5 |
| human figure / animal / plant / architecture | 15 / 0 / 0 / 0 | 34 / 0 / 3 / 0 |
| max seconds per image (limit 30) | 2.426 | 2.147, met |
| peak memory MB (limit 4000) | 1275 | 1280, met |

- All 34 figures come from the prompt `person` and all 3 plants from `flower`. No saved detection comes from the other 9 prompts.
- Model loading is not included in the times.

## Visual judgement of the 22 new detections
| judgement | count | ids |
|---|---|---|
| correct element and label | 16 | 3 (LSU1_0030); 11, 13, 15 (LSU1_0096); 18, 19, 20, 21 (LSU1_0110); 28 (LSU1_0130); 30 to 35 and 37 (LSU1_0160) |
| duplicate | 1 | 5 (the evangelist's head, already inside id 1) |
| merged objects | 3 | 27 and 29 (several apostles, LSU1_0130); 36 (two apostles, LSU1_0160) |
| wrong label | 0 | - |
| false detection | 0 | - |
| unclear | 2 | 4, 6 (painted heads on the column capitals, LSU1_0030: human figure or architecture?) |

"Correct" refers to element and label, not to a clean outline: id 20 spills onto the gold and misses part of the robe, and several others cut or spill at the edges.

## Still missed
- All architecture: clear buildings, arches or columns in 4 of the 5 images (none in LSU1_0110).
- The donkey and foal in LSU1_0130, and both trees in LSU1_0110.
- 3 crouching figures in LSU1_0110, some apostles in LSU1_0160, part of the crowd in LSU1_0130, one guest in LSU1_0096.

## Limitations
All 5 images come from one manuscript (LSU1), so findings may not carry over to others.
