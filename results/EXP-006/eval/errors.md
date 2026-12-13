# EXP-006 errors (illumination level, dev, 5 images), compared with EXP-004

**Accuracy not measurable: no ground truth** (`data/annotations/` is empty).
"Indicators" are computed. "Visual judgement" is one reviewer's reading of each original and overlay, not a measurement.
Numbered outlines are in `viz/`; numbers are annotation ids in `predictions.json`.
Prediction-vs-prediction matching (mask IoU, not accuracy) is in `compare_EXP-004.json`.

## Verdict on "it helped if" (EXP-004 recommendation rank 1): not met
- Animal found on a listed element: **not met**. The only animal (id 16, 0.12) is the red semicircular table with a jug in LSU1_0096. The donkey and foal in LSU1_0130 are still missed.
- Architecture found on a listed element: **partly, only loosely**. Id 17 (LSU1_0096, 0.061) is a rectangle over the top 47% of the page: its mask fills 100% of its box, including the blank parchment margin and 7 figures. Id 35 (LSU1_0130, 0.056) covers the whole upper register, with domes, gate tower and crowd (mask fills 91% of its box). Both contain a listed building, but neither outlines it. A corrector would have to redraw both.
- Correct new detections outnumber the rest: **not met**. 2 correct against 4 (see table).
- All 34 figures kept: **met**. 34 of 34, with identical masks (mask IoU 1.0 with EXP-004).

## Only the stated change was made
- Configs differ from EXP-004 only in `conf` 0.15 -> 0.05 and `label_min_score: {human figure: 0.15}`, plus names and notes. `run.py` differs only in that filter and the live overlay/run_log writing (timing excludes overlays).
- The filter removed 20 `human figure` detections (scores 0.052 to 0.135; 10 of them in LSU1_0130), as listed in `logs/detector.log`. Per-label NMS removed 0.
- All 37 EXP-004 detections are kept unchanged (ids shift: EXP-004 16-21 -> 19-24, 22-29 -> 27-34, 30-37 -> 36-43). There are 6 new ones.

## Indicators
| | EXP-004 | EXP-006 |
|---|---|---|
| detections | 37 | 43 |
| human figure / animal / plant / architecture | 34 / 0 / 3 / 0 | 34 / 1 / 6 / 2 |
| new detections, score range | - | 6, 0.055 to 0.118 |
| mask coverage LSU1_0096 / LSU1_0130 | - | 0.57 / 0.37 (inflated by ids 16, 17 and 35) |
| max s per image (limit 30) | 2.147 | 5.336, met |
| peak memory MB (limit 4000) | 1280 | 1280, met |

## Visual judgement of the 6 new detections
| id | image | label (prompt) | score | judgement |
|---|---|---|---|---|
| 25 | LSU1_0110 | plant (flower) | 0.102 | **correct**: crown of the left tree, a listed element. Trunk left out. |
| 26 | LSU1_0110 | plant (flower) | 0.069 | **correct**: 4th corner flower (bottom right). Thin mask (38% of its box). |
| 16 | LSU1_0096 | animal (animal) | 0.118 | **false**: the semicircular table with jug and dish. |
| 18 | LSU1_0096 | plant (flower) | 0.055 | **wrong label**: the seated king's crown. |
| 17 | LSU1_0096 | architecture (architecture) | 0.061 | **merged / coarse**: rectangle over the upper half of the page, margin included. |
| 35 | LSU1_0130 | architecture (architecture) | 0.056 | **merged / coarse**: whole upper register, buildings and crowd. |

Result: 2 correct, 2 wrong, 2 merged. This agrees with the detector's estimate ("roughly 1-2 correct, architecture coarse, donkey missed"); the independent count is 2 correct, at the top of that range.
Counting the two architecture boxes leniently (they do contain a building) gives 4 of 6, but neither mask could be kept as an annotation.

## Threshold observation (reported separately, not applied)
The new detections' scores do not separate correct from wrong: the correct ones score 0.069 and 0.102, the wrong ones 0.055 to 0.118. No single `conf` for plant, animal or architecture between 0.05 and 0.15 keeps only correct new detections. With 5 images, any per-class value chosen here would be fitted to the dev set.

## Still missed (unchanged from EXP-004)
- Donkey and foal (LSU1_0130), the right-hand tree (LSU1_0110), all clean outlines of buildings, arches and columns.
- 3 crouching figures (LSU1_0110), some apostles (LSU1_0160), part of the crowd (LSU1_0130), one guest (LSU1_0096).
- Merged figure masks: ids 32, 34 (LSU1_0130; they overlap with mask IoU 0.35) and 42 (LSU1_0160).

## Time
Mean 4.46 s vs 1.82 s per image in EXP-004 (about 2.5 times). The model, `imgsz` and `predict` call are the same. Lowering `conf` adds a few candidates to NMS and polygon export, which costs very little. Most of the gap is the session (EXP-005, at the same `conf` as EXP-004, is also about 2 times slower). The criterion is still met: maximum 5.3 s against 30 s.

## Limitations
- All 5 images come from one manuscript (LSU1). One reviewer, no ground truth.
