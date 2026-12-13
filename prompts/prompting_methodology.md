# Prompting methodology: PRECIS in an agentic segmentation system

This document explains how the prompts of the live demonstration (`prompts/demo/`) are built with the
**PRECIS** framework, and how each PRECIS element maps to a part of the agent architecture.

> **Scope and honesty note.** PRECIS is used here as the structure for the **demonstration prompts
> written on 2026-12-13**. The historical prompts of EXP-001..007 (2026-12-04 / 2026-12-08) were *not*
> written with PRECIS. As far as any record shows, they followed the `CLAUDE.md` delegation template,
> and most of them are lost (`prompts/historical_prompts.md`). No historical result should be
> attributed to PRECIS.

## 1. The framework

| letter | element | question it answers | failure it prevents |
|---|---|---|---|
| **P** | *Problématique / Public*: problem and audience | What is the problem, why does it matter, and who (which agent, which human audience) receives the output? | an agent solving a different problem, or writing for the wrong reader |
| **R** | *Ressources*: resources | Which files, models, tools, data and budget may be used, and which are forbidden? | hallucinated inputs, forbidden models, scope creep |
| **E** | *Exemples*: examples | What does a good output look like? A reference file, a previous run or a format sample. | format drift and vague answers |
| **C** | *Critères de réussite*: success criteria | How will we know the step succeeded, *before* we see the result? | moving goalposts and post-hoc rationalisation |
| **I** | *Instructions* | Ordered steps, constraints and stop conditions | skipped steps and unsafe actions |
| **S** | *Sortie*: output | Exact paths, formats and the closing report block | unparseable outputs that break the next agent |

PRECIS is a **prompt-writing checklist**, not a model feature. Its value in an agentic system is that
every hand-off between agents becomes explicit and checkable.

## 2. Why PRECIS fits a multi-agent loop

In a single chat, a missing element can be repaired by the next user turn. In this architecture,
**subagents start cold**: they do not see the conversation, only the task message the orchestrator
writes (`CLAUDE.md`, *Delegation*). Each missing PRECIS element therefore becomes a concrete failure:

| missing element | observed or likely failure in this project |
|---|---|
| P | the detector optimises detections per image instead of correct classes |
| R | the detector uses a model not in `configs/models.yaml`, or writes into `results/EXP-00N/` (historical) |
| E | the evaluator invents a new report format that the orchestrator cannot compare |
| C | "improvement" is judged on detection counts, which the evaluator showed can rise while quality falls (EXP-003, EXP-006) |
| I | the second experiment is chosen before the evaluator speaks, which breaks the feedback loop |
| S | the next agent cannot find `recommendation.md`, so the loop stalls |

## 3. Where each element lives in the architecture

PRECIS is applied at **two levels**: standing instructions, which are loaded on every call, and task
prompts, which are written for each delegation.

| element | standing level (files every agent reads) | task level (the demo prompt and the orchestrator's delegation message) |
|---|---|---|
| **P** | `AGENTS.md` (project goal); agent `description` lines in `.claude/agents/*.md` | the problem of this step, and the audience: orchestrator, subagent, and the presentation audience |
| **R** | `configs/models.yaml` (permitted models), `configs/labels.txt` (vocabulary), agent *Permissions* sections, `.claude/settings.json` (enforced denies) | the exact image list, experiment ids `EXP-D01`/`EXP-D02`, time budget |
| **E** | `data/examples/` (empty, so no visual exemplars exist); historical runs as format references (`results/EXP-005/`) | "same format as `results/EXP-005/eval/recommendation.md`" |
| **C** | `configs/experiment.yaml` (acceptance criteria); evaluator skill *segmentation-evaluation* | measurable criteria (s/img, MB) plus a pre-registered visual criterion stated before the run |
| **I** | `CLAUDE.md` feedback loop; skill step lists | numbered steps of this demo stage, with explicit "do not" lines |
| **S** | `## REPORT` block (`AGENTS.md`); experiment layout (`experiments/`, `results/`) | exact output paths and the closing REPORT |

The orchestrator's delegation template in `CLAUDE.md` is a compressed form of PRECIS:

| `CLAUDE.md` template field | PRECIS |
|---|---|
| `Task:` | P + I |
| `Experiment:` / `Inputs:` | R |
| `Constraints:` (from the previous evaluation) | R + C, and the feedback link |
| `Expected output:` + REPORT | S |
| *(no field)* | **E**, which is often missing. The demo prompts ask the orchestrator to add a reference example to each delegation. |

## 4. The feedback rule as a PRECIS constraint

The scientific claim of the demonstration is that **the second experiment is chosen by the evaluator,
not by the presenter**. PRECIS makes this testable:

- `04_adaptive_experiment.md` contains **no model change**. Its *Ressources* point to the evaluator's
  file `results/EXP-D01/eval/recommendation.md`, and its *Instructions* say to implement the
  highest-ranked recommendation that is feasible within the stated *Ressources*.
- Its *Critères de réussite* require that `experiments/EXP-D02/plan.md` cites
  `feedback_source: results/EXP-D01/eval/recommendation.md (rank N)`, and that the audience can check
  the rank against that file.
- The success criterion of EXP-D02 is copied from the evaluator's own "it helped if" line. It is not
  written by the presenter.

## 5. Ground truth: what the criteria can and cannot check

`data/annotations/` is empty, so mask AP, recall and F1 are **not measurable**, in the demo as in the
seven historical experiments. Every demo prompt therefore separates:

- **measurable criteria**: time per image ≤ 30 s and peak memory ≤ 4000 MB (`configs/experiment.yaml`),
  validity of the COCO output, output paths;
- **pre-registered visual criteria**: written *before* the run (for example "the fisherman in
  LSU1_0197 is labelled `human figure`") and judged by the evaluator on overlays, explicitly labelled as
  visual judgement.

## 6. Prompt-engineering techniques used in the system

These techniques are visible in the experiment configs and logs, independent of PRECIS:

| technique | where | evidence (visual judgement, no ground truth) |
|---|---|---|
| Label-only text prompts (baseline) | YOLOE set A, EXP-001..003 | many misses; fisherman labelled `animal` (EXP-001) |
| **Synonym expansion** mapped back to canonical labels | YOLOE set B, EXP-004/005, final pipeline | the single most useful change: 7/8 kings found (EXP-005) |
| Threshold lowering instead of prompting | EXP-003, EXP-006 | correct and wrong detections share a score range; rejected |
| Multi-phrase grounding caption for a VLM | Florence-2, EXP-007 | first architecture and donkey; too slow and imprecise; rejected |
| Structured agent prompts (roles, permissions, REPORT schema) | `.claude/agents/*.md`, `AGENTS.md` | every historical step produced a parseable REPORT (log) |
| Pre-registered success criteria in plans | `experiments/EXP-00{3..7}/plan.md` ("it helped if") | let the evaluator reject EXP-006 and EXP-007 on their own terms |

## 7. Demo prompt files

| file | stage | delegates to |
|---|---|---|
| `prompts/demo/01_architecture.md` | show and check the architecture | none (orchestrator runs the static check) |
| `prompts/demo/02_dataset.md` | verify the 3 demo images | downloader |
| `prompts/demo/03_baseline_segmentation.md` | EXP-D01 baseline + evaluation | detector, then evaluator |
| `prompts/demo/04_adaptive_experiment.md` | EXP-D02, chosen from the evaluator's recommendation | detector, then evaluator |
| `prompts/demo/05_final_evaluation.md` | comparison, decision, integrity check | evaluator |

Each file has the same layout: a **Presenter notes** box (not pasted), then the **prompt to paste**,
whose six headings are P, R, E, C, I, S.
