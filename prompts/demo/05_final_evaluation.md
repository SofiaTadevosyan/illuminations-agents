# Demo 5: Final evaluation, decision and integrity check

> **Presenter notes (not pasted)**
> - Duration: about 4-6 min (one evaluator delegation and the orchestrator's decision).
> - This stage **overrides** the normal stopping procedure of `CLAUDE.md`. Nothing is promoted to
>   `scripts/segment.py`, and the `eval` split is not used, because both belong to the historical study
>   (FINAL-eval has already scored the eval split once).
> - Show the notebook's comparison (section 4) and the historical reference (section 6) while the
>   evaluator works, then run the integrity check (section 7, or `docs/LIVE_DEMONSTRATION.md`, step 6).
> - Closing message for the audience: the selection is driven by measurable cost and pre-registered
>   visual criteria. Accuracy remains **not measurable** until a human verifies ground truth.

## Prompt to paste

~~~~markdown
DEMO STAGE 5/5: final evaluation of the demonstration and decision

**P: Problématique / Public**
Close the loop: which of the two demonstration experiments is better on the evidence available, how
does that compare with the historical study, and what can and cannot be concluded? The audience is
academic: claims must be traceable to files, and the limits must be stated plainly.

**R: Ressources**
- Demonstration runs: results/EXP-D01/, results/EXP-D02/ (including eval/), experiments/EXP-D0{1,2}/,
  and the demonstration leaderboard results/demo_leaderboard.csv (EXP-D01 and EXP-D02 rows only).
- Historical leaderboard results/leaderboard.csv: read-only reference, must not change.
- Historical reference, read-only, for the same 3 images: results/EXP-001/ and results/EXP-002/
  (baseline settings), results/EXP-004/ and results/EXP-005/ (the configuration of the final pipeline
  scripts/segment.py), results/EXP-007/ (Florence-2 + MobileSAM); docs/EXPERIMENTS.md.
- configs/experiment.yaml (acceptance criteria). No verified ground truth (data/annotations/ empty).
- Write only to results/EXP-D02/eval/ (evaluator) and logs/orchestrator_log.md (orchestrator).
- Not allowed in this stage: any new experiment, promotion to scripts/segment.py, use of the eval
  split, edits to historical files.

**E: Exemples**
Final-report format: results/FINAL-eval/eval/recommendation.md (limitations first, then ranked next
steps) and README.md §9 (criterion table with "not measurable" rows).

**C: Critères de réussite**
- A criterion table for EXP-D01 and EXP-D02: mask_AP50, recall@50 and F1@50 marked "not measurable
  (no verified ground truth)"; s/img and peak MB with values and met / not met.
- For EXP-D02, each plan criterion is marked met / not met with the evidence (annotation ids on the viz images).
- The comparison with the historical runs on the same 3 images states whether the demo reproduced
  them (same detections per class?), and cites the files used.
- A decision (which demo experiment is preferred, or "no preference") with one-sentence justification
  that uses only measurable criteria and pre-registered visual criteria.
- Limitations: no ground truth, 3 images from one manuscript, single automated reviewer, demo budget 2.

**I: Instructions**
1. Orchestrator → evaluator (CLAUDE.md template): write results/EXP-D02/eval/demo_summary.md
   meeting the criteria above, using the existing metrics.json, errors.md, compare_EXP-D01.json and
   viz images of both demo runs and the historical files listed. Do not run any model and do not
   re-run evaluate.py.
2. Orchestrator: read the REPORT and demo_summary.md; append to logs/orchestrator_log.md:
   `DEMO final | preferred: EXP-D0N or none | acceptance: accuracy not measurable, time/memory <met?> | stop: demo budget (2/2) | reason`.
3. Orchestrator: run `git status --short` and report every modified tracked file. The expected ones
   are logs/*.log, logs/orchestrator_log.md and, only if stage 2 had to download images,
   data/download_log.csv. results/demo_leaderboard.csv is git-ignored and does not appear. Any
   modified file under experiments/EXP-00*, results/EXP-00*, results/FINAL-eval, data/annotations/,
   data/pre_annotations/, or results/leaderboard.csv is a failure to report.
4. Stop. Do not propose to run anything else in this session.

**S: Sortie**
For the audience, at most 30 lines: criterion table, decision, reproduction verdict versus history,
limitations, and the git status result. File: results/EXP-D02/eval/demo_summary.md.
~~~~
