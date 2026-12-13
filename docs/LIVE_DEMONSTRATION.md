# Live demonstration: presenter's guide (Google Colab + Claude Code)

A reproducible, about 30-minute live demonstration of the agentic loop, with an emphasis on **prompt
engineering (PRECIS)** and **agentic AI** (orchestrator → downloader → detector → evaluator → decision).

| | |
|---|---|
| Images | 3 dev images: **LSU1_0035** (page), **LSU1_0197** (page), **LSU1_0130** (illumination) |
| Experiments | at most 2: **EXP-D01** (baseline), **EXP-D02** (chosen from the evaluator's recommendation for EXP-D01) |
| Prompts | `prompts/demo/01…05_*.md` (PRECIS); method: `prompts/prompting_methodology.md` |
| Viewer | `notebooks/live_demo.ipynb` (read-only) |
| Historical study | EXP-001…007 and FINAL-eval: **read-only**, used only as reference |
| Ground truth | none, so **no accuracy metric** is shown; time, memory and pre-registered visual criteria only |

## How the demo stays separate from the historical study

| item | demo | historical (never modified) |
|---|---|---|
| experiment folders | `experiments/EXP-D01/`, `experiments/EXP-D02/` | `experiments/EXP-001…007/` |
| results | `results/EXP-D01/`, `results/EXP-D02/` (git-ignored) | `results/EXP-001…007/`, `results/FINAL-eval/` |
| leaderboard | `results/demo_leaderboard.csv` (git-ignored; `evaluate.py` routes every `EXP-D*` id here) | `results/leaderboard.csv` |
| pipeline code | reused read-only (`scripts/segment.py`, `experiments/EXP-007/run.py` as a pattern) | `scripts/segment.py`, `scripts/segment_config.yaml` |
| pre-annotations | none written | `data/pre_annotations/` |
| eval split | not used | scored once (FINAL-eval) |
| shared files that *do* change | appended lines in `logs/*.log` and `logs/orchestrator_log.md` | — |

The `EXP-D0N` ids fall inside the agents' existing write scopes (`experiments/EXP-*/`,
`results/EXP-*/`, `results/EXP-*/eval/`; see `.claude/agents/*.md`). The only scope addition for the
demo is `results/demo_leaderboard.csv` in the evaluator's write list. The `D` prefix cannot collide
with the historical three-digit ids, and `scripts/eval/evaluate.py` uses it to keep demo rows out of
the historical leaderboard.

---

## Step 0: Before the presentation day (once)

1. **Commit the demo materials** (`prompts/`, `docs/`, `notebooks/`, README) so that the integrity
   check in step 6 compares against a commit that already contains them. (Not done yet: no commit
   has been made since `640625a`.)
2. Do a **full rehearsal** on a fresh Colab runtime with steps 1-6. Afterwards **move** (do not
   delete) the rehearsal outputs out of the way so the live run starts clean:
   `mkdir -p /content/drive/MyDrive/demo_rehearsal && mv experiments/EXP-D0? results/EXP-D0? results/demo_leaderboard.csv /content/drive/MyDrive/demo_rehearsal/`
3. Keep the rehearsal transcript (step 7) as a fallback recording.

## Step 1: Colab runtime (5 min before the talk)

1. Open `notebooks/live_demo.ipynb` in Colab (from Drive: *Open with → Google Colaboratory*). Runtime
   type: **CPU** is enough.
2. Run **section 1** of the notebook. It mounts Drive and prints `ROOT = /content/drive/MyDrive/agentic_project/illuminations-agents`.
   If your copy is elsewhere, edit `CANDIDATES` or set `DEMO_ROOT`.
3. Open a terminal: Colab menu **Tools → Terminal** (or the terminal icon in the left bar).

## Step 2: Environment (terminal)

```bash
cd /content/drive/MyDrive/agentic_project/illuminations-agents
export UV_PROJECT_ENVIRONMENT=/content/venv     # keep the virtualenv on local disk, not on Drive
export HF_HOME=/content/drive/MyDrive/agentic_project/hf_cache   # optional: Florence-2 cache survives runtime resets
uv --version || curl -LsSf https://astral.sh/uv/install.sh | sh
uv sync --extra vlm                              # vlm extra only matters if stage 4 needs Florence-2

# Claude Code (Colab provides Node.js)
command -v claude || npm install -g @anthropic-ai/claude-code
claude --version
```

**Model weights.** `yoloe-26s-seg.pt` and the required text encoder `mobileclip2_b.ts` are cached in
`<repo>/.weights/` on Drive (git-ignored; `weights_cache: null`). They survive runtime resets. If the
folder is missing, the first run downloads about 285 MB.

**Optional pre-warm** (only needed if stage 4 ends up using Florence-2 + MobileSAM; avoids a
download during the talk):

```bash
uv run python -c "
from transformers import AutoProcessor, AutoModelForCausalLM
r = '5ca5edf5bd017b9919c05d08aebef5e4c7ac3bac'
AutoProcessor.from_pretrained('microsoft/Florence-2-base', revision=r, trust_remote_code=True)
AutoModelForCausalLM.from_pretrained('microsoft/Florence-2-base', revision=r, trust_remote_code=True)"
(cd .weights && uv run python -c "from ultralytics import SAM; SAM('mobile_sam.pt')")
```

## Step 3: Pre-flight checks (terminal, about 1 min)

```bash
uv run python scripts/verify_architecture.py                   # → "All checks passed."
ls experiments/EXP-D0? results/EXP-D0? results/demo_leaderboard.csv 2>/dev/null   # → nothing (clean start)
git status --short                                             # → clean (after step 0.1)
uv run python -c "
import csv, hashlib
for r in csv.DictReader(open('data/metadata.csv')):
    if r['image_id'] in ('LSU1_0035','LSU1_0197','LSU1_0130'):
        ok = hashlib.sha256(open(r['path'],'rb').read()).hexdigest() == r['sha256']
        print(r['image_id'], r['level'], 'sha256 ok' if ok else 'MISMATCH')"
```

If the images are missing, either run `uv run python scripts/data/iiif_download.py` now, or let
stage 2 show the downloader fetching them (adds about 1-2 min and needs network access).

Then start Claude Code **in the repository root** (it must load `CLAUDE.md` and `.claude/`):

```bash
claude --permission-mode acceptEdits
```

`acceptEdits` auto-approves file edits so the audience is not stuck on prompts. The deny rules in
`.claude/settings.json` (ground truth, `rm -rf`, `pip install`, `sudo`) are **still enforced**, and
Bash commands outside the allow-list still ask. On a new runtime, log in once with `/login` (it prints
a URL; paste the code back). Type `/agents` to show the three subagents to the audience.

## Step 4: Screen layout

- **Left:** Colab notebook (viewer). **Right:** the Colab terminal with Claude Code.
- A third tab with the prompt file of the current stage open (`prompts/demo/0N_*.md`) to copy from.
  Copy **only the block under "Prompt to paste"**; the presenter notes stay private.

## Step 5: Run the five stages

| stage | paste into Claude Code | in the notebook | what to say / show | about |
|---|---|---|---|---|
| 1 | `prompts/demo/01_architecture.md` | — | README §3 diagram; PRECIS headings in the prompt; enforced guard-rails | 3 min |
| 2 | `prompts/demo/02_dataset.md` | — | the delegation message (PRECIS → `CLAUDE.md` template) and the downloader's REPORT | 3 min |
| 3 | `prompts/demo/03_baseline_segmentation.md` | **before pasting:** `watch("EXP-D01")`; after: `progressive("EXP-D01", "LSU1_0130")`, `show_eval("EXP-D01")`, `reproduction_check()` | overlays appearing live; the evaluator's ranked recommendation | 8 min |
| 4 | `prompts/demo/04_adaptive_experiment.md` | **before pasting:** `show_eval("EXP-D01")` (point at rank 1), then `watch("EXP-D02")`; after: `show_plan("EXP-D02")`, `compare("EXP-D01", "EXP-D02")` | the prompt contains **no change**: the plan's `feedback_source` names the recommendation | 10 min |
| 5 | `prompts/demo/05_final_evaluation.md` | `historical()`, `show_md(R("EXP-D02")/"eval"/"demo_summary.md")`, `demo_log()`, `integrity_check()` | decision on measurable and pre-registered criteria; accuracy not measurable; historical files untouched | 5 min |

Rules during the run:
- Paste the stages **in order, in the same Claude Code session**. Do not type extra instructions that
  name a model change: it would invalidate the claim that EXP-D02 comes from the evaluator.
- If Claude Code asks to approve a Bash command, read it aloud and approve only if it stays inside the
  stage's *Ressources*. **Deny** anything that writes to `experiments/EXP-00*`, `results/EXP-00*`,
  `results/FINAL-eval`, `scripts/segment*` or `data/`.
- If the time budget is tight, stages 1 and 2 can be shown from the rehearsal transcript, and the
  live part can start at stage 3.

## Step 6: Integrity check and clean-up (after stage 5)

In the notebook: `integrity_check()`. Or in the terminal:

```bash
git diff --name-only HEAD -- experiments/EXP-00? results/EXP-00? results/FINAL-eval \
    data/pre_annotations data/annotations scripts/segment.py scripts/segment_config.yaml   # → empty
git diff HEAD -- results/leaderboard.csv        # → empty (historical leaderboard untouched)
cat results/demo_leaderboard.csv                # → header + EXP-D01 and EXP-D02 rows
git status --short                              # → only appended logs (keep or `git checkout -- logs/`)
```

Demo outputs (`experiments/EXP-D0?/`, `results/EXP-D0?/`, `results/demo_leaderboard.csv`) are git-ignored. Keep them on Drive as the
record of the presentation, or move them to an archive folder.

## Step 7: Preserve the prompts actually exchanged

Claude Code stores the session transcript on the runtime's local disk, which is lost when the runtime
resets. This was the reason the 2026-12-04/08 delegation messages were lost
(`prompts/historical_prompts.md`, §4). Right after the talk:

```bash
mkdir -p /content/drive/MyDrive/agentic_project/demo_records
cp ~/.claude/projects/*illuminations-agents*/*.jsonl /content/drive/MyDrive/agentic_project/demo_records/
```

The transcript contains every delegation message and REPORT verbatim. Review it before sharing:
it can contain session metadata. It is kept outside the repository.

## Troubleshooting

| symptom | cause | action |
|---|---|---|
| `watch` stays at 0/3 | detector still planning, or wrote to another folder | check `results/` for the folder name; the prompts require `results/EXP-D0N/` |
| overlays appear but `predictions.json` is missing | `scripts/segment.py` writes it at the end of the run | wait for the run to finish |
| stage 4 chooses something slow (Florence-2) | the evaluator's rank 1 | expected; about 30 s/img (historical EXP-007). Pre-warm in step 2 |
| `verify_architecture.py` fails | settings or agent files changed | fix before the talk; do not present with a failing check |
| Claude Code not logged in | new runtime | `/login` inside Claude Code |
| `integrity_check()` lists a historical file | an agent wrote outside its scope | say so to the audience, then restore it with `git checkout -- <file>` |
| `results/leaderboard.csv` changed | `evaluate.py` was run with a non-`EXP-D` id, or an outdated copy of it | report it; restore with `git checkout -- results/leaderboard.csv` |
