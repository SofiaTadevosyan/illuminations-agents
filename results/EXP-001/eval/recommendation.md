# EXP-001 recommendation (page level)

Baseline, so there is no earlier experiment to compare with. Accuracy not measurable: no ground truth.

## 1. Lower `conf` from 0.15 to 0.05 (next experiment; change nothing else)
- **Why:** 4 of 6 images are empty, the correct peacock scored only 0.155, and no detection falls on text.
- **Expected effect:** more figures and birds found, at the cost of some false detections. This is a hypothesis: the scores of the missed objects were not saved.
- **How it will be judged:** visual check against the table in `errors.md`. It helped if LSU1_0035 is no longer empty and more of the new detections sit on a listed element with the right class than on anything else (text, parchment, wrong class).
- **If LSU1_0035 stays empty:** the threshold is not the cause there; go to 2.

## 2. Add concrete synonym prompts, mapped back to the four labels
The same change as EXP-002 recommendation 1. Expected effect: plant and architecture start to appear, and fewer figures are called `animal`.

## 3. Raise `imgsz` from 1024 to 1536
Expected effect: small birds in LSU1_0010 become detectable. The model resizes internally, so this is not preprocessing. Time has ample room (2.5 s against 30 s).

## Not feasible now
Visual prompts: `data/examples/` has no exemplars, and boxes may not be hand-drawn.
