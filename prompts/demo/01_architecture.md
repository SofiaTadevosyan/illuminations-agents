# Demo 1: Architecture and guard-rails

> **Presenter notes (not pasted)**
> - Duration: about 2-3 min. No subagent is called; the orchestrator reads files and runs one static check.
> - Show on screen: README §3 diagram, then this prompt, then the orchestrator's answer.
> - Point out: the orchestrator *coordinates* but does no specialised work (`CLAUDE.md`). The permissions
>   are enforced by Claude Code (`.claude/settings.json`), not only requested in text.
> - If the static check fails, stop the demo and fix the reported item. Every later step depends on it.

## Prompt to paste

~~~~markdown
DEMO STAGE 1/5: architecture check (live demonstration, academic audience)

**P: Problématique / Public**
We are about to demonstrate, live, an agentic system that segments Armenian manuscript illuminations
with lightweight pretrained models only. Before any experiment, the audience (researchers, not all of
them programmers) must see who does what and which guard-rails are enforced. You are the orchestrator
defined in CLAUDE.md.

**R: Ressources**
- Read only: CLAUDE.md, AGENTS.md, .claude/agents/*.md, .claude/skills/*/SKILL.md, .claude/settings.json,
  configs/labels.txt, configs/models.yaml, configs/experiment.yaml.
- You may run: `uv run python scripts/verify_architecture.py` (static checks only, never `--live`).
- Do NOT delegate to any subagent in this stage. Do NOT run any model.
- Demonstration ids for this session: EXP-D01 and EXP-D02 only. The historical experiments
  EXP-001..EXP-007 and FINAL-eval are read-only reference material for the whole demonstration.

**E: Exemples**
Format reference for the agent table: README.md §3, table "Agent | Definition | Role | May write".

**C: Critères de réussite**
- The static check prints "All checks passed".
- Your table names the 3 subagents, their skills, and their write scopes exactly as written in their
  definition files (no invented permissions).
- You state that EXP-D01/EXP-D02 outputs go to experiments/EXP-D0N/ and results/EXP-D0N/, and you
  confirm from the agent definitions that the detector and evaluator may write there (pattern EXP-*).
- You state that data/annotations/ is empty, so accuracy metrics are not measurable in this demo.

**I: Instructions**
1. Run the static check and quote its last line.
2. Build the agent table from the definition files.
3. List the enforced deny rules from .claude/settings.json and explain in one sentence each.
4. Read configs/experiment.yaml and list which acceptance criteria are measurable without ground truth.
5. Append to logs/orchestrator_log.md a heading `## <UTC time> DEMO session start (EXP-D01..D02)`
   with one line: "Live demonstration; historical EXP-001..007 read-only; max 2 demo experiments;
   3 dev images: LSU1_0035, LSU1_0197, LSU1_0130."

**S: Sortie**
A message of at most 25 lines for the audience: (1) one-paragraph architecture summary, (2) the
agent table, (3) guard-rails, (4) measurable vs not measurable criteria, (5) the check result.
No files other than the log line.
~~~~
