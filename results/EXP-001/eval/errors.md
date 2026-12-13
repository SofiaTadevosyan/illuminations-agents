# EXP-001 errors (page level, dev, 6 images)

**Accuracy not measurable: no ground truth** (`data/annotations/` holds only `.gitkeep`).
Numbers under "Indicators" are computed. Everything under "Visual observations" is the evaluator's reading of each original and overlay, not a measurement.

## Indicators
- 4 detections: 2 human figure, 2 animal, 0 plant, 0 architecture. 4 of 6 images have no detection.
- Scores 0.155 to 0.354 (threshold 0.15), so all are low.
- Max 2.487 s per image (limit 30) and 1293 MB (limit 4000): both met. Model loading is not included.

## Visual observations
| image | visibly present | detected | missed | wrong label / mask |
|---|---|---|---|---|
| LSU1_0010 | animal (peacock, smaller birds), plant (trees, corner sprays), architecture (canon-table arcade) | peacock | all smaller birds, all plants, the arcade | peacock mask good on the body; legs and the tail below the beam are left out |
| LSU1_0035 | human figure (8 enthroned kings) | none | all 8 kings | - |
| LSU1_0197 | human figure (3), architecture (red building or door), plant-like ornament | 3 figures outlined, 2 labelled correctly | building, ornament | right-hand fisherman labelled `animal` (0.27); his mask and his neighbour's overlap |
| LSU17_0004 | animal (crude ink creature; class uncertain) | none | the creature | - |
| LSU29_0007 | animal (2 birds in the headpiece, 2 bird-shaped initials); arched headpiece, class uncertain | none | all birds | - |
| LSU36_0009 | plant-like ornament only, class uncertain | none | ornament, if it counts as plant | - |

## Main error types
1. **Missed objects.** Size alone does not explain this: the kings in LSU1_0035 are large and clear, and about as big as figures found elsewhere.
2. **Classes never predicted:** plant and architecture.
3. **Wrong label:** one human figure called `animal`.
4. No detection falls on text.

## Limitations
- Whether missed objects scored just below 0.15 or were not proposed at all cannot be told from the saved output.
- Whether ornament counts as `plant`, and headpieces as `architecture`, is not defined in `configs/labels.txt`.
- `run.py` exports outer contours only, so holes in masks are filled.
