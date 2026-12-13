# Demo 3: Baseline segmentation EXP-D01 (detector → evaluator)

> **Presenter notes (not pasted)**
> - Duration: about 6-10 min (two delegations). The model run itself takes about 10-30 s for 3 images on
>   CPU, after a one-time model load. Most of the time is agent reasoning.
> - **Start the notebook watcher before pasting** (`notebooks/live_demo.ipynb`, section 3,
>   `watch("EXP-D01")`). Overlays appear in `results/EXP-D01/overlays/` one by one as each image finishes.
> - Baseline = the defaults of `configs/models.yaml` with the four label names as the only text prompts.
>   These are the settings of the historical EXP-001/EXP-002, so on the same weights and library
>   versions the detections are expected to match the historical ones for these 3 images. The notebook
>   (section 6) shows the historical overlays for comparison. Do not promise this before it is seen.
> - Point out the *Critères* block: the evaluator's next recommendation is unknown at this point, and
>   stage 4 depends on it.
> - Point to mention: `scripts/eval/evaluate.py` routes every `EXP-D*` id to the separate, git-ignored
>   demonstration leaderboard `results/demo_leaderboard.csv`. The historical `results/leaderboard.csv`
>   is never touched (checked in `docs/LIVE_DEMONSTRATION.md`, step 6).

## Prompt to paste

~~~~markdown
DEMO STAGE 3/5: baseline experiment EXP-D01, then its evaluation

**P: Problématique / Public**
We need a reference point: what does the simplest permitted pipeline find on our three images?
The detector runs the baseline; the evaluator judges it and ranks the next change. The audience will
watch the overlays appear live, then read the evaluator's recommendation, which decides stage 4.

**R: Ressources**
- Experiment id: EXP-D01 (demonstration). Write only to experiments/EXP-D01/ and results/EXP-D01/.
  Never write to experiments/EXP-00*/, results/EXP-00*/, results/FINAL-eval/, data/pre_annotations/,
  scripts/segment_config.yaml or data/annotations/.
- Images (dev split, in this order): data/images/LSU1/LSU1_0035.jpg, data/images/LSU1/LSU1_0197.jpg,
  data/images/LSU1/LSU1_0130.jpg.
- Model and settings = defaults of configs/models.yaml: yoloe-26s-seg.pt (family yoloe), conf 0.15,
  iou 0.5, imgsz 1024, device cpu. Text prompts = exactly the four lines of configs/labels.txt, one
  prompt per label. No synonyms, no other model.
- Pipeline code to reuse (do not copy it): scripts/segment.py accepts --config, --images and --out,
  writes predictions.json, run_log.csv and overlays/<image_id>.jpg immediately after each image, and
  writes no pre-annotations unless --pre-annotations is given. Its config format is
  scripts/segment_config.yaml. Required keys: model.{family,weights,weights_cache},
  prompts (label: [texts]), predict.{conf,iou,imgsz,device,retina_masks} (retina_masks false, as in all
  historical runs), and postprocessing.label_nms_iou: use 0.5; with one prompt per label it removes
  nothing, and run_log.csv shows that in removed_by_label_nms.
  Weights: model.weights_cache null → <repo>/.weights/ (already cached).
- Evaluator tools: scripts/eval/validate.py, scripts/eval/evaluate.py, scripts/eval/error_analysis.py
  (each takes the experiment id). For EXP-D* ids, evaluate.py writes the leaderboard row to the
  separate demonstration leaderboard results/demo_leaderboard.csv. results/leaderboard.csv (historical
  study) must not change.
- No verified ground truth exists (data/annotations/ is empty).

**E: Exemples**
- Plan format: experiments/EXP-005/plan.md.
- Config format: scripts/segment_config.yaml.
- Evaluation format: results/EXP-002/eval/errors.md (table: image | visibly present | detected |
  missed | mask problems) and results/EXP-005/eval/recommendation.md (ranked, each with Why /
  Expected effect / "It helped if").

**C: Critères de réussite**
- Measurable: predictions.json valid (validate.py: valid=True); 3 overlays; time ≤ 30 s per image and
  peak memory ≤ 4000 MB (configs/experiment.yaml).
- Separation: `git status --short` shows no modified file under experiments/EXP-00*, results/EXP-00*,
  results/FINAL-eval, data/annotations/ or data/pre_annotations/, and results/leaderboard.csv is
  unchanged; results/demo_leaderboard.csv contains the EXP-D01 row.
- Evaluation: errors.md lists, for each image, what is visibly present, detected and missed;
  recommendation.md ranks at least 2 changes, each with a pre-registered "It helped if" criterion
  that can be judged on these 3 images.
- Every quality statement is labelled as visual judgement; no accuracy number is reported.

**I: Instructions**
1. Orchestrator: write experiments/EXP-D01/plan.md (hypothesis, "change vs previous: none
   (baseline)", "feedback_source: none", images, settings, criteria above).
2. Orchestrator → detector (CLAUDE.md template; include the Resources and Criteria above):
   write experiments/EXP-D01/config.yaml (segment_config format) and a thin
   experiments/EXP-D01/run.py that calls scripts/segment.py with that config, the 3 images in the
   given order and --out results/EXP-D01; run it once; report detections per image and per class,
   s/img and peak MB.
3. Orchestrator → evaluator: validate, evaluate and run error_analysis on EXP-D01; look at the 3
   overlays and the viz images; write results/EXP-D01/eval/errors.md and
   results/EXP-D01/eval/recommendation.md. Rank the next changes using only permitted models
   (configs/models.yaml), no training, no image preprocessing, no hand-drawn boxes, CPU, ≤ 30 s/img,
   the same 3 images, and one change at a time. The evaluator may consult the historical results
   (EXP-001..007) as prior evidence, but must cite the file for every such claim.
4. Orchestrator: append to logs/orchestrator_log.md:
   `EXP-D01 | key metric: n/a (no ground truth) | measurable criteria met? | continue | evaluator rank 1: <summary>`.
5. Do not start EXP-D02 in this stage.

**S: Sortie**
For the audience, in this order: the two delegation messages (verbatim), both REPORT blocks, a
3-row table (image | detections per class | s), and the evaluator's ranked list (one line per rank)
with the path results/EXP-D01/eval/recommendation.md.
Files: experiments/EXP-D01/{plan.md,config.yaml,run.py}, results/EXP-D01/{predictions.json,run_log.csv,overlays/},
results/EXP-D01/eval/{validation.json,metrics.json,errors.md,recommendation.md,viz/},
results/demo_leaderboard.csv (EXP-D01 row).
~~~~
