# Experiments, prompts and decisions (EXP-001 … EXP-007, FINAL-eval)

Everything here is copied from files already in the repository; nothing was re-run for this document.
Primary sources: `experiments/EXP-###/{plan.md,config.yaml,run.py}`, `results/EXP-###/{run_log.csv,eval/*}`,
`results/leaderboard.csv`, `logs/orchestrator_log.md`.

> **No accuracy metric exists for any row.** `data/annotations/` is empty, so mask AP, precision,
> recall, F1 and IoU are `null` in every `metrics.json`. The leaderboard marks every row
> `not measurable`. "Correct", "wrong" and "found" below are the evaluator's **visual judgements of the
> overlays** by a single reviewer, not measurements.

## 1. Model prompts (all preserved verbatim in the configs)

### YOLOE text prompts

| set | used in | prompt → label |
|---|---|---|
| A: labels only | EXP-001, 002, 003 | `human figure`, `animal`, `plant`, `architecture` (exact lines of `configs/labels.txt`) |
| B: synonyms | EXP-004, 005, 006, **final** `scripts/segment_config.yaml` | human figure ← `human figure`, `person`; animal ← `animal`, `horse`, `bird`; plant ← `plant`, `tree`, `flower`; architecture ← `architecture`, `building`, `column` |
| C: figures only | EXP-007 stage 1 | human figure ← `human figure`, `person` |

Prompts are mapped back to their label, then NMS runs per label (IoU 0.5). The model's own NMS
treats synonyms as separate classes and would leave duplicates.

### Florence-2-base phrase grounding (EXP-007 only)

- task `<CAPTION_TO_PHRASE_GROUNDING>`, one call per image with caption
  `donkey. horse. bird. animal. tree. plant. flower. building. column. arch. architecture.`
- phrase → label: animal ← donkey, horse, bird, animal; plant ← tree, plant, flower; architecture ←
  building, column, arch, architecture.
- `num_beams 3`, `max_new_tokens 1024`, no sampling; model revision
  `5ca5edf5bd017b9919c05d08aebef5e4c7ac3bac`; fixed score 0.5 (Florence gives none).
- `<OPEN_VOCABULARY_DETECTION>` per phrase was probed and rejected for time (~15 s per phrase,
  ~165 s/img; `experiments/EXP-007/probe_florence.py`).

### Agent prompts

| what | where |
|---|---|
| Orchestrator instructions | `CLAUDE.md` (+ shared `AGENTS.md`) |
| Subagent system prompts | `.claude/agents/{downloader,detector,evaluator}.md` |
| Skill instructions (10) | `.claude/skills/*/SKILL.md` |
| Delegation test procedure | `prompts/delegation_test.md` |
| Example user request | README, *Run the agentic loop* |

The task messages the orchestrator sent to each subagent were **not saved verbatim**: no
`logs/*.jsonl` session stream was kept for these sessions. Their content (task, constraints from
the previous recommendation, feedback source) is summarised per step in `logs/orchestrator_log.md`
and recorded as `changed_vs_previous` and `feedback_source` in each `config.yaml`.

## 2. The seven experiments

Common settings unless stated: `yoloe-26s-seg.pt`, `conf 0.15`, `iou 0.5`, `imgsz 1024`, CPU,
`retina_masks false` (masks at inference size, polygons scaled to original pixels), images as downloaded.

| EXP | track (dev imgs) | change vs predecessor | feedback source | detections (fig/ani/pla/arc) | s/img mean / max | peak MB | evaluator verdict |
|---|---|---|---|---|---|---|---|
| 001 | page (6) | baseline, prompt set A | — | 4 (2/2/0/0) | 1.62 / 2.49 | 1293 | 4 of 6 images empty; fisherman labelled animal |
| 002 | illumination (5) | baseline, prompt set A | — | 15 (15/0/0/0) | 1.92 / 2.43 | 1275 | only figures; donkey, trees, buildings missed |
| 003 | page (6) | conf 0.15 → 0.05 | EXP-001 rec #1 | 13 (5/6/0/2) | 1.63 / 1.87 | 1288 | partly helped: 3 of 9 new correct; masks over text and headpieces |
| 004 | illumination (5) | prompt set B + per-label NMS | EXP-002 rec #1 | 37 (34/0/3/0) | 1.82 / 2.15 | 1280 | figures clearly better (16 of 22 new correct); animal and architecture still 0 |
| 005 | page (6) | prompt set B + per-label NMS (conf back to 0.15) | EXP-003 rec #1 | 11 (10/1/0/0) | 3.65 / 5.61 | 1303 | **criterion met**: 7/8 kings, fisherman fixed, nothing on text; best page-level run |
| 006 | illumination (5) | conf 0.05, then drop figures < 0.15 | EXP-004 rec #1 | 43 (34/1/6/2) | 4.46 / 5.34 | 1280 | **rejected**: 2 correct vs 4 wrong/merged; correct and wrong share the score range 0.055-0.118 → YOLOE text prompts exhausted |
| 007 | both (11) | figures: YOLOE set C; animal/plant/architecture: Florence-2-base grounding → MobileSAM box prompts; drop boxes > 50 % of page; per-label NMS | EXP-006 rec #1 (budget +1 by user) | 78 (44/16/10/8) | 29.35 / 36.87 | 3002 | **rejected as final**: time limit failed (5/11 images > 30 s); non-figure 14 correct vs 16 wrong/duplicate; first architecture (6/8) and donkey; peacock lost |
| FINAL-eval | eval (5) | `scripts/segment.py` (= EXP-004/005), scored once | — | 23 (15/5/3/0) | 3.55 / 4.32 | 1275 | figures reliable (15/15 real, ~8 missed); animal unreliable below ~0.25 (boat, rock); architecture 0 |

The s/img of EXP-005 and EXP-006 is about 2× the earlier runs. The detector attributed this to load
in that session; it is not a pipeline change (orchestrator log, 2026-12-08T17:52).

## 3. Decision trail

| when (UTC) | decision | based on |
|---|---|---|
| 2026-12-04 12:20 | Two tracks (page, illumination). Accuracy cannot be checked: no ground truth | empty `data/annotations/` |
| 2026-12-04 12:36 | Dataset accepted: 16 imgs, 5 MSS, split by manuscript (dev 11 / eval 5) | downloader REPORT |
| 2026-12-04 12:42 | EXP-003 = conf 0.05 (page); EXP-004 = synonyms (illumination) | EXP-001/002 rec #1 |
| 2026-12-04 12:47 | Pause after 4 of 6; wait for the user | user's 5-step request done |
| 2026-12-08 17:48 | EXP-005 = synonyms on page; EXP-006 = per-label conf | EXP-003/004 rec #1 |
| 2026-12-08 17:56 | Stop: **Budget** (6/6). Promote EXP-004/005 config to `scripts/segment.py` | EXP-005/006 recommendations |
| 2026-12-08 18:01 | FINAL-eval scored once on eval (annotation-free) | promotion REPORT |
| 2026-12-08 18:20 | User extends the budget by 1: EXP-007 hybrid | EXP-006 rec #1, FINAL-eval rec #2 |
| 2026-12-08 18:42 | EXP-007 rejected (time). **Final = `scripts/segment.py` unchanged**. Stop (7/7) | EXP-007 recommendation |

Plateau could not be evaluated, because the key metric `mask_AP50` is undefined without ground truth.

## 4. Why the final pipeline is `scripts/segment.py` (EXP-004/005 configuration)

- It is the only candidate that meets **every measurable** acceptance criterion: time ≤ 30 s/img
  (dev max 5.6 s, eval max 4.3 s) and memory ≤ 4000 MB (dev 1303 MB, eval 1275 MB).
- One configuration serves both tracks (EXP-004 = EXP-005 settings). The promoted dev re-run
  reproduced EXP-004 + EXP-005 exactly (48 detections).
- EXP-003 (conf 0.05) and EXP-006 (per-label conf 0.05) added masks over text and page-wide boxes.
  EXP-007 adds architecture and the donkey but breaks the hard time limit, and its non-figure
  precision is below 50 % on visual judgement.
- The accuracy criteria (mask_AP50 ≥ 0.40, recall@50 ≥ 0.50, F1@50 ≥ 0.45) are **unknown** for
  every candidate, including the final one.

## 5. Carried-forward proposals (not run)

From `results/EXP-007/eval/recommendation.md`, ranked:
1. Create verified ground truth (human task, see `docs/PRE_ANNOTATION_CORRECTION.md`).
2. EXP-008: EXP-007 made fast enough (Florence `num_beams 1`, `max_new_tokens 256`, batched SAM),
   plus a figure-overlap filter, keeping YOLOE animal/plant.
3. MobileSAM refinement of YOLOE figure boxes; `imgsz 1536`.
