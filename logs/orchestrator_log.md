# Orchestrator log

## 2026-12-04T12:20:33Z Session start
- State found: no images, no splits, no verified annotations (data/annotations/ empty), no earlier experiments.
- Consequence: acceptance criteria in configs/experiment.yaml cannot be checked; assessment is qualitative plus annotation-free indicators.
- Two separate tracks: page-level (folios mixing text and decoration) and illumination-level (full-page miniatures). Images are used as downloaded, with no cropping.
- Planned IDs: EXP-001 page-level baseline, EXP-002 illumination-level baseline. Follow-ups are defined only after evaluator feedback.
- Step 1 delegated to downloader: acquire and verify a small sample.

## 2026-12-04T12:36:09Z Downloader report received (status: success)
- Reported: 16 images, 5 manuscripts. dev 11 (6 page, 5 illumination), eval 5 (2 page, 3 illumination).
- Reported limits: dev illumination images all come from LSU1; no licence/attribution in the manifests; no ground truth.
- Decision: run the baselines EXP-001 (page) and EXP-002 (illumination) on dev with identical settings. Delegated to detector.

## 2026-12-04T12:39:50Z Detector report received (status: success)
- EXP-001 | key metric: n/a (no ground truth) | acceptance: cannot be checked | 4 detections on 6 images reported.
- EXP-002 | key metric: n/a (no ground truth) | acceptance: cannot be checked | 15 detections on 5 images reported.
- To confirm with the user: YOLOE text prompts auto-download the text encoder mobileclip2_b.ts, which configs/models.yaml does not list by name.
- Decision: evaluate both baselines before planning any change. Delegated to evaluator.

## 2026-12-04T12:42:53Z Evaluator report received (status: success)
- EXP-001 | key metric: n/a (no ground truth) | time and memory met, accuracy cannot be checked | continue | most visible elements missed; evaluator ranks conf 0.05 first.
- EXP-002 | key metric: n/a (no ground truth) | time and memory met, accuracy cannot be checked | continue | only human figure detected; evaluator ranks synonym prompts first.
- Decision: EXP-003 (page, conf 0.05 only) and EXP-004 (illumination, synonym prompts only). Delegated to detector.

## 2026-12-04T12:45:13Z Detector report received (status: success)
- EXP-003 | key metric: n/a (no ground truth) | acceptance: cannot be checked | 13 detections reported (EXP-001: 4).
- EXP-004 | key metric: n/a (no ground truth) | acceptance: cannot be checked | 37 detections reported (EXP-002: 15); animal and architecture still 0.
- Decision: compare each follow-up with its own baseline. Counts alone do not show improvement. Delegated to evaluator.

## 2026-12-04T12:47:41Z Evaluator report received (status: success)
- EXP-003 | key metric: n/a (no ground truth) | time and memory met, accuracy cannot be checked | pause | partly helped: 3 of 9 new detections judged correct.
- EXP-004 | key metric: n/a (no ground truth) | time and memory met, accuracy cannot be checked | pause | partly helped: 16 of 22 new detections judged correct; animal and architecture still 0.
- Decision: the five steps requested by the user are complete. No stopping condition from configs/experiment.yaml was reached (4 of 6 experiments used), so nothing was promoted to scripts/segment.py and the eval split was not used.
- Proposed next, from evaluator: EXP-005 (page, synonym prompts at conf 0.15) and EXP-006 (illumination, conf 0.05 for animal/plant/architecture only). Waiting for the user.

## 2026-12-08T17:48:20Z Session resumed
- Inspected EXP-001..004, results/leaderboard.csv and this log. Data unchanged: dev 11, eval 5, split by manuscript. data/annotations/ is still empty, so accuracy remains unmeasurable.
- User asked to continue with the evaluator's ranked recommendations. Budget: experiments 5 and 6 of 6.
- Plans: EXP-005 (page, synonym prompts at conf 0.15; feedback_source EXP-003 rec #1) and EXP-006 (illumination, conf 0.05 with human figure post-filtered at 0.15; feedback_source EXP-004 rec #1).
- Model check: yoloe-26s-seg.pt is listed under families.yoloe in configs/models.yaml. Open item from 2026-12-04, still unconfirmed by the user: YOLOE auto-downloads the text encoder mobileclip2_b.ts, which models.yaml does not list by name.
- New user requirement: save each overlay to results/EXP-###/overlays/ right after its image is processed, for live viewing.
- Delegated both runs to detector, run one after the other so timing is not distorted.

## 2026-12-08T17:52:47Z Detector report received (status: success)
- EXP-005 | key metric: n/a (no ground truth) | acceptance: cannot be checked | 11 detections (EXP-001: 4). Detector reports 7 of 8 kings found and the fisherman relabelled, with no masks on text.
- EXP-006 | key metric: n/a (no ground truth) | acceptance: cannot be checked | 43 detections (EXP-004: 37). The filter removed 20 weak figures. Detector judges about 1-2 of the 6 new low-score detections correct; the donkey is still missed.
- Overlays were confirmed written per image (file times interleave with inference). s/img is about 2x the earlier runs, probably because of the session; EXP-005 and EXP-006 are comparable with each other.
- Decision: evaluator to validate, compare each with its own predecessor (EXP-005 vs EXP-001/003, EXP-006 vs EXP-004), and recommend. Budget is now at 6 of 6.

## 2026-12-08T17:56:16Z Evaluator report received (status: success)
- EXP-005 | key metric: n/a (no ground truth) | time and memory met, accuracy cannot be checked | keep | criterion met: 7/8 kings, fisherman relabelled, no masks on text, all 11 detections correct. Best page-level run.
- EXP-006 | key metric: n/a (no ground truth) | time and memory met, accuracy cannot be checked | reject | criterion not met: 2 correct vs 4 wrong/merged new detections, donkey missed. Correct and wrong detections share a score range (0.055-0.118), so YOLOE text prompts are exhausted for animal and architecture.
- Stopping condition: **Budget** (6 of 6 experiments). Plateau cannot be measured without ground truth.
- Decision: promote the configuration shared by EXP-004 and EXP-005 (yoloe-26s-seg.pt, synonym prompts, per-label NMS 0.5, conf 0.15, imgsz 1024, no label_min_score) to scripts/segment.py for both tracks. Then score it once on the eval split. More experiments only if the user extends the budget; the evaluator ranks Florence-2-base grounding + mobile_sam.pt first.

## 2026-12-08T17:59:17Z Detector report received: promotion (status: success)
- scripts/segment.py and scripts/segment_config.yaml created from EXP-004/EXP-005. The dev re-run matched EXP-004 + EXP-005 exactly (48 detections, identical). Overlays are written live.
- FINAL-eval | key metric: n/a (no ground truth) | time and memory met (3.55 s/img, 1275 MB) | 23 detections: human figure 15, animal 5, plant 3, architecture 0.
- Decision: evaluator scores FINAL-eval once (annotation-free assessment, since eval has no ground truth either), then final summary to the user.

## 2026-12-08T18:01:18Z Evaluator report received: final eval (status: success)
- FINAL-eval | key metric: n/a (no ground truth) | time and memory met (3.55 s/img max 4.32, 1275 MB), accuracy cannot be checked | final | figures reliable (15/15 real, about 8 missed); animals 2 correct, 1 merged, 2 wrong (boat, rock); architecture 0, as on dev.
- Session closed: stopped on Budget (6/6). Final pipeline: scripts/segment.py (EXP-004/EXP-005 configuration, yoloe-26s-seg.pt).
- Open for the user: (1) labels policy and human correction of pre-annotations into data/annotations/; (2) budget extension for Florence-2-base + mobile_sam.pt; (3) confirm the mobileclip2_b.ts text encoder.

## 2026-12-08T18:20:02Z Budget extended by the user (+1 → 7 experiments)
- User asked for EXP-007: Florence-2 + MobileSAM for animal/plant/architecture, keeping the best human-figure approach (EXP-004/005 YOLOE), on the same dev images. Stop after EXP-007. configs/experiment.yaml was not edited (outside the orchestrator's write scope); the extension is recorded here.
- Plan: experiments/EXP-007/plan.md (feedback_source: results/EXP-006/eval/recommendation.md rank 1).
- Model check: yoloe-26s-seg.pt (yoloe), microsoft/Florence-2-base (vlm), mobile_sam.pt (sam): all listed in configs/models.yaml.
- Eval split untouched. Delegated to detector.

## 2026-12-08T18:39:08Z Detector report received: EXP-007 (status: success, time criterion partial)
- EXP-007 | key metric: n/a (no ground truth) | time NOT met on 5/11 images (mean 29.4 s, max 36.9 s; Florence about 18.8 s/img); memory met (3002 MB) | 78 detections (44 figure identical to EXP-004/005, 16 animal, 10 plant, 8 architecture).
- Detector's visual read: donkey found for the first time; architecture about 6/8 correct; animal about 4-5/16 correct ("donkey" placed on figures); plant about 4-5/10. No page-covering boxes.
- Dependency change: transformers pinned below 4.50 plus timm and einops in the vlm extra (pyproject.toml/uv.lock).
- Decision: evaluator to compare with EXP-004/005/006 (quality, time, memory).

## 2026-12-08T18:42:34Z Evaluator report received: EXP-007 (status: success)
- EXP-007 | key metric: n/a (no ground truth) | acceptance NOT met: time fails (max 36.87 s, 5/11 > 30 s; robust, Florence alone 30 s on LSU1_0035); memory met (3002 MB) | reject as final | plan criterion 4/6: donkey + architecture found, figures identical, no page boxes; but non-figure detections are 14 correct vs 16 wrong/duplicate, and the peacock from EXP-005 is lost.
- Final pipeline selection: **keep scripts/segment.py (EXP-004/005 configuration, yoloe-26s-seg.pt)**. Justification: it is the only candidate meeting every measurable acceptance criterion (dev max 5.6 s / 1303 MB; eval max 4.3 s / 1275 MB). EXP-007 fails the hard time criterion and its precision condition. Its per-class gains (architecture, trees, donkey) are real but unmeasurable, and no time-compliant variant exists. scripts/segment.py is unchanged and already scored on eval (FINAL-eval), so no re-promotion or new eval run was needed; the eval split was not touched.
- Session stopped after EXP-007 as instructed (budget 7/7).
- Carried forward: (1) labels policy + human correction (EXP-005 figures, EXP-007 correct ids 9, 22, 29, 39, 40, 41, 42, 54, 56, 57, 59, 74, 75) into data/annotations/; (2) EXP-008 candidate: EXP-007 with faster Florence (num_beams 1, max_new_tokens 256, batched SAM), plus a figure-overlap filter and YOLOE animal/plant kept; (3) mobileclip2_b.ts confirmation.

## 2026-12-13T08:15:00Z Publication preparation (no new experiments)
- User request: prepare the repository for GitHub (documentation, .gitignore, permission fix, verification). No segmentation run, no result deleted, nothing published.
- Done directly by the orchestrator at the user's explicit request (project docs are not owned by any subagent): README.md, docs/EXPERIMENTS.md, docs/ANNOTATION_GUIDELINES.md, docs/PRE_ANNOTATION_CORRECTION.md, .gitignore, .claude/settings.json, a comment in configs/models.yaml, the settings check in scripts/verify_architecture.py.
- Permission fix: `Write(data/annotations/**)` is accepted by Claude Code but never matched (file writes are checked against Edit rules only). Replaced by `Edit(/data/annotations/**)` (anchored at the project root); `Edit(data/annotations/**)` kept.
- mobileclip2_b.ts documented as the YOLOE text-encoder dependency (README §6, models.yaml comment). Still not in an `allowed` list; user confirmation still open.
- Accuracy status unchanged: data/annotations/ empty, so no quantitative accuracy metric exists for any experiment. Stated in README, docs and checklist.
- Side effect: a verification run of scripts/eval/validate.py EXP-005 regenerated results/EXP-005/eval/validation.json (deterministic, no timestamp, unchanged inputs) and appended one line to logs/evaluator.log.

## 2026-12-13T08:40:00Z Portability: weights_cache null (no new experiments)
- scripts/segment_config.yaml: weights_cache /content/weights -> null (segment.py resolves null to <repo>/.weights, git-ignored). Experiment configs left unchanged as the record of the published runs; their run.py needs a real path (documented in README).
- Load-only check (no image inference): the first load downloaded yoloe-26s-seg.pt (31 MB) and mobileclip2_b.ts (254 MB) into .weights/ in 22 s; the second load made no download and took 6 s.
- verify_architecture.py: all checks passed. Publication dry run: 208 text files, 24.9 MB; no weights, images, image derivatives or credentials; .weights/ ignored.

## 2026-12-13T09:05:00Z Repository finalized for private GitHub publication (not pushed)
- mobileclip2_b.ts documented as a REQUIRED YOLOE text-encoder dependency (README §6, configs/models.yaml comment).
- Cached UCLA manifests (62 JSON files in data/manifests/) excluded from git: redistribution terms unconfirmed, and none of them states rights or attribution. Source URLs are kept in data/manifest_sources.csv (new; built from logs/downloader.log and the local cache) and logs/downloader.log. Re-fetch instructions are in README §11.
- No LICENSE added (user instruction).
- git init (branch main); 148 files staged after review: no credentials, weights, images or image derivatives, manifests, binaries or session streams; 6.6 MB total, largest file 0.96 MB. Absolute Colab paths remain in logs/detector.log (kept as execution record).
- First commit made with a placeholder author identity (no git identity configured; noreply address not provided). To be re-authored by the user before pushing.

## 2026-12-13T09:45:00Z Live-demonstration materials prepared (no experiment run, no commit)
- Created: prompts/historical_prompts.md (verbatim prompts of 2026-12-13 from the session transcript; 2026-12-04/08 prompts and all subagent delegation messages marked missing, only log summaries quoted), prompts/prompting_methodology.md (PRECIS), prompts/demo/01..05_*.md, docs/LIVE_DEMONSTRATION.md, notebooks/live_demo.ipynb; README §13 links; .gitignore ignores EXP-D* outputs.
- Demo design: ids EXP-D01/EXP-D02 (inside existing agent write scopes EXP-*); 3 dev images LSU1_0035, LSU1_0197, LSU1_0130; EXP-D02 prompt contains no change and must cite results/EXP-D01/eval/recommendation.md (rank N); no promotion, no eval split.
- Known side effect of the demo: scripts/eval/evaluate.py upserts EXP-D0N rows into results/leaderboard.csv; the presenter restores the file after the demo (guide step 6).
- Verified: static check passed; notebook functions tested headless on historical runs (read-only, no repository writes); all referenced paths exist; no historical file differs from HEAD.

## 2026-12-13 Demo leaderboard separated (no experiment run, no commit)
- Supersedes the "known side effect" line above: scripts/eval/evaluate.py (changed by the evaluator) routes every EXP-D* id, case-insensitively, to the git-ignored results/demo_leaderboard.csv; results/leaderboard.csv is never read or written for demo ids.
- Updated: evaluator.md and segmentation-evaluation skill (write scope + results/demo_leaderboard.csv), .gitignore, README §13, docs/LIVE_DEMONSTRATION.md, prompts/demo/03..05, notebooks/live_demo.ipynb (integrity check).
- Verified statically: py_compile, routing check (EXP-D01, exp-d01, Exp-D02 → demo board; EXP-001, exp-007, FINAL-eval → historical board), verify_architecture.py passed; no historical file differs from HEAD; pending files scanned for credentials/personal data: none.
