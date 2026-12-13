"""Compare an experiment's predictions with a baseline experiment and draw numbered outlines.
Read-only on predictions; writes results/<EXP>/eval/viz/*.jpg and results/<EXP>/eval/compare_<BASE>.json.
  uv run python scripts/eval/error_analysis.py EXP-005 EXP-001
  uv run python scripts/eval/error_analysis.py FINAL-eval        (no baseline: numbered outlines only)
Matching is prediction vs prediction (mask IoU at 1/4 scale), never accuracy."""
import json
import sys

import cv2
import numpy as np

from common import ROOT, log, predictions

SCALE = 0.25
COLORS = [(0, 0, 255), (0, 200, 0), (255, 0, 0), (0, 200, 255)]


def raster(a, im):
    h, w = round(im["height"] * SCALE), round(im["width"] * SCALE)
    m = np.zeros((h, w), np.uint8)
    for q in a["segmentation"]:
        cv2.fillPoly(m, [np.int32(np.round(np.array(q).reshape(-1, 2) * SCALE))], 1)
    return m.astype(bool)


def main(exp, base):
    d = predictions(exp)
    b = predictions(base) if base else {"images": [], "annotations": []}
    cats = {c["id"]: c["name"] for c in d["categories"]}
    bim = {i["image_id"]: i for i in b["images"]}
    out = {"experiment": exp, "baseline": base, "note": "prediction-vs-prediction overlap, not accuracy",
           "images": []}
    vizdir = ROOT / "results" / exp / "eval/viz"
    vizdir.mkdir(parents=True, exist_ok=True)
    for im in d["images"]:
        anns = [a for a in d["annotations"] if a["image_id"] == im["id"]]
        bi = bim.get(im["image_id"])
        banns = [a for a in b["annotations"] if bi and a["image_id"] == bi["id"]]
        bm = [(a, raster(a, bi)) for a in banns]
        rows, matched_base = [], set()
        for a in anns:
            m = raster(a, im)
            best, biou = None, 0.0
            for ba, bmask in bm:
                u = (m | bmask).sum()
                iou = float((m & bmask).sum() / u) if u else 0.0
                if iou > biou:
                    best, biou = ba, iou
            if best is not None and biou >= 0.5:
                matched_base.add(best["id"])
            rows.append({"id": a["id"], "label": cats[a["category_id"]], "prompt": a.get("prompt"),
                         "score": a["score"], "bbox": a["bbox"],
                         "box_share_of_image": round(a["bbox"][2] * a["bbox"][3] / im["width"] / im["height"], 4),
                         "best_base_id": best["id"] if best else None,
                         "best_base_label": cats[best["category_id"]] if best else None,
                         "best_base_iou": round(biou, 3), "status": "kept" if biou >= 0.5 else "new"})
        lost = [{"id": a["id"], "label": cats[a["category_id"]], "score": a["score"]}
                for a in banns if a["id"] not in matched_base]
        out["images"].append({"image_id": im["image_id"], "detections": rows, "baseline_not_matched": lost})

        # numbered outlines on a reduced copy
        s = 1600 / max(im["height"], im["width"])
        view = cv2.resize(cv2.imread(str(ROOT / im["file_name"])), None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        for a in anns:
            col = COLORS[(a["category_id"] - 1) % len(COLORS)]
            for q in a["segmentation"]:
                cv2.polylines(view, [np.int32(np.array(q).reshape(-1, 2) * s)], True, col, 2)
            bx, by, bw, bh = (int(v * s) for v in a["bbox"])
            cv2.rectangle(view, (bx, by), (bx + bw, by + bh), col, 1)
            txt = f"#{a['id']} {cats[a['category_id']]} {a['score']:.2f}"
            cv2.putText(view, txt, (bx + 3, by + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 4)
            cv2.putText(view, txt, (bx + 3, by + 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, col, 2)
        cv2.imwrite(str(vizdir / f"{im['image_id']}.jpg"), view)
    if base:
        (ROOT / "results" / exp / f"eval/compare_{base}.json").write_text(json.dumps(out, indent=2))
    n_new = sum(r["status"] == "new" for i in out["images"] for r in i["detections"])
    n_lost = sum(len(i["baseline_not_matched"]) for i in out["images"])
    log(f"error_analysis {exp} vs {base or 'none'}: new={n_new} baseline_not_matched={n_lost}; viz written")


main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
