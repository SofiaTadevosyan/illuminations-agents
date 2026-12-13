# Adaptive Segmentation of Armenian Manuscript Illuminations Using Agentic AI

An agentic system built on Claude Code (an orchestrator plus three subagents). It looks for a
segmentation pipeline for the visual elements of Armenian manuscript illuminations, using **only
lightweight pretrained models** on CPU, with **no training, fine-tuning or image preprocessing**.
The deliverable is a reusable script, `scripts/segment.py`. It was **chosen through a logged
experiment loop**, not fixed in advance.

> **Important: no quantitative accuracy results.** The ground-truth folder `data/annotations/` is
> empty, so no ground truth has been verified. Mask AP@50, AP@50:95, precision, recall, F1 and IoU
> were therefore **not computed for any experiment**. They are `null` in every `metrics.json` and
> `not measurable` in `results/leaderboard.csv`. Only time and memory were measured. Every quality
> statement below is a **visual judgement of overlays by the evaluator agent**. The accuracy
> acceptance criteria (mask_AP50 ≥ 0.40, recall@50 ≥ 0.50, F1@50 ≥ 0.45) are **unknown** for every
> pipeline, including the final one.

---

## 1. Research question

> Can an agentic loop of specialised LLM agents (data acquisition, detection, evaluation),
> restricted to lightweight pretrained open-vocabulary detectors, promptable segmenters and small
> VLMs, select a segmentation pipeline for figures, animals, plants and architecture in Armenian
> manuscript illuminations that runs within CPU time and memory limits, using evaluator feedback
> alone to choose each next experiment?

Sub-questions:
- How far do text prompts to an open-vocabulary segmenter (YOLOE) go on medieval painted imagery?
- Does adding a small VLM for grounding (Florence-2) plus a promptable segmenter (MobileSAM) recover
  the classes that YOLOE misses, within the time budget?
- What can, and cannot, be concluded when no verified ground truth exists?

## 2. Methodology

- **Pretrained models only.** Permitted models are listed in `configs/models.yaml`: YOLO, YOLOE,
  SAM/MobileSAM/FastSAM, and VLMs ≤ 4B. Anything not listed is forbidden.
- **No preprocessing.** Images go to the models as downloaded from IIIF. Model-internal resizing is
  allowed. Allowed post-processing (prompt→label mapping, NMS, thresholds, box-area filter) is logged
  in each `config.yaml`.
- **Models do the segmentation.** No agent draws masks or boxes.
- **Split by manuscript.** `dev` (11 images) drives every decision. `eval` (5 images, a different
  manuscript) is scored **once**, on the selected pipeline.
- **Feedback loop.** Each experiment changes one thing. Its `plan.md` names the evaluator
  recommendation it answers (`feedback_source`) and fixes in advance the evaluator's criterion for
  "it helped".
- **Stopping rules** (`configs/experiment.yaml`): accepted / plateau / budget / blocked.
  This project stopped on **budget** (6 experiments, then extended by the user to 7).
- **Metrics planned**: mask AP@50 (key metric, penalises misses), AP@50:95, P/R/F1 at IoU 0.5, mask
  IoU, s/img, peak RSS. Only the last two were measurable.

## 3. Architecture

```mermaid
flowchart TB
    U([User]) -->|request| O["Orchestrator<br/>(main Claude Code session, CLAUDE.md)"]
    O -->|"Agent tool: task + constraints"| D["downloader<br/>iiif-discovery · image-download · dataset-management"]
    O -->|"Agent tool: plan EXP-### + evaluator constraints"| T["detector<br/>model-inference · visual-prompting · vlm-analysis · pipeline-experimentation"]
    O -->|"Agent tool: score / compare EXP-###"| E["evaluator<br/>annotation-validation · segmentation-evaluation · error-analysis"]
    D -->|"## REPORT"| O
    T -->|"## REPORT"| O
    E -->|"## REPORT + recommendation.md"| O
    O -->|"decision line"| L[(logs/orchestrator_log.md)]
    O -->|"plan.md (feedback_source)"| P[(experiments/EXP-###/)]

    IIIF[(UCLA IIIF<br/>manifests + Image API)] --> D
    D --> DATA[(data/images · metadata.csv · splits.json)]
    DATA --> T
    CFG[(configs/labels.txt · models.yaml · experiment.yaml)] --> T
    CFG --> E
    T --> R[(results/EXP-###/<br/>predictions.json · run_log.csv · overlays)]
    T --> PRE[(data/pre_annotations/EXP-###/)]
    R --> E
    GT[(data/annotations/<br/>human-verified only, read-only to agents)] -.-> E
    E --> EV[(results/EXP-###/eval/<br/>metrics · errors · recommendation)]
    E --> LB[(results/leaderboard.csv)]
```

| Agent | Definition | Role | May write |
|---|---|---|---|
| Orchestrator | `CLAUDE.md` | plans, delegates, reads REPORTs, decides, stops | `logs/orchestrator_log.md`, `experiments/*/plan.md` |
| `downloader` | `.claude/agents/downloader.md` | IIIF discovery, download, metadata, splits | `data/images/`, `data/manifests/`, `data/{metadata.csv,dataset_summary.json,splits.json}`, `scripts/data/` |
| `detector` | `.claude/agents/detector.md` | writes and runs experiments, promotes the final pipeline | `scripts/`, `experiments/EXP-*/` (not `plan.md`), `results/EXP-*/` (not `eval/`), `data/pre_annotations/`, `prompts/` |
| `evaluator` | `.claude/agents/evaluator.md` | validates, scores, analyses errors, recommends | `results/*/eval/`, `results/leaderboard.csv`, `scripts/eval/` |

Shared rules: `AGENTS.md`. Skills: `.claude/skills/*/SKILL.md` (10). Permissions: `.claude/settings.json`.

### Agent interactions (one loop iteration)

```mermaid
sequenceDiagram
    participant O as Orchestrator
    participant T as detector
    participant E as evaluator
    O->>O: write experiments/EXP-n/plan.md<br/>(feedback_source = EXP-(n-1) recommendation)
    O->>T: Task EXP-n on dev + constraints from recommendation
    T->>T: run.py + config.yaml → results/EXP-n/
    T-->>O: REPORT (detections, time, memory)
    O->>E: validate + assess EXP-n, compare with predecessor
    E->>E: validation.json, metrics.json, errors.md, recommendation.md, leaderboard
    E-->>O: REPORT (criterion met? ranked next changes)
    O->>O: log "EXP-n | key metric | acceptance | decision | reason"
    alt stopping condition holds
        O->>T: promote best → scripts/segment.py
        O->>E: score once on eval
    else continue
        O->>O: next plan from evaluator's rank-1 recommendation
    end
```

Every subagent ends with a `## REPORT` block (format in `AGENTS.md`). The full decision trail is in
`logs/orchestrator_log.md` and summarised in [`docs/EXPERIMENTS.md`](docs/EXPERIMENTS.md#3-decision-trail).

## 4. Dataset

- **Source:** UCLA Library Special Collections, Armenian manuscripts, accessed through **IIIF**
  (Presentation API manifests + Image API, full resolution). Discovery started from the
  [Index of Armenian Manuscripts](https://www.armenian-manuscripts-index.com/).
- **Size:** 16 images, 5 manuscripts, about 1.8k–4.7k × 2.5k–6k px.

| split | manuscript | images | levels |
|---|---|---|---|
| dev | LSU1 – Gladzor Gospels | 8 | 5 illumination, 3 page |
| dev | LSU17 – Menologium and Sermonary (17th c.) | 1 | page |
| dev | LSU29 – Ritual Book (1817) | 1 | page |
| dev | LSU36 – Liturgical Texts, fragments (15th/16th c.) | 1 | page |
| eval | LSU170/766 – Gospel | 5 | 3 illumination, 2 page |

  *page* = decoration shares the folio with text; *illumination* = one miniature fills most of the folio.
- **Files:** `data/metadata.csv` (manifest, canvas, IIIF URL, size, sha256, repository, download date
  per image), `data/splits.json`, `data/dataset_summary.json`, `data/candidates.csv`,
  `data/download_log.csv`, and `data/manifest_sources.csv` (URL, title, rights and attribution status
  of all 62 UCLA manifests consulted, 5 of them used). Manifest fetch URLs are also in `logs/downloader.log`.
- **Limitations:** the dev illumination images all come from LSU1. All 16 images are needed for any
  statistics, which are small anyway.
- **Rights:** the IIIF manifests contain **no rights, licence or attribution field** (recorded in
  `data/dataset_summary.json`). Redistribution permission is therefore **not confirmed**. Images and
  every image derivative (overlays, visualisations) are **excluded from the repository** by
  `.gitignore`. They are re-downloaded from UCLA with the scripts below. Credit: *University of
  California, Los Angeles. Library. Department of Special Collections.* The **cached manifest JSON
  files (`data/manifests/*.json`) are excluded too**, because their redistribution terms are
  unconfirmed. Only their source URLs are published, and the files are re-fetched from UCLA (see
  *Reproduce → Data*).
- **No licence yet.** The repository has no `LICENSE` file. Until one is added, no reuse rights are
  granted for the code or documentation.

## 5. Segmentation classes and annotation rules

Four canonical classes, defined only in `configs/labels.txt` (order = COCO category id):
**1 `human figure` · 2 `animal` · 3 `plant` · 4 `architecture`**. Everything else is background.

Full definitions, COCO format, the 8 annotation rules and the **open policy questions** (ornaments,
headpieces, zoomorphic initials, haloes) are in [`docs/ANNOTATION_GUIDELINES.md`](docs/ANNOTATION_GUIDELINES.md).

## 6. Models and dependencies

| model | family (models.yaml) | used in | licence (upstream) |
|---|---|---|---|
| `yoloe-26s-seg.pt` | yoloe | EXP-001..007, **final** | Ultralytics, AGPL-3.0 |
| `mobileclip2_b.ts` | **YOLOE dependency** (see below) | every YOLOE text-prompt run | Apple MobileCLIP terms (check upstream) |
| `microsoft/Florence-2-base` (rev `5ca5edf…`) | vlm | EXP-007 | MIT |
| `mobile_sam.pt` | sam | EXP-007 | Apache-2.0 |

All weights download automatically on first use. **None are included in the repository.**

### `mobileclip2_b.ts`: required YOLOE text-encoder dependency

**Required.** Every run of `scripts/segment.py`, and every experiment that uses YOLOE text prompts
(EXP-001..007), fails without this file. It is fetched automatically, but it needs network access on
first use, or a copy placed in the weights cache beforehand. It is about 254 MB and is not in the repository.

YOLOE does not embed text itself. `model.get_text_pe(prompts)` in `scripts/segment.py` and
`experiments/*/run.py` loads the **MobileCLIP2-B text encoder** as a TorchScript file,
`mobileclip2_b.ts`. On first use Ultralytics downloads it from the `ultralytics/assets` GitHub release
into the working directory, which the scripts set to the weights cache (`weights_cache`). A copy already
there, or in Ultralytics' `weights_dir` setting, is reused (`ultralytics/nn/text_model.py`, `MobileCLIPTS`). Every model-load
line in `logs/detector.log` reports `text_model=mobileclip2:b`. The Python package `clip` (from
`git+https://github.com/ultralytics/CLIP.git`, pinned in `uv.lock`) is needed for the tokenizer.

- It is **not a separate detector**. It turns the text prompts into embeddings for the listed model
  `yoloe-26s-seg.pt`, so it is a dependency of the permitted YOLOE family.
- `configs/models.yaml` records it as a required dependency of the `yoloe` family, in a comment. It
  is not in an `allowed` list, because it is not a model the agents may choose; it comes with
  YOLOE text prompting. The orchestrator first flagged it on 2026-12-04.
- It needs network access on the first run. To run offline, pre-place `mobileclip2_b.ts` and
  `yoloe-26s-seg.pt` in the weights cache (`.weights/` by default).

## 7. Experiments (seven, plus the final eval run)

Full table with prompts, settings, feedback sources and the decision trail:
[`docs/EXPERIMENTS.md`](docs/EXPERIMENTS.md).

| EXP | track | change | detections fig/ani/pla/arc | s/img mean (max) | peak MB | evaluator verdict (visual) |
|---|---|---|---|---|---|---|
| 001 | page | baseline, label prompts | 2/2/0/0 | 1.6 (2.5) | 1293 | most elements missed |
| 002 | illum. | baseline, label prompts | 15/0/0/0 | 1.9 (2.4) | 1275 | only figures |
| 003 | page | conf 0.05 | 5/6/0/2 | 1.6 (1.9) | 1288 | partly helped, masks over text |
| 004 | illum. | synonym prompts + per-label NMS | 34/0/3/0 | 1.8 (2.1) | 1280 | figures much better |
| 005 | page | synonym prompts + per-label NMS | 10/1/0/0 | 3.7 (5.6) | 1303 | best page run, criterion met |
| 006 | illum. | per-label conf 0.05 | 34/1/6/2 | 4.5 (5.3) | 1280 | rejected: YOLOE prompts exhausted |
| 007 | both | YOLOE figures + Florence-2 → MobileSAM | 44/16/10/8 | 29.4 (36.9) | 3002 | rejected: **time > 30 s** on 5/11 |
| FINAL-eval | eval | `scripts/segment.py` | 15/5/3/0 | 3.6 (4.3) | 1275 | figures reliable, architecture 0 |

Detection counts are model outputs, not true positives.

## 8. Final pipeline selection

**`scripts/segment.py`** with `scripts/segment_config.yaml` (the shared EXP-004 / EXP-005 configuration):

- `yoloe-26s-seg.pt`, text prompts `human figure ← [human figure, person]`,
  `animal ← [animal, horse, bird]`, `plant ← [plant, tree, flower]`,
  `architecture ← [architecture, building, column]`;
- `conf 0.15`, `iou 0.5`, `imgsz 1024`, CPU; prompt→label mapping, then per-label NMS 0.5;
- outputs COCO `predictions.json`, `run_log.csv` (time and memory per image), `overlays/`.

Why: it is the only candidate that meets **every measurable** acceptance criterion (time and memory)
on dev and eval, and one configuration serves both tracks. EXP-007 found architecture and the
donkey, which YOLOE never did, but it failed the hard 30 s/img limit, and its non-figure detections
were mostly wrong on visual judgement. The selection is **not** based on accuracy, which could not
be measured.

## 9. Results

| criterion (`configs/experiment.yaml`) | dev (EXP-004 + 005) | eval (FINAL-eval) |
|---|---|---|
| mask_AP50 ≥ 0.40 | **not measurable**: no verified ground truth | **not measurable** |
| recall@50 ≥ 0.50 | **not measurable** | **not measurable** |
| F1@50 ≥ 0.45 | **not measurable** | **not measurable** |
| ≤ 30 s/img | met (max 5.6 s) | met (max 4.3 s) |
| ≤ 4000 MB peak | met (1303 MB) | met (1275 MB) |

Qualitative findings (evaluator, single reviewer, from overlays):
- **Human figures** are the strength: 15/15 eval detections are real figures, but about 8 are
  missed. Crowds get merged, and small background figures are missed.
- **Architecture is never detected** by the final pipeline (0 on dev and eval).
- **Animal** is unreliable below a score of about 0.25: it absorbs boats, rocks and tables.
- Synonym prompts (`person`, `horse`, `tree`…) were the single most useful change.
- YOLOE text prompts reached their limit for animal and architecture. Lowering the threshold
  added as many wrong detections as correct ones, in the same score range.

## 10. Limitations

1. **No verified ground truth, so no accuracy metrics.** Pipeline choice rests on time and memory
   plus visual judgement. Plateau detection was impossible.
2. **AP scoring is not implemented yet.** `scripts/eval/evaluate.py` deliberately stops if
   `data/annotations/` is non-empty, so that annotation-free indicators are never mistaken for scores.
3. **Tiny sample:** 16 images and 5 manuscripts; the dev illumination track comes from one manuscript (LSU1).
4. **Single reviewer:** all "correct/wrong" judgements come from one evaluator agent's reading of overlays.
5. **Labelling policy open:** ornaments, headpieces, zoomorphic initials and haloes are undecided.
6. **Timing noise:** EXP-005/006 ran about 2× slower than earlier runs because of session load. Times come
   from a shared 1–2-core cloud CPU (Colab).
7. **Rights unconfirmed** for images, so they are not redistributed.
8. **Verbatim subagent task prompts not archived.** They are summarised in the orchestrator log and in
   the `changed_vs_previous` and `feedback_source` fields.
9. `mobileclip2_b.ts` is an implicit dependency not named in `configs/models.yaml`.

## 11. Reproduce

Requirements: Python ≥ 3.10, [uv](https://docs.astral.sh/uv/), network for IIIF and the first
weight download, CPU only. Claude Code is needed only to re-run the *agentic* loop.

```bash
uv sync                    # core: ultralytics, pycocotools, clip, …  (exact versions in uv.lock)
uv sync --extra vlm        # + transformers<4.50, timm, einops (only for EXP-007 / Florence-2)
uv run python scripts/verify_architecture.py      # static checks of agents, skills, configs, permissions
```

**Weights cache.** `scripts/segment_config.yaml` sets `weights_cache: null`, which means
`<repo>/.weights/` (ignored by git). `scripts/segment.py` resolves the cache as
`weights_cache or <repo>/.weights`, creates it, and loads the model from inside it. On first use
Ultralytics downloads `yoloe-26s-seg.pt` (≈31 MB) and `mobileclip2_b.ts` (≈254 MB) from the
`ultralytics/assets` v8.4.0 release into that folder; later runs reuse the files. Checked on
2026-12-13 by loading the model and computing text embeddings only, with no image inference: the
first load downloaded both files into `.weights/` in 22 s, the second made no download and took 6 s.
To use another folder, set `weights_cache` to an absolute path. A relative path is resolved against
the directory you run from, not the repository.

The per-experiment configs (`experiments/EXP-00N/config.yaml`) keep `/content/weights`, the Colab
local disk used in the published runs. They are left unchanged as the record of what was run, and
their `run.py` needs a real path (it does not accept `null`). To re-run an experiment elsewhere, copy
its config, set `weights_cache` to a directory, and pass the copy with `--config`. Florence-2
(EXP-007 only) is cached by Hugging Face in `~/.cache/huggingface`. `mobile_sam.pt` (EXP-007 only)
goes into that config's `sam.weights_cache`.

**Data** (images are not in the repository):

```bash
uv run python scripts/data/iiif_download.py          # downloads the 16 canvases in data/candidates.csv
uv run python - <<'EOF'                               # check checksums against data/metadata.csv
import csv, hashlib
bad = [r["image_id"] for r in csv.DictReader(open("data/metadata.csv"))
       if hashlib.sha256(open(r["path"], "rb").read()).hexdigest() != r["sha256"]]
print("all 16 images match" if not bad else f"checksum mismatch: {bad}")
EOF
```

The cached manifests are not in the repository. `iiif_download.py` does not need them, because
`data/candidates.csv` already holds every canvas's IIIF Image API service URL. They are needed only
to rebuild `data/candidates.csv` from `scripts/data/selection.csv`:

```bash
uv run python scripts/data/iiif_discover.py fetch LSU1 LSU17 LSU29 LSU36 LSU170/766   # → data/manifests/
uv run python scripts/data/build_candidates.py                                       # → data/candidates.csv
```

URLs of all 62 manifests consulted are in `data/manifest_sources.csv`.

To rebuild the selection from scratch: `scripts/data/iiif_discover.py fetch LSU1 …`, then
`scripts/data/build_candidates.py`, then `scripts/data/dataset_status.py`.

**Final pipeline:**

```bash
uv run python scripts/segment.py --split dev  --out results/repro-dev
uv run python scripts/segment.py --split eval --out results/repro-eval
uv run python scripts/segment.py --images path/to/folder --out out/   # any images
```

The dev re-run reproduced EXP-004 + EXP-005 exactly, at 48 detections (orchestrator log,
2026-12-08T17:59). Expect identical detections on the same weights and library versions. Time and
memory vary with hardware.

**A single experiment:**
`uv run python experiments/EXP-00N/run.py --config experiments/EXP-00N/config.yaml --out results/repro-EXP-00N`.
Without `--out` the script writes into `results/EXP-00N/` and `data/pre_annotations/EXP-00N/`, overwriting the
published outputs, so always pass `--out` when reproducing.

**Annotation-free evaluation.** These scripts write in place: `results/<EXP>/eval/validation.json`,
`metrics.json`, `compare_*.json` and `results/leaderboard.csv`. The published `metrics.json` of later
experiments was extended by the evaluator agent (time analysis, plan criteria, visual judgement), and
re-running `evaluate.py` would replace it. Run them on a copy of the repository, or on your own
`results/repro-*` outputs, not on the published experiment folders.

```bash
# on the outputs of the reproduction runs above (results/repro-dev, results/repro-eval)
uv run python scripts/eval/validate.py repro-dev
uv run python scripts/eval/evaluate.py repro-dev                    # dev
uv run python scripts/eval/evaluate.py repro-eval --split=eval
uv run python scripts/eval/error_analysis.py repro-dev              # numbered outlines (local images)
```

**Agentic loop:** run `claude` in the repository root, then `/agents` to list the subagents.
Example request:
*"Download 10 illuminated pages from UCLA Armenian manuscripts and find a segmentation pipeline for
the labels in configs/labels.txt."* To check that delegation works for real:
`uv run python scripts/verify_architecture.py --live` (needs a Claude Code login; procedure in
`prompts/delegation_test.md`).

## 12. Creating ground truth (next step)

Pre-annotations from every experiment are in `data/pre_annotations/EXP-###/` (COCO, model output,
**not** ground truth). Step-by-step human correction instructions:
[`docs/PRE_ANNOTATION_CORRECTION.md`](docs/PRE_ANNOTATION_CORRECTION.md).

## 13. Live demonstration and prompt engineering

A reproducible live demonstration of the agentic loop on **3 dev images** with **at most 2 demo
experiments** (`EXP-D01` baseline, then `EXP-D02` chosen from the evaluator's actual recommendation).
Its outputs stay separate from the seven historical experiments (`experiments/EXP-D0N/`,
`results/EXP-D0N/`, git-ignored). Their leaderboard rows go to a separate, git-ignored
`results/demo_leaderboard.csv` (`scripts/eval/evaluate.py` routes every `EXP-D*` id there), so
`results/leaderboard.csv` and every other historical file stay unmodified.

| material | purpose |
|---|---|
| [`docs/LIVE_DEMONSTRATION.md`](docs/LIVE_DEMONSTRATION.md) | step-by-step presenter guide for Colab + Claude Code, with integrity check |
| [`prompts/prompting_methodology.md`](prompts/prompting_methodology.md) | the PRECIS framework (Problématique/Public, Ressources, Exemples, Critères de réussite, Instructions, Sortie) and how it maps onto the architecture |
| [`prompts/demo/01_architecture.md`](prompts/demo/01_architecture.md) | stage 1: architecture and guard-rails |
| [`prompts/demo/02_dataset.md`](prompts/demo/02_dataset.md) | stage 2: dataset verification (downloader) |
| [`prompts/demo/03_baseline_segmentation.md`](prompts/demo/03_baseline_segmentation.md) | stage 3: baseline EXP-D01 (detector → evaluator) |
| [`prompts/demo/04_adaptive_experiment.md`](prompts/demo/04_adaptive_experiment.md) | stage 4: EXP-D02 from the evaluator's feedback |
| [`prompts/demo/05_final_evaluation.md`](prompts/demo/05_final_evaluation.md) | stage 5: final evaluation, decision, integrity check |
| [`notebooks/live_demo.ipynb`](notebooks/live_demo.ipynb) | read-only viewer: live overlays, class-by-class masks, comparison, evaluator outputs, historical reference |
| [`prompts/historical_prompts.md`](prompts/historical_prompts.md) | the historical prompts recovered verbatim, and the ones that are missing |

## 14. Repository layout

```
CLAUDE.md, AGENTS.md          orchestrator instructions, shared rules
.claude/agents/               downloader.md, detector.md, evaluator.md
.claude/skills/               10 skills (SKILL.md each)
.claude/settings.json         permissions (ground truth write-protected)
configs/                      labels.txt, models.yaml, experiment.yaml
data/                         metadata.csv, splits.json, dataset_summary.json, candidates.csv,
                              download_log.csv, manifest_sources.csv, manifests/ (not published),
                              pre_annotations/EXP-###/,
                              annotations/ (empty: human-verified GT only), images/ (not published)
experiments/EXP-00{1..7}/     plan.md, config.yaml, run.py (+ EXP-007 probe scripts)
results/EXP-###/, FINAL-eval/ predictions.json, run_log.csv, eval/{metrics.json, errors.md,
                              recommendation.md, validation.json, compare_*.json}
results/leaderboard.csv       one row per run (accuracy columns empty: not measurable)
scripts/segment.py            FINAL pipeline (+ segment_config.yaml)
scripts/data/, scripts/eval/  downloader and evaluator tools
scripts/verify_architecture.py
prompts/                      delegation_test.md, historical_prompts.md, prompting_methodology.md,
                              demo/01..05_*.md (PRECIS demo prompts)
notebooks/live_demo.ipynb     live-demo viewer (read-only)
logs/                         orchestrator_log.md (decisions), detector/downloader/evaluator .log
docs/                         EXPERIMENTS.md, ANNOTATION_GUIDELINES.md, PRE_ANNOTATION_CORRECTION.md,
                              LIVE_DEMONSTRATION.md
```
