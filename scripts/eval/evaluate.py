"""Annotation-free indicators and cost checks. Stops if ground truth exists (accuracy scoring not implemented yet).
  uv run python scripts/eval/evaluate.py EXP-001 [EXP-002 ...] [--split=eval]   (default split: dev)
Leaderboard: live-demonstration ids (starting with "EXP-D", matched case-insensitively after stripping whitespace,
e.g. EXP-D01, exp-d01, Exp-D02) upsert into results/demo_leaderboard.csv and never read or write
results/leaderboard.csv; all other ids use results/leaderboard.csv."""
import csv
import json
import sys
from itertools import combinations

import cv2
import numpy as np
import yaml

from common import ROOT, gt_files, labels, log, predictions

SCALE = 0.25  # masks are rasterised at 1/4 size; coverage and overlap are approximate
ACC = ["mask_AP50", "mask_AP50_95", "box_AP50", "precision_at_50", "recall_at_50", "f1_at_50",
       "matched_mask_IoU", "pixel_IoU"]
COLS = ["exp_id", "split", "models", "mask_AP50", "mask_AP50_95", "precision", "recall", "F1", "pixel_IoU",
        "s_per_img", "peak_mb", "accepted"]


def leaderboard_path(exp):
    """Demo experiments (EXP-D*, case-insensitive, e.g. EXP-D01 / exp-d01 / Exp-D02) go to a separate board
    so the historical leaderboard is never touched; all other ids use results/leaderboard.csv."""
    demo = exp.strip().upper().startswith("EXP-D")
    return ROOT / ("results/demo_leaderboard.csv" if demo else "results/leaderboard.csv")


def evaluate(exp, split="dev"):
    if gt_files():
        sys.exit("data/annotations/ is not empty: add ground-truth scoring before using this script")
    d, classes = predictions(exp), labels()
    cats = {c["id"]: c["name"] for c in d["categories"]}
    accept = yaml.safe_load((ROOT / "configs/experiment.yaml").read_text())["acceptance"]
    per_image, dets = [], []
    for im in d["images"]:
        h, w = round(im["height"] * SCALE), round(im["width"] * SCALE)
        union, masks = np.zeros((h, w), bool), []
        anns = [a for a in d["annotations"] if a["image_id"] == im["id"]]
        for a in anns:
            m = np.zeros((h, w), np.uint8)
            for q in a["segmentation"]:  # one call per polygon: filled separately, then united
                cv2.fillPoly(m, [np.int32(np.round(np.array(q).reshape(-1, 2) * SCALE))], 1)
            m = m.astype(bool)
            union |= m
            masks.append(m)
            areas = [cv2.contourArea(np.float32(q).reshape(-1, 2)) for q in a["segmentation"]]
            dets.append({"image_id": im["image_id"], "annotation_id": a["id"], "label": cats[a["category_id"]],
                         "score": a["score"], "mask_parts": len(areas),
                         "largest_part_share": round(max(areas) / sum(areas), 3),
                         "box_share_of_image": round(a["bbox"][2] * a["bbox"][3] / im["width"] / im["height"], 4)})
        ov = [{"annotations": [anns[i]["id"], anns[j]["id"]],
               "mask_overlap_iou_between_predictions": round(float((masks[i] & masks[j]).sum() / (masks[i] | masks[j]).sum()), 3)}
              for i, j in combinations(range(len(anns)), 2) if (masks[i] & masks[j]).any()]
        per_image.append({"image_id": im["image_id"], "detections": len(anns),
                          "mask_coverage": round(float(union.mean()), 4), "overlapping_pairs": ov})
    with open(ROOT / "results" / exp / "run_log.csv", newline="") as f:
        runs = list(csv.DictReader(f))
    sec, mem = [float(r["seconds"]) for r in runs], [int(r["peak_rss_mb"]) for r in runs]
    scores = [x["score"] for x in dets]
    crit = {k: {"threshold": v, "value": None, "met": None, "note": "not measurable: no ground truth"}
            for k, v in accept.items()}
    for k, v in (("max_seconds_per_image", max(sec)), ("max_peak_memory_mb", max(mem))):
        crit[k] = {"threshold": accept[k], "value": v, "met": v <= accept[k]}
    out = {"experiment": exp, "split": split, "images": len(d["images"]), "ground_truth": None,
           "statement": "accuracy not measurable: no ground truth",
           "overall": {k: None for k in ACC}, "per_class": {c: {k: None for k in ACC} for c in classes},
           "cost": {"mean_seconds_per_image": round(float(np.mean(sec)), 3), "max_seconds_per_image": max(sec),
                    "peak_memory_mb": max(mem), "scope": "per-image inference; model loading is not in run_log.csv"},
           "acceptance": crit, "accepted": None,
           "annotation_free_indicators": {
               "detections": len(dets), "images_without_detections": sum(not p["detections"] for p in per_image),
               "detections_per_class": {c: sum(x["label"] == c for x in dets) for c in classes},
               "mean_score": round(float(np.mean(scores)), 3), "min_score": min(scores), "max_score": max(scores),
               "per_image": per_image, "detections_detail": dets}}
    (ROOT / "results" / exp / "eval/metrics.json").write_text(json.dumps(out, indent=2))

    board = leaderboard_path(exp)
    old = list(csv.DictReader(open(board, newline=""))) if board.exists() else []
    row = dict.fromkeys(COLS, "") | {
        "exp_id": exp, "split": split, "models": "+".join(sorted({a["model"] for a in d["annotations"]})),
        "s_per_img": out["cost"]["mean_seconds_per_image"], "peak_mb": max(mem), "accepted": "not measurable"}
    old = [r for r in old if (r["exp_id"], r["split"]) != (exp, split)] + [row]
    with open(board, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=COLS)
        wr.writeheader()
        wr.writerows(old)
    log(f"evaluate {exp} ({split}): no ground truth, accuracy null; detections={len(dets)} max_s={max(sec)} peak_mb={max(mem)}")


SPLIT = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--split=")), "dev")
for e in [a for a in sys.argv[1:] if not a.startswith("--")]:
    evaluate(e, SPLIT)
