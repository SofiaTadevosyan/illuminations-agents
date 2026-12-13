# EXP-002 recommendation (illumination level)

Baseline, so there is no earlier experiment to compare with. Accuracy not measurable: no ground truth.

## 1. Add concrete synonym prompts, mapped back to the four labels (next experiment; keep conf 0.15 and the rest)
| label | prompts |
|---|---|
| human figure | human figure, person |
| animal | animal, horse, bird |
| plant | plant, tree, flower |
| architecture | architecture, building, column |

- **How:** keep this mapping in the experiment config. After prediction, map each prompt to its label, then run NMS per label at IoU 0.5. The model's own NMS treats synonyms as different classes and would leave duplicates. `run.py` currently stops when prompts differ from `configs/labels.txt`, so that check must compare the mapped labels instead.
- **Why:** all 15 detections are human figures, while a large donkey, trees and buildings are missed. The general words may be weak prompts.
- **Expected effect:** first detections of animal, plant and architecture. This is a hypothesis.
- **How it will be judged:** visual check against the table in `errors.md`. It helped if at least two of the three missing classes are found on elements listed there, and the 15 figures found now are still found.

## 2. Lower `conf` from 0.15 to 0.05
Expected effect: more figures in crowded scenes and in LSU1_0160, with some false detections.

## 3. Refine the YOLOE boxes with `mobile_sam.pt`
Expected effect: cleaner outlines with fewer spills. It cannot recover missed objects, so it comes after 1 and 2.

## Not feasible now
Visual prompts: `data/examples/` has no exemplars, and boxes may not be hand-drawn.
