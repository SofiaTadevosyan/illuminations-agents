# EXP-004 recommendation (illumination level)

Accuracy not measurable: no ground truth. Human figures improved clearly by visual judgement. Animal and architecture are still at zero after two experiments. If changes 1 and 2 also fail, YOLOE text prompts are probably near their limit for those classes.

## 1. Lower the threshold to 0.05 for animal, plant and architecture only (next experiment)
- **How:** keep the EXP-004 prompts. Run YOLOE at `conf` 0.05, then drop `human figure` detections below 0.15. This is post-processing, set in the config and logged.
- **Why:** the saved output does not show whether the donkey, trees and buildings score just below 0.15. This tests that without adding weak figure detections.
- **It helped if:** animal and architecture are each found on at least one element listed in `results/EXP-002/eval/errors.md`, correct new detections outnumber the rest, and all 34 figures are kept.
- **Risk:** on the page-level images, 0.05 brought large masks over text.

## 2. Propose animal and architecture regions with `microsoft/Florence-2-base`, then segment them with `mobile_sam.pt`
Expected effect: finds buildings and the donkey if YOLOE does not propose them at all. Slower, so check time and memory. Keep YOLOE for human figures.

## 3. Refine the YOLOE boxes with `mobile_sam.pt`
Expected effect: cleaner outlines with fewer spills. It cannot split boxes that cover several people.

## Starting point for human correction: EXP-004
It keeps all 15 EXP-002 figures and adds 16 correct detections. Delete id 5, split ids 27, 29 and 36, and decide on ids 4 and 6. Architecture, animals and trees must be added by hand.
