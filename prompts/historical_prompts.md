# Historical prompts: what the records preserve

This file lists every prompt of the project that can be **recovered verbatim from an existing record**,
and names every prompt that is **missing**. Missing prompts are **not reconstructed**: where only a
summary exists, the summary is quoted as a summary, with its source, and is never presented as the
original wording.

Recovery date: 2026-12-13. Records searched:

| record | what it contains | covers |
|---|---|---|
| Repository files (`CLAUDE.md`, `AGENTS.md`, `.claude/agents/*.md`, `.claude/skills/*/SKILL.md`, `prompts/delegation_test.md`) | standing instructions (system-level prompts) of the orchestrator, subagents and skills | whole project, current wording |
| `configs/*.yaml`, `experiments/EXP-###/config.yaml`, `scripts/segment_config.yaml` | model text prompts, verbatim | EXP-001..007, final pipeline |
| `logs/detector.log` | Florence-2 caption prompt, verbatim; run commands | EXP-001..007 |
| `logs/orchestrator_log.md` | per-step **summaries** of user requests and delegations | 2026-12-04, 2026-12-08, 2026-12-13 |
| Claude Code transcript of session `0bcfadc7…` and `~/.claude/history.jsonl` on the Colab runtime | **verbatim** user prompts | 2026-12-13 only |

**Not available:** Claude Code transcripts of the sessions of **2026-12-04** and **2026-12-08**. The
Colab runtime that ran them was reset, and no `logs/*.jsonl` session stream was saved. As a result,
the user prompts and the orchestrator → subagent task messages of those sessions are lost (section 4).

## 1. Standing instructions (verbatim, in the repository)

These files *are* the prompts. Each agent loads them as its instructions. They are referenced rather
than copied, so that there is one source.

| prompt | file | loaded by |
|---|---|---|
| Orchestrator role, delegation template, feedback loop, stopping rules | `CLAUDE.md` | main Claude Code session |
| Shared project context, global restrictions, REPORT format | `AGENTS.md` | all agents |
| downloader / detector / evaluator system prompts | `.claude/agents/{downloader,detector,evaluator}.md` | each subagent |
| 10 skill instructions | `.claude/skills/*/SKILL.md` | subagents, on demand |
| Delegation test procedure | `prompts/delegation_test.md` | orchestrator, when asked to "run the delegation test" |

Caveat: these files are recorded in their **current** state (commit `640625a`). Whether they changed
between 2026-12-04 and that commit cannot be determined, because the project was not under version
control before 2026-12-13.

## 2. Model prompts (verbatim)

### YOLOE text prompts

| set | experiments | prompts (label ← text) | record |
|---|---|---|---|
| A | EXP-001, 002, 003 | `human figure`, `animal`, `plant`, `architecture` (exact label names) | `experiments/EXP-00{1,2,3}/config.yaml` |
| B | EXP-004, 005, 006, final pipeline | human figure ← `human figure`, `person`; animal ← `animal`, `horse`, `bird`; plant ← `plant`, `tree`, `flower`; architecture ← `architecture`, `building`, `column` | `experiments/EXP-00{4,5,6}/config.yaml`, `scripts/segment_config.yaml` |
| C | EXP-007 (stage 1) | human figure ← `human figure`, `person` | `experiments/EXP-007/config.yaml` |

### Florence-2-base phrase-grounding prompt (EXP-007)

Task token `<CAPTION_TO_PHRASE_GROUNDING>` with this caption, verbatim from `logs/detector.log`:

~~~~text
donkey. horse. bird. animal. tree. plant. flower. building. column. arch. architecture.
~~~~

Phrase → label mapping: `experiments/EXP-007/config.yaml` (`florence.phrases`).

## 3. User prompts of 2026-12-13 (verbatim)

Source: Claude Code transcript of session `0bcfadc7-bbbd-48cb-aa5d-67d4de290c06` (UTC timestamps). In
this session the orchestrator worked directly at the user's request (documentation and repository
work) and **sent no task to any subagent**.

### 3.1 2026-12-13T08:04:08Z: GitHub preparation

~~~~text
Prepare the completed project for GitHub publication.

Use the existing experiment files, evaluator reports, leaderboard and orchestrator logs.

1. Complete README.md with the research question, methodology, architecture diagram, agent interactions, dataset, seven experiments, final pipeline selection, results, limitations and reproducible execution instructions.
2. Preserve and document all prompts and experimental decisions.
3. Document mobileclip2_b.ts as a YOLOE dependency.
4. Document the four canonical segmentation classes and annotation rules.
5. Prepare instructions for manual correction of pre-annotations.
6. Update .gitignore to include experimental metrics, recommendations, configurations and safe execution logs while excluding credentials, model weights, caches and images without confirmed redistribution permission.
7. Fix the invalid annotation-directory permission rule reported at startup, preserving protection against unauthorized modification of ground truth.
8. Verify the repository structure and reproducibility.

Explicitly document that quantitative accuracy metrics are unavailable because ground-truth annotations have not been validated.

Do not invent results, run additional segmentation experiments, delete previous results or publish to GitHub yet.

Return a final submission readiness checklist.
~~~~

### 3.2 2026-12-13T08:14:15Z: Portable weights cache

~~~~text
Set weights_cache to null for portability and verify that model downloading and cache handling support this value. Update the README accordingly.

Run the static architecture verification and check which files would be included in the GitHub repository. Verify that no credentials, model weights or restricted images are included.

Do not run new segmentation experiments or publish yet.
~~~~

### 3.3 2026-12-13T08:18:23Z: Private publication (first submission)

~~~~text
Finalize the repository for private GitHub publication.

- Document mobileclip2_b.ts as a required YOLOE text encoder dependency.
- Exclude downloaded UCLA manifests whose redistribution permissions are unconfirmed, but retain source URLs and dataset acquisition instructions.
- Do not add a license yet.
- Preserve all seven experiments, results, prompts, agent definitions, skills and safe execution logs.
- Initialize Git and prepare the first commit after reviewing all staged files for credentials, restricted content and unnecessary large files.

Use the commit message "Initial release: Agentic Armenian manuscript segmentation".

Do not push to GitHub yet. Report the commit status and included files.
~~~~

### 3.4 2026-12-13T08:23:08Z: Private publication (re-sent after an interrupted clarification)

Identical to 3.3. It was re-sent after the user interrupted a follow-up question about the git author identity.

~~~~text
Finalize the repository for private GitHub publication.

- Document mobileclip2_b.ts as a required YOLOE text encoder dependency.
- Exclude downloaded UCLA manifests whose redistribution permissions are unconfirmed, but retain source URLs and dataset acquisition instructions.
- Do not add a license yet.
- Preserve all seven experiments, results, prompts, agent definitions, skills and safe execution logs.
- Initialize Git and prepare the first commit after reviewing all staged files for credentials, restricted content and unnecessary large files.

Use the commit message "Initial release: Agentic Armenian manuscript segmentation".

Do not push to GitHub yet. Report the commit status and included files.
~~~~

### 3.5 2026-12-13T08:28:50Z: Live demonstration materials

~~~~text
Prepare a reproducible live demonstration for our academic presentation, emphasizing prompt engineering and agentic AI.

Create:
- prompts/historical_prompts.md — actual historical prompts recovered from available records. Clearly identify missing prompts; do not reconstruct them as historical facts.
- prompts/prompting_methodology.md — explain the PRECIS framework and its application in our architecture.
- prompts/demo/01_architecture.md
- prompts/demo/02_dataset.md
- prompts/demo/03_baseline_segmentation.md
- prompts/demo/04_adaptive_experiment.md
- prompts/demo/05_final_evaluation.md
- docs/LIVE_DEMONSTRATION.md — exact presentation instructions for Colab and Claude Code.
- notebooks/live_demo.ipynb — reusable notebook for progressive segmentation visualization.

Structure the demonstration prompts using PRECIS: Problématique/Public, Ressources, Exemples, Critères de réussite, Instructions, Sortie.

Use three development images and a maximum of two demonstration experiments. The second experiment must be determined by actual evaluator feedback, not a predefined modification.

Keep demonstration outputs separate from the seven historical experiments. Verify that the existing agents support this workflow and that the visualization paths are consistent.

Update README.md with links to the demonstration materials.

Do not execute experiments, overwrite historical results, create another commit or push to GitHub yet.
~~~~

Clarifications in the same session, also from the transcript: asked which git author identity to
use, the user chose "GitHub noreply email" but did not give the address, then declined a follow-up
question. The first commit was therefore made with a placeholder author.

## 4. Missing prompts (2026-12-04 and 2026-12-08)

The following prompts **existed but are not preserved**. The only records are summaries written by
the orchestrator in `logs/orchestrator_log.md`, quoted below **verbatim as summaries**, with line
numbers. They are *not* the user's or the orchestrator's original wording.

### 4.1 User prompts (missing)

| session | topic | what the log records (orchestrator's summary) | source |
|---|---|---|---|
| 2026-12-04 | original request: a five-step task, wording unknown | “Decision: the five steps requested by the user are complete. No stopping condition from configs/experiment.yaml was reached (4 of 6 experiments used), so nothing was promoted to scripts/segment.py and the eval split was not used.” | `logs/orchestrator_log.md` line 34 |
| 2026-12-08 | continue the loop | “User asked to continue with the evaluator's ranked recommendations. Budget: experiments 5 and 6 of 6.” | `logs/orchestrator_log.md` line 39 |
| 2026-12-08 | live-overlay requirement | “New user requirement: save each overlay to results/EXP-###/overlays/ right after its image is processed, for live viewing.” | `logs/orchestrator_log.md` line 42 |
| 2026-12-08 | budget extension and EXP-007 | “User asked for EXP-007: Florence-2 + MobileSAM for animal/plant/architecture, keeping the best human-figure approach (EXP-004/005 YOLOE), on the same dev images. Stop after EXP-007. configs/experiment.yaml was not edited (outside the orchestrator's write scope); the extension is recorded here.” | `logs/orchestrator_log.md` line 68 |

Not recorded at all: the exact list of the "five steps" of 2026-12-04, the wording of any request,
and any user message that the log does not mention.

The README example request (*"Download 10 illuminated pages from UCLA Armenian manuscripts and find
a segmentation pipeline for the labels in configs/labels.txt."*) was in the README before 2026-12-13.
It is a usage example: **no record shows whether it was sent**, and it does not match the recorded
dataset (16 images).

### 4.2 Orchestrator → subagent task messages (missing)

The Agent-tool messages the orchestrator sent followed the `CLAUDE.md` template
(`Task / Experiment / Inputs / Constraints / Expected output`), but **none is preserved verbatim**.
What each one asked can be traced, not quoted, through:

| delegation | evidence of its content |
|---|---|
| downloader, dataset (2026-12-04) | log lines 8 and 11-13; `data/dataset_summary.json` |
| detector, EXP-001..007 | `experiments/EXP-###/plan.md`, `config.yaml` (`changed_vs_previous`, `feedback_source`), log |
| evaluator, EXP-001..007, FINAL-eval | `results/*/eval/*` (outputs, not prompts), log |
| detector, promotion to `scripts/segment.py` | log lines 55-58; `scripts/segment_config.yaml` header |

### 4.3 Subagent REPORT blocks (missing)

The `## REPORT` blocks returned by the subagents are not preserved verbatim. The log records the
orchestrator's reading of each one ("Detector report received …"). The evaluator's written outputs
(`errors.md`, `recommendation.md`, `metrics.json`) are preserved in full.

## 5. How to keep prompts from now on

- Save the session transcript: before the Colab runtime is reset, copy
  `~/.claude/projects/<project-folder>/*.jsonl` to a safe place, or run non-interactive sessions with
  `--output-format stream-json` (as `scripts/verify_architecture.py --live` does). `logs/*.jsonl` is
  git-ignored because it may contain session metadata: review it before committing anything from it.
- The live-demonstration prompts are written in full in `prompts/demo/`. Delegation messages created
  during the demo are preserved only if the transcript is saved (`docs/LIVE_DEMONSTRATION.md`, step 7).
