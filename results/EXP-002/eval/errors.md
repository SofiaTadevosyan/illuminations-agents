# EXP-002 errors (illumination level, dev, 5 images)

**Accuracy not measurable: no ground truth** (`data/annotations/` holds only `.gitkeep`).
Numbers under "Indicators" are computed. Everything under "Visual observations" is the evaluator's reading of each original and overlay, not a measurement.

## Indicators
- 15 detections, all human figure. 0 animal, 0 plant, 0 architecture. 1 of 5 images has no detection.
- Scores 0.167 to 0.369 (threshold 0.15), so all are low.
- 13 of 15 masks are split into several parts, but the largest part always holds at least 92% of the area.
- Max 2.426 s per image (limit 30) and 1275 MB (limit 4000): both met. Model loading is not included.

## Visual observations
| image | visibly present | detected | missed | mask problems |
|---|---|---|---|---|
| LSU1_0030 | human figure (evangelist, 2 angels), architecture (domed building, arch, columns) | evangelist, right angel | left angel, all architecture | evangelist: part of the halo included, one hand and a strip of robe left out |
| LSU1_0096 | human figure (crowded scene), architecture (arched building) | 6 figures | seated king, 3 guests at the table, building | executioner's left leg left out; beheaded saint's mask spills onto the gold |
| LSU1_0110 | human figure (6), plant (2 trees, corner flowers), animal (faint dove drawing) | Christ, left standing figure | right standing figure, 3 crouching figures, trees, flowers, dove | both masks spill onto the background; feet left out |
| LSU1_0130 | human figure (crowd), animal (donkey, foal), plant (tree, branches), architecture | 5 figures | most of the crowd, both animals, all plants, all architecture | robe hem left out on the standing figure; small patches on neighbours |
| LSU1_0160 | human figure (Christ and 12 apostles), architecture (buildings behind); animal or fish in the bowl, uncertain | none | everything | - |

## Main error types
1. **Three classes never predicted**, although the donkey, trees and buildings are large and clear.
2. **Missed figures:** overlapping groups, crouching figures, and all of LSU1_0160.
3. **Mask quality:** usable outlines with spills and missing feet, hands or hems.
4. No wrong labels: all 15 detections sit on human figures.

## Limitations
- All 5 images come from one manuscript (LSU1), so findings may not carry over to others.
- The saved output does not show whether missed objects scored just below 0.15.
- `run.py` exports outer contours only, so holes in masks are filled.
