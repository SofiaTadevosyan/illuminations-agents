"""Validate predictions (and report whether ground truth exists). Reports problems, never fixes them.
  uv run python scripts/eval/validate.py EXP-001 [EXP-002 ...] [--split=eval]   (default split: dev)"""
import csv
import json
import sys
from collections import Counter

import cv2
import numpy as np
from PIL import Image

from common import ROOT, gt_files, labels, log, predictions


def validate(exp, split_name="dev"):
    errors, warnings = [], []
    d, classes, gt = predictions(exp), labels(), gt_files()
    split = set(json.loads((ROOT / "data/splits.json").read_text())[split_name])
    cats = {c["id"]: c["name"] for c in d["categories"]}
    if [cats[k] for k in sorted(cats)] != classes:
        errors.append(f"categories {cats} differ from labels.txt {classes}")
    images = {i["id"]: i for i in d["images"]}
    for i in d["images"]:
        p = ROOT / i["file_name"]
        if not p.is_file():
            errors.append(f"missing image {i['file_name']}")
        elif Image.open(p).size != (i["width"], i["height"]):
            errors.append(f"{i['image_id']}: size differs from file")
        if i["image_id"] not in split:
            errors.append(f"{i['image_id']}: not in {split_name}")
    with open(ROOT / "results" / exp / "run_log.csv", newline="") as f:
        runs = {r["image_id"]: int(r["detections"]) for r in csv.DictReader(f)}
    found = Counter(images[a["image_id"]]["image_id"] for a in d["annotations"] if a["image_id"] in images)
    for i in d["images"]:
        if runs.get(i["image_id"]) != found[i["image_id"]]:
            errors.append(f"{i['image_id']}: run_log count {runs.get(i['image_id'])} vs {found[i['image_id']]}")
    if len({a["id"] for a in d["annotations"]}) != len(d["annotations"]):
        errors.append("duplicate annotation ids")
    for a in d["annotations"]:
        im, tag = images.get(a["image_id"]), f"annotation {a['id']}"
        if im is None or a["category_id"] not in cats:
            errors.append(f"{tag}: unknown image or category")
            continue
        x, y, w, h = a["bbox"]
        if w <= 0 or h <= 0 or x < -1 or y < -1 or x + w > im["width"] + 1 or y + h > im["height"] + 1:
            errors.append(f"{tag}: invalid bbox {a['bbox']}")
        if not 0 <= a["score"] <= 1:
            errors.append(f"{tag}: score {a['score']}")
        if not a["segmentation"]:
            errors.append(f"{tag}: no mask")
        for q in a["segmentation"]:
            if len(q) < 6 or cv2.contourArea(np.float32(q).reshape(-1, 2)) <= 0:
                errors.append(f"{tag}: polygon with <3 points or zero area")
        if len(a["segmentation"]) > 1:
            warnings.append(f"{tag}: mask split into {len(a['segmentation'])} polygons")
    if not gt:
        warnings.append("no ground truth in data/annotations/: accuracy cannot be scored")
    out = {"experiment": exp, "split": split_name, "valid": not errors, "errors": errors, "warnings": warnings,
           "ground_truth_files": gt, "images": len(images), "predictions": len(d["annotations"]),
           "counts_predictions": {c: sum(cats[a["category_id"]] == c for a in d["annotations"]) for c in classes},
           "counts_references": None}
    dst = ROOT / "results" / exp / "eval"
    dst.mkdir(parents=True, exist_ok=True)
    (dst / "validation.json").write_text(json.dumps(out, indent=2))
    log(f"validate {exp}: valid={out['valid']} errors={len(errors)} warnings={len(warnings)} gt_files={len(gt)}")


SPLIT = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--split=")), "dev")
for e in [a for a in sys.argv[1:] if not a.startswith("--")]:
    validate(e, SPLIT)
