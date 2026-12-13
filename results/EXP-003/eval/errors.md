# EXP-003 errors (page level, dev, 6 images), compared with EXP-001

**Accuracy not measurable: no ground truth** (`data/annotations/` holds only `.gitkeep`).
"Indicators" are computed. "Visual judgement" is one reviewer's reading of each original and overlay, not a measurement.
Numbered outlines are in `viz/`; numbers are annotation ids in `predictions.json`.

## Verdict on "it helped if": partly met
- LSU1_0035 is no longer empty: **met** (3 of 8 kings found, all scoring about 0.07).
- Most new detections sit on a listed element with the right class: **not met** (3 of 9).

## Only the stated change was made
- `run.py` is identical in both experiments. The configs differ only in `conf` 0.15 -> 0.05, plus the experiment name and notes.
- All 4 EXP-001 detections are kept, with identical masks. None lost, none relabelled.

## Indicators
| | EXP-001 | EXP-003 |
|---|---|---|
| detections | 4 | 13 |
| images without detections | 4 of 6 | 0 of 6 |
| human figure / animal / plant / architecture | 2 / 2 / 0 / 0 | 5 / 6 / 0 / 2 |
| max seconds per image (limit 30) | 2.487 | 1.871, met |
| peak memory MB (limit 4000) | 1293 | 1288, met |

Model loading is not included in the times.

## Visual judgement of the 9 new detections
| judgement | count | ids |
|---|---|---|
| correct element and label | 3 | 4, 5, 6 (kings, LSU1_0035; id 5 cuts off the crown) |
| wrong label | 1 | 3 (`animal` over the canon-table headpiece, LSU1_0010) |
| merged objects | 3 | 2 (`architecture`: lower arcade with the number table, a tree and a bird, LSU1_0010); 11 and 12 (`animal`: nested boxes over headpiece, birds and text, LSU29_0007) |
| false detection | 2 | 10 (`animal`: most of a text page, LSU17_0004); 13 (`architecture`: upper page with text, LSU36_0009) |
| unclear | 0 | - |

Judging the merged cases leniently (they do contain an object of the named class) would give 6 of 9; the masks would still need redrawing.

## What improved, what got worse
- Better: 3 kings found.
- Worse: 6 large masks covering text or several objects. EXP-001 had none on text.
- Unchanged: the right-hand fisherman in LSU1_0197 is still called `animal`; no `plant` found; 5 kings and the smaller birds still missed.
- The kings score 0.07 and some false detections score 0.11, so no single threshold separates them.
