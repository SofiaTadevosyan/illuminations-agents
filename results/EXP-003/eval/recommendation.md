# EXP-003 recommendation (page level)

Accuracy not measurable: no ground truth. Changing `conf` alone has little left to give: at 0.05 the correct kings score lower than some false detections. Prompts are still untested on this track, so it is too early to call it exhausted.

## 1. Use the EXP-004 synonym prompts, with `conf` back at 0.15 (next experiment)
- **How:** reuse `experiments/EXP-004/run.py` and its `prompts` and `label_nms_iou` on the 6 page-level images. Compared with EXP-001, the prompts (with their per-label NMS) are the only change.
- **Why:** on the illumination images, the prompt `person` scored higher than `human figure` on the same figures. The kings may benefit in the same way. This is a hypothesis.
- **It helped if:** at least 6 of the 8 kings in LSU1_0035 are found, the right-hand fisherman in LSU1_0197 is labelled `human figure`, and no mask covers a block of text.

## 2. Raise `imgsz` from 1024 to 1536
Expected effect: smaller birds in LSU1_0010 become detectable. The model resizes internally, so this is not preprocessing.

## 3. Refine boxes with `mobile_sam.pt`
Expected effect: cleaner outlines on correct boxes. It cannot fix boxes drawn around text, so it comes last.

## Starting point for human correction: EXP-003
Keep the 7 usable masks (relabel id 8 as `human figure`) and delete ids 2, 3, 10, 11, 12 and 13. That gives 3 more kings than EXP-001. Many objects must still be added by hand.
