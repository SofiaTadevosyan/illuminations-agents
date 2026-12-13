# Manual correction of pre-annotations → verified ground truth

**Status (2026-12-13): `data/annotations/` is empty. No ground truth exists.** Every quality
statement in this repository is therefore a visual judgement. This guide shows how a **human**
turns the model pre-annotations into ground truth, so that mask AP@50, recall and F1 can be measured.

Agents may not do this step. Claude Code is denied writes to `data/annotations/` (see
`.claude/settings.json`), and AGENTS.md rules 2 and 4 forbid agents from drawing masks or from
editing ground truth.

## 1. What to start from

| split | images | start from | add from |
|---|---|---|---|
| dev, illumination level (5, LSU1) | LSU1_0030, 0096, 0110, 0130, 0160 | `data/pre_annotations/EXP-004/predictions.json` (= final pipeline) | correct EXP-007 non-figure detections (see below) |
| dev, page level (6) | LSU1_0010, 0035, 0197, LSU17_0004, LSU29_0007, LSU36_0009 | `data/pre_annotations/EXP-005/predictions.json` (= final pipeline) | correct EXP-007 non-figure detections |
| eval (5, LSU170-766) | LSU170-766_0006, 0007, 0016, 0020, 0021 | `data/pre_annotations/FINAL-eval/predictions.json` | — |

EXP-007 detections the evaluator judged correct, to copy across (ids refer to
`data/pre_annotations/EXP-007/predictions.json`): **9, 22, 29, 39, 40, 41, 42, 54, 56, 57, 59, 74, 75**
(architecture, trees, donkey and foal, ink creature). Ids 9, 42 and 59 are partial and must be
extended to the whole building.

The evaluator also listed concrete edits for each file. Apply them, then look for anything else
that was missed:

- **EXP-004** (`results/EXP-004/eval/recommendation.md`, "Starting point for human correction"):
  delete id 5; split ids 27, 29, 36; decide ids 4 and 6; add architecture, animals and trees by hand.
- **EXP-005** (`results/EXP-005/eval/recommendation.md`, section c): keep all 11; extend crowns on
  ids 2, 3, 4, 6, 7; separate ids 10/11; add the peacock's legs and tail to id 1; add the 8th king
  (LSU1_0035), the birds, trees and arcade (LSU1_0010), the building (LSU1_0197), and the birds in LSU29_0007.
- **FINAL-eval** (`results/FINAL-eval/eval/recommendation.md`, step 1): delete ids 17, 19; cut the
  net out of id 16; split id 9; complete id 12; add the missed figures, the column and room (0007),
  the trees (0007, 0021) and the zoomorphic initial (0021).

Use `results/<EXP>/eval/viz/*.jpg` (numbered outlines, local only and not published) to find each id.

## 2. Before you start

1. Decide the open labelling-policy questions in
   [`ANNOTATION_GUIDELINES.md`](ANNOTATION_GUIDELINES.md#open-labelling-policy-questions-must-be-decided-before-ground-truth-is-final)
   and write the decisions down there.
2. Make sure the images exist locally (`data/images/`, see README, *Reproduce → data*). The
   pre-annotation polygons are in original-resolution pixels of exactly these files. Check
   `sha256` against `data/metadata.csv`.

## 3. Correct in an annotation tool

Any tool that imports and exports **COCO instance segmentation with polygons** works, for example
CVAT (import as *COCO 1.0*) or Label Studio (COCO import through its converter).

1. Copy the pre-annotation file to a working folder **outside** `data/annotations/`, for example
   `work/annotations/dev_page.json`, so the originals stay untouched (they document what the model produced).
2. Import the images and the copy. Check that the categories are exactly
   `human figure, animal, plant, architecture` with ids 1-4.
3. For each image, following the annotation rules:
   - **delete** false positives (text, boats, rocks, tables, page strips);
   - **relabel** wrong classes;
   - **split** merged instances and **merge** duplicates;
   - **edit vertices** so each polygon follows the painted outline (crowns, feet, tails);
   - **add** every missed instance as a new polygon.
4. Export as COCO. Check `file_name` (`data/images/<MS>/<image_id>.jpg`), width and height against
   `data/metadata.csv`, because some tools rewrite paths.

## 4. Record and publish the ground truth (human only)

1. Name the files by split and level, for example `data/annotations/dev_page.json`,
   `data/annotations/dev_illumination.json`, `data/annotations/eval.json`.
2. Set `info` to say who verified it, when, and from which pre-annotation file it was derived.
3. Copy them into `data/annotations/` **in your own shell, not through Claude Code**.
4. Add a short entry to `logs/orchestrator_log.md` (or ask the orchestrator to do it) stating
   which images are now covered.

## 5. After ground truth exists

- `uv run python scripts/eval/validate.py EXP-005` now reports ground-truth files and checks
  classes and geometry.
- `scripts/eval/evaluate.py` **deliberately stops** when `data/annotations/` is not empty: COCO mask
  AP scoring is **not implemented yet**. Ask the orchestrator to delegate the scoring step
  (pycocotools mask AP@50 and AP@50:95, P/R/F1 at IoU 0.5) to the `evaluator`. Then re-score all
  experiments on `dev`, and score `scripts/segment.py` once on `eval`. Do not tune anything on `eval`.
- Only then can the acceptance criteria in `configs/experiment.yaml` be checked
  (mask_AP50 ≥ 0.40, recall@50 ≥ 0.50, F1@50 ≥ 0.45).

## Caveats

- Correcting model output can bias ground truth towards the model (anchoring). Check every image
  for objects the model did not propose, not only the existing polygons.
- One annotator gives no agreement estimate. If possible, have a second person review the dev set.
