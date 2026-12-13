"""Verify the agentic architecture.

  uv run python scripts/verify_architecture.py                 # static checks
  uv run python scripts/verify_architecture.py --live          # + real Claude Code feedback-loop test
  uv run python scripts/verify_architecture.py --log FILE      # re-check an existing stream-json log

The live test passes only if Claude Code itself invoked the subagents, in the
order downloader → detector → evaluator → detector → evaluator, each returned a
REPORT, and the second experiment cites the evaluator's recommendation.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "downloader": ["iiif-discovery", "image-download", "dataset-management"],
    "detector": ["model-inference", "visual-prompting", "vlm-analysis", "pipeline-experimentation"],
    "evaluator": ["annotation-validation", "segmentation-evaluation", "error-analysis"],
}
LOOP = ["downloader", "detector", "evaluator", "detector", "evaluator"]
SKILL_SECTIONS = ["Purpose", "Permitted operations", "Required inputs", "Instructions", "Expected outputs"]
errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)
    return cond


def front_matter(path):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", path.read_text(encoding="utf-8"), re.S)
    if not check(m, f"{path}: missing YAML front matter"):
        return {}, ""
    return yaml.safe_load(m.group(1)) or {}, m.group(2)


# ---------------------------------------------------------------- static
def static_checks():
    for f in ["AGENTS.md", "CLAUDE.md", "pyproject.toml", "configs/labels.txt",
              "configs/models.yaml", "configs/experiment.yaml", ".claude/settings.json",
              "prompts/delegation_test.md"]:
        check((ROOT / f).exists(), f"missing {f}")
    for d in ["data/examples", "data/images", "data/annotations", "data/pre_annotations",
              "scripts", "experiments", "results", "prompts", "logs"]:
        check((ROOT / d).is_dir(), f"missing directory {d}")

    for agent, skills in EXPECTED.items():
        fm, _ = front_matter(ROOT / f".claude/agents/{agent}.md")
        check(fm.get("name") == agent, f"{agent}: name field is {fm.get('name')!r}")
        check(isinstance(fm.get("skills"), list), f"{agent}: 'skills' must be a YAML list")
        declared = fm.get("skills") or []
        check(sorted(declared) == sorted(skills), f"{agent}: skills {declared} != {skills}")
        tools = [t.strip() for t in str(fm.get("tools", "")).split(",")]
        check(fm.get("tools") and "Skill" not in tools,
              f"{agent}: needs an explicit tools list without Skill (limits it to its preloaded skills)")
        for s in skills:
            sfm, sbody = front_matter(ROOT / f".claude/skills/{s}/SKILL.md")
            check(sfm.get("name") == s and sfm.get("description"), f"skill {s}: bad name/description")
            check(not sfm.get("disable-model-invocation"), f"skill {s}: cannot be preloaded")
            for sec in SKILL_SECTIONS:
                check(f"## {sec}" in sbody, f"skill {s}: missing section '{sec}'")
        print(f"  {agent:<10} tools=[{', '.join(tools)}] skills={declared}")
    check("WebFetch" not in str(front_matter(ROOT / ".claude/agents/evaluator.md")[0].get("tools")),
          "evaluator must not have WebFetch")
    check("Edit" not in str(front_matter(ROOT / ".claude/agents/evaluator.md")[0].get("tools")),
          "evaluator must not have Edit")

    for s in ["model-inference", "annotation-validation", "segmentation-evaluation"]:
        check("configs/labels.txt" in (ROOT / f".claude/skills/{s}/SKILL.md").read_text(),
              f"skill {s} does not read configs/labels.txt")
    labels = [l for l in (ROOT / "configs/labels.txt").read_text().splitlines()
              if l.strip() and not l.startswith("#")]
    check(labels, "labels.txt is empty")
    models = yaml.safe_load((ROOT / "configs/models.yaml").read_text())
    check(set(models.get("families", {})) == {"yolo", "yoloe", "sam", "vlm"},
          "models.yaml families must be yolo, yoloe, sam, vlm")
    exp = yaml.safe_load((ROOT / "configs/experiment.yaml").read_text())
    check({"budget", "key_metric", "acceptance"} <= set(exp), "experiment.yaml needs budget, key_metric, acceptance")
    check(exp.get("key_metric") != "mean_iou_matched", "key metric must account for missed objects")
    deny = json.loads((ROOT / ".claude/settings.json").read_text())["permissions"]["deny"]
    # Claude Code checks every file-writing tool (Edit, Write, NotebookEdit) against Edit(path) rules;
    # Write(path) rules are accepted but never match, so they give no protection.
    check("Edit(/data/annotations/**)" in deny,
          "ground truth not protected in settings.json (need Edit(/data/annotations/**))")
    check(not any(r.startswith(("Write(", "MultiEdit(", "NotebookEdit(")) and r.endswith(")") and "(*)" not in r
                  for r in deny),
          "settings.json has Write/MultiEdit/NotebookEdit path rules, which never match; use Edit(path)")
    print(f"  labels={labels}  key_metric={exp.get('key_metric')}  budget={exp.get('budget')}")


# ---------------------------------------------------------------- live
def run_claude(log):
    status = subprocess.run(["claude", "auth", "status"], capture_output=True, text=True)
    if '"loggedIn": true' not in status.stdout:
        errors.append("Claude Code is not logged in (run `claude` once and sign in)")
        return False
    cmd = ["claude", "-p", "Run the delegation test.", "--output-format", "stream-json",
           "--verbose", "--permission-mode", "acceptEdits"]
    print("  running:", " ".join(cmd), "(can take 20–60 min on CPU)")
    with open(log, "w") as fh:
        subprocess.run(cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT, timeout=4 * 3600)
    return True


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(c.get("text", "") for c in content or [] if isinstance(c, dict))


def check_log(log):
    events = []
    for line in Path(log).read_text().splitlines():
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    check(events, f"{log}: no stream-json events (Claude Code did not run)")

    init = next((e for e in events if e.get("type") == "system" and e.get("subtype") == "init"), {})
    loaded = [a if isinstance(a, str) else a.get("name") for a in init.get("agents", [])]
    print(f"  agents loaded by Claude Code: {loaded}")
    for a in EXPECTED:
        check(a in loaded, f"Claude Code did not load agent '{a}'")

    calls, results, child_tools = [], {}, {}
    for e in events:
        parent = e.get("parent_tool_use_id")
        for c in e.get("message", {}).get("content", []) if isinstance(e.get("message"), dict) else []:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "tool_use":
                if parent:
                    child_tools.setdefault(parent, []).append(c.get("name"))
                elif c.get("name") in ("Agent", "Task"):
                    calls.append((c["id"], c["input"].get("subagent_type"), c["input"].get("prompt", "")))
            if c.get("type") == "tool_result" and not parent:
                results[c.get("tool_use_id")] = (c.get("is_error", False), text_of(c.get("content")))

    print("  delegations:")
    for cid, agent, _ in calls:
        err, out = results.get(cid, (True, ""))
        used = [s for s in EXPECTED.get(agent, []) if s in out]
        ok = (not err) and "REPORT" in out and bool(child_tools.get(cid))
        print(f"    {agent:<10} ok={ok} subagent_tool_calls={len(child_tools.get(cid, []))} skills_reported={used}")
        check(ok, f"{agent} invocation {cid} failed, returned no REPORT, or did no work")
        check(used, f"{agent} invocation {cid}: REPORT names none of its assigned skills")

    # required order as a subsequence
    seq, i = [a for _, a, _ in calls], 0
    for a in seq:
        if i < len(LOOP) and a == LOOP[i]:
            i += 1
    check(i == len(LOOP), f"loop order {seq} does not contain {' → '.join(LOOP)}")

    # second experiment must answer the evaluator's feedback
    det = [p for _, a, p in calls if a == "detector"]
    check(len(det) >= 2 and re.search(r"EXP-001|recommendation", det[1] if len(det) > 1 else ""),
          "second detector request does not reference EXP-001 feedback")
    rec = ROOT / "results/EXP-001/eval/recommendation.md"
    cfg1, cfg2 = ROOT / "experiments/EXP-001/config.yaml", ROOT / "experiments/EXP-002/config.yaml"
    if check(rec.exists() and cfg1.exists() and cfg2.exists(), "missing EXP-001 recommendation or EXP-001/002 config"):
        c2 = yaml.safe_load(cfg2.read_text()) or {}
        check("EXP-001" in str(c2.get("feedback_source", "")), "EXP-002 feedback_source does not cite EXP-001")
        check(c2.get("changed_vs_previous"), "EXP-002 has no changed_vs_previous")
        check(cfg2.stat().st_mtime > rec.stat().st_mtime, "EXP-002 config predates the recommendation")
        check(cfg1.read_text() != cfg2.read_text(), "EXP-002 config identical to EXP-001")
    olog = ROOT / "logs/orchestrator_log.md"
    check(olog.exists() and "DELEGATION-TEST" in olog.read_text(), "no DELEGATION-TEST decision in logs/orchestrator_log.md")


if __name__ == "__main__":
    print("Static checks")
    static_checks()
    if "--live" in sys.argv or "--log" in sys.argv:
        print("Live checks")
        log = sys.argv[sys.argv.index("--log") + 1] if "--log" in sys.argv else ROOT / "logs/delegation_test.jsonl"
        if "--log" in sys.argv or run_claude(log):
            check_log(log)
    print("\nFAILED:\n- " + "\n- ".join(errors) if errors else "\nAll checks passed.")
    sys.exit(1 if errors else 0)
