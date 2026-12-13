"""Compare EXP-007 human-figure detections with EXP-004 (illumination) and EXP-005 (page), and print
per-image x per-label counts. Reads only results/ files (no ground truth).
  uv run python experiments/EXP-007/check_human_figure.py
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R = ROOT / "results"
new = json.loads((R / "EXP-007/predictions.json").read_text())
cats = {c["id"]: c["name"] for c in new["categories"]}
hf = [k for k, v in cats.items() if v == "human figure"][0]

print("per image x per label (EXP-007):")
cnt = Counter((a["image_id"], a["category_id"]) for a in new["annotations"])
print("image_id level " + " | ".join(cats.values()))
for im in new["images"]:
    print(im["image_id"], im["level"], [cnt[(im["id"], c)] for c in cats])
print("total", [sum(cnt[(im["id"], c)] for im in new["images"]) for c in cats])

ok = True
for level, old_exp in (("illumination", "EXP-004"), ("page", "EXP-005")):
    sub = json.loads((R / f"EXP-007/predictions_{level}.json").read_text())
    old = json.loads((R / f"{old_exp}/predictions.json").read_text())
    assert [(i["id"], i["image_id"]) for i in sub["images"]] == [(i["id"], i["image_id"]) for i in old["images"]], level
    key = lambda a: (a["image_id"], tuple(a["bbox"]), a["score"], a["prompt"])
    a_new = sorted(key(a) for a in sub["annotations"] if a["category_id"] == hf)
    a_old = sorted(key(a) for a in old["annotations"] if a["category_id"] == hf)
    seg_same = sorted((a["image_id"], tuple(a["bbox"]), json.dumps(a["segmentation"])) for a in sub["annotations"] if a["category_id"] == hf) == \
        sorted((a["image_id"], tuple(a["bbox"]), json.dumps(a["segmentation"])) for a in old["annotations"] if a["category_id"] == hf)
    same = a_new == a_old
    ok &= same and seg_same
    print(f"{level} vs {old_exp}: human figure {len(a_new)} vs {len(a_old)}; "
          f"boxes+scores+prompts identical={same}; polygons identical={seg_same}")
    if not same:
        print("  only EXP-007:", sorted(set(a_new) - set(a_old)))
        print(f"  only {old_exp}:", sorted(set(a_old) - set(a_new)))
print("HUMAN FIGURE IDENTICAL:", ok)
