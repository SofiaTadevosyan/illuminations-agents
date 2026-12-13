# AGENTS.md — Shared project context

Every agent in this repository (orchestrator and subagents) follows this file.

## Project

**Adaptive Segmentation of Armenian Manuscript Illuminations Using Agentic AI**

Goal: an agentic system that annotates and segments the visual elements inside
Armenian manuscript illuminations (figures, halos, architecture, ornaments, …)
using **lightweight pretrained models only**, with no task-specific training.
The final product is a **reusable segmentation script chosen through
experimentation**, not a script fixed in advance.

## Data

- Source: UCLA Armenian Manuscripts collection, accessed through **IIIF**
  (Presentation API manifests + Image API). Index of digitized manuscripts:
  https://www.armenian-manuscripts-index.com/
- `data/images/` — downloaded images (one sub-folder per manuscript).
- `data/annotations/` — **verified ground truth, read-only for every agent** (also
  blocked in `.claude/settings.json`). Only a human adds files here.
- `data/pre_annotations/EXP-###/` — model-generated pre-annotations (detector output
  in COCO format) that a human may correct and then copy into `data/annotations/`.
- `data/splits.json` — `dev` and `eval` image lists, **split by manuscript** where
  feasible (no manuscript in both). The loop uses `dev`; `eval` is scored once at the end.
- `data/examples/` — manually annotated example(s) defining the expected format.
- `data/metadata.csv` — one row per image: source manifest, canvas, IIIF URL,
  licence/attribution, local path, download date.

## Configuration (single source of truth)

- `configs/labels.txt` — segmentation vocabulary, one class per line. **Never
  hard-code labels**; always read this file.
- `configs/models.yaml` — permitted model families, weights and defaults. A
  model not listed there must not be used.
- `configs/experiment.yaml` — experiment budget, key metric, acceptance criteria.

## Agents

| Agent | Role | Skills |
|---|---|---|
| Orchestrator (main session, `CLAUDE.md`) | Plans, delegates, reads reports, decides the next experiment or stops | — |
| `downloader` | IIIF discovery, download, dataset metadata | iiif-discovery, image-download, dataset-management |
| `detector` | Writes and runs segmentation experiments | model-inference, visual-prompting, vlm-analysis, pipeline-experimentation |
| `evaluator` | Validates annotations, computes metrics, analyses errors, recommends | annotation-validation, segmentation-evaluation, error-analysis |

## Global restrictions

1. **No training, fine-tuning, or image-preprocessing experiments.** Images are
   fed to models as downloaded (resizing done internally by the model is fine).
2. **Models do the segmentation.** No agent may draw, paint, or hand-craft masks
   or boxes. Post-processing of model outputs (NMS, thresholds, mask/box merging,
   label mapping) is allowed and must be logged.
3. Only models listed in `configs/models.yaml` (lightweight YOLO, YOLOE, SAM
   variants, small VLMs). CPU must remain sufficient.
4. **Ground truth and predictions are never edited to improve scores.** Model
   outputs go to `results/` or `data/pre_annotations/`, never to `data/annotations/`.
5. Python only, dependencies managed with **uv** (`uv add`, `uv run`). No global pip.
6. Each agent stays inside its role; cross-role work is requested through the
   orchestrator.

## Experiment layout

```
experiments/EXP-###/      plan.md, run.py (script used), config.yaml (models, prompts, thresholds)
results/EXP-###/          predictions.json (COCO-style), overlays/*.jpg, run_log.csv (time, memory)
results/EXP-###/eval/     metrics.json, errors.md, recommendation.md
scripts/                  reusable scripts written by agents; final pipeline = scripts/segment.py
prompts/                  text/visual prompt sets used by the detector
logs/orchestrator_log.md  decision log of the feedback loop
```

## Report format (every subagent ends with this block)

```
## REPORT
status: success | partial | failed
task: <one line>
skills_used: <skills applied in this task>
outputs: <paths>
findings: <3–6 bullets>
limitations: <bullets>
recommendation: <next action for the orchestrator>
```
