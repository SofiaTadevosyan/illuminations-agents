"""Shared read-only helpers for the evaluator scripts."""
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def log(msg):
    line = f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {msg}"
    print(line)
    with open(ROOT / "logs/evaluator.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")


def labels():
    rows = (ROOT / "configs/labels.txt").read_text(encoding="utf-8").splitlines()
    return [r.split("|")[0].strip() for r in rows if r.strip() and not r.startswith("#")]


def gt_files():
    """Verified ground truth only: data/annotations/ (never data/pre_annotations/)."""
    return sorted(str(p.relative_to(ROOT)) for p in (ROOT / "data/annotations").rglob("*")
                  if p.is_file() and not p.name.startswith("."))


def predictions(exp):
    return json.loads((ROOT / "results" / exp / "predictions.json").read_text())
