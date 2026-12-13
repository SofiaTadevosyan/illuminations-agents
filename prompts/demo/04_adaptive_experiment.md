# Demo 4: Adaptive experiment EXP-D02, chosen by the evaluator's feedback

> **Presenter notes (not pasted)**
> - Duration: about 6-12 min. The run time depends on the change the evaluator recommends. A
>   prompt or threshold change takes seconds. A Florence-2 + MobileSAM change took about 30 s/img in
>   the historical EXP-007, so about 1.5-2 min here, and it needs the `vlm` extra and cached weights
>   (`docs/LIVE_DEMONSTRATION.md`, step 2).
> - **This prompt deliberately contains no modification.** Before pasting, open
>   `results/EXP-D01/eval/recommendation.md` (notebook section 5) and show rank 1 to the audience. After
>   the orchestrator writes `experiments/EXP-D02/plan.md`, show that its `feedback_source` line names that file.
> - Start the watcher first: `watch("EXP-D02")`.
> - If the orchestrator skips rank 1, it must give the reason (for example: needs visual exemplars,
>   but `data/examples/` is empty). Read that reason aloud. It is part of the agentic behaviour.

## Prompt to paste

~~~~markdown
DEMO STAGE 4/5: adaptive experiment EXP-D02, decided by the evaluator's feedback

**P: Problématique / Public**
The point of this stage is to show the feedback loop: the second experiment is not chosen by the
presenter but by the evaluator's ranked recommendation for EXP-D01. The audience must be able to trace
the change from recommendation → plan → run → evaluation.

**R: Ressources**
- Feedback (the only source of the change): results/EXP-D01/eval/recommendation.md, with
  results/EXP-D01/eval/errors.md as context.
- Previous run: experiments/EXP-D01/ and results/EXP-D01/.
- Experiment id: EXP-D02 (demonstration; the second and last one). Write only to
  experiments/EXP-D02/ and results/EXP-D02/; never to experiments/EXP-00*/, results/EXP-00*/,
  results/FINAL-eval/, data/pre_annotations/, scripts/segment.py, scripts/segment_config.yaml or
  data/annotations/.
- Same three images in the same order: data/images/LSU1/LSU1_0035.jpg, LSU1_0197.jpg, LSU1_0130.jpg.
- Permitted models: configs/models.yaml only (mobileclip2_b.ts is the required YOLOE text encoder).
  CPU, no training, no image preprocessing, no hand-drawn masks or boxes.
- Code you may reuse: scripts/segment.py (YOLOE text prompts) with a new config, or
  experiments/EXP-007/run.py (Florence-2 + MobileSAM pattern) adapted into experiments/EXP-D02/run.py.
  Outputs must keep the same layout: predictions.json, run_log.csv, overlays/<image_id>.jpg written
  right after each image.

**E: Exemples**
- Plan with feedback link: experiments/EXP-005/plan.md (feedback_source, change vs previous,
  "it helped if").
- Config with provenance: experiments/EXP-005/config.yaml (changed_vs_previous, feedback_source).
- Comparison output: results/EXP-005/eval/compare_EXP-001.json and results/EXP-005/eval/errors.md.

**C: Critères de réussite**
- experiments/EXP-D02/plan.md contains
  `feedback_source: results/EXP-D01/eval/recommendation.md (rank N)`, and the change equals rank N of
  that file. N = 1 unless rank 1 is infeasible under the Resources above; in that case the plan states
  why, and N is the highest feasible rank.
- Exactly one change vs EXP-D01 (as recommended); everything else identical.
- The success criterion in the plan is the evaluator's own "It helped if" text for rank N, copied verbatim.
- Measurable: valid predictions.json; 3 overlays; ≤ 30 s/img; ≤ 4000 MB.
- Evaluation: the evaluator states, per criterion of the plan, met / not met, with evidence (ids on the
  viz images), and compares EXP-D02 with EXP-D01 (error_analysis.py EXP-D02 EXP-D01).

**I: Instructions**
1. Orchestrator: read results/EXP-D01/eval/recommendation.md. Quote rank 1 (and the rank you use,
   if different) verbatim to the audience before planning.
2. Orchestrator: write experiments/EXP-D02/plan.md (hypothesis, change vs EXP-D01, feedback_source,
   copied criterion).
3. Orchestrator → detector (CLAUDE.md template): implement and run EXP-D02 exactly as planned.
   config.yaml must contain changed_vs_previous and feedback_source. If the change cannot run within
   ≤ 30 s/img, the detector must report that, not silently alter the change.
4. Orchestrator → evaluator: validate, evaluate, error_analysis EXP-D02 EXP-D01; judge each plan
   criterion on the overlays and viz images; write results/EXP-D02/eval/errors.md and
   results/EXP-D02/eval/recommendation.md. evaluate.py adds an EXP-D02 row to the demonstration
   leaderboard results/demo_leaderboard.csv; the EXP-D01 row stays, and results/leaderboard.csv
   (historical study) must not change.
5. Orchestrator: append to logs/orchestrator_log.md:
   `EXP-D02 | key metric: n/a (no ground truth) | measurable criteria met? | plan criterion met? | decision | reason (feedback_source rank N)`.
6. Do not run any further experiment (demo budget: 2).

**S: Sortie**
For the audience: the quoted recommendation, the plan's change and feedback_source lines, the two
delegation messages (verbatim), both REPORT blocks, and a 3-row comparison table
(image | EXP-D01 detections per class | EXP-D02 detections per class | s/img).
Files: experiments/EXP-D02/{plan.md,config.yaml,run.py}, results/EXP-D02/{predictions.json,run_log.csv,overlays/},
results/EXP-D02/eval/{validation.json,metrics.json,compare_EXP-D01.json,errors.md,recommendation.md,viz/},
results/demo_leaderboard.csv (EXP-D01 and EXP-D02 rows).
~~~~
