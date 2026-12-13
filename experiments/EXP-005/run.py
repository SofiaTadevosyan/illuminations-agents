"""YOLOE synonym text prompts mapped back to the labels, NMS per label, optional per-label minimum score.
One image level of one split. Overlay and run_log row are written right after each image (live view).

  uv run python experiments/EXP-###/run.py --config experiments/EXP-###/config.yaml [--limit N --out DIR]
"""
import argparse
import csv
import json
import os
import shutil
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

os.environ["YOLO_AUTOINSTALL"] = "false"  # dependencies are managed with uv only

import cv2
import numpy as np
import psutil
import yaml

ROOT = Path(__file__).resolve().parents[2]
COLORS = [(60, 60, 230), (60, 180, 60), (230, 130, 40), (200, 60, 200), (40, 200, 230), (120, 120, 120)]
PROC = psutil.Process()


def log(msg):
    line = f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {msg}"
    print(line, flush=True)
    with open(ROOT / "logs/detector.log", "a", encoding="utf-8") as f:
        f.write(line + "\n")


class PeakRSS:
    """Samples resident memory every 10 ms; `mb` is the highest value seen inside the block."""

    def __enter__(self):
        self.mb, self._stop = 0.0, threading.Event()
        self._t = threading.Thread(target=self._run, daemon=True)
        self._t.start()
        return self

    def _sample(self):
        self.mb = max(self.mb, PROC.memory_info().rss / 2**20)

    def _run(self):
        while not self._stop.wait(0.01):
            self._sample()

    def __exit__(self, *_):
        self._stop.set()
        self._t.join()
        self._sample()


def mask_to_polygons(mask, orig_shape):
    """All outer contours of a mask, scaled from the inference size to original pixels."""
    from ultralytics.utils import ops

    polys = []
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in contours:
        if len(c) < 3 or cv2.contourArea(c) <= 0:
            continue
        pts = ops.scale_coords(mask.shape, c.reshape(-1, 2).astype(np.float32), orig_shape)
        polys.append(pts)
    return polys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--limit", type=int, default=0, help="smoke test on the first N images")
    ap.add_argument("--out", default="", help="write here instead of results/ (no pre-annotations)")
    a = ap.parse_args()
    cfg = yaml.safe_load(Path(a.config).read_text())
    exp = cfg["experiment"]
    out = Path(a.out).resolve() if a.out else ROOT / "results" / exp
    (out / "overlays").mkdir(parents=True, exist_ok=True)
    log(f"{exp} start: {' '.join(['python', *sys.argv])} out={out}")

    # vocabulary and permitted models, read at run time
    rows = [l.strip() for l in (ROOT / "configs/labels.txt").read_text().splitlines()
            if l.strip() and not l.startswith("#")]
    classes = [r.split("|")[0].strip() for r in rows]
    models = yaml.safe_load((ROOT / "configs/models.yaml").read_text())
    weights = cfg["model"]["weights"]
    if weights not in models["families"]["yoloe"]["allowed"]:
        sys.exit(f"{weights} is not permitted in configs/models.yaml")
    prompts = [(q, label) for label, qs in cfg["prompts"].items() for q in qs]
    texts = [q for q, _ in prompts]
    unknown = [(q, label) for q, label in prompts if label not in classes]
    if unknown or len(set(texts)) != len(texts):
        sys.exit(f"prompts must be unique and map to a label in configs/labels.txt {classes}; unknown: {unknown}")
    prompt_label = [classes.index(label) for _, label in prompts]  # prompt index -> label index
    nms_iou = cfg["postprocessing"]["label_nms_iou"]
    # optional per-label minimum score applied after per-label NMS (labels absent keep the predict conf)
    min_score = cfg["postprocessing"].get("label_min_score") or {}
    if any(k not in classes for k in min_score):
        sys.exit(f"label_min_score keys must be labels in configs/labels.txt {classes}")

    # images: split AND level
    split = set(json.loads((ROOT / "data/splits.json").read_text())[cfg["data"]["split"]])
    with open(ROOT / "data/metadata.csv", newline="", encoding="utf-8") as f:
        images = [m for m in csv.DictReader(f)
                  if m["image_id"] in split and m["level"] == cfg["data"]["level"]]
    if not a.out and len(images) != cfg["data"]["expected_images"]:
        sys.exit(f"expected {cfg['data']['expected_images']} images, found {len(images)}")
    if a.limit:
        images = images[:a.limit]
    log(f"{exp} images ({len(images)}): {[m['image_id'] for m in images]}; prompts: {prompts}")

    # weights are cached outside the (slow, synced) Drive folder
    cache = Path(cfg["model"]["weights_cache"])
    cache.mkdir(parents=True, exist_ok=True)
    os.chdir(cache)
    import torch
    from torchvision.ops import batched_nms
    from ultralytics import YOLOE

    t0 = time.perf_counter()
    model = YOLOE(weights)
    model.set_classes(texts, model.get_text_pe(texts))
    log(f"{exp} model ready in {time.perf_counter() - t0:.1f}s; "
        f"end2end={getattr(model.model, 'end2end', None)}; text_model={getattr(model.model, 'text_model', None)}; "
        f"rss={PROC.memory_info().rss / 2**20:.0f} MB")

    coco = {"info": {"experiment": exp, "model": weights, "note": "model predictions, not ground truth",
                     "date_created": datetime.now(timezone.utc).isoformat(timespec="seconds")},
            "images": [], "categories": [{"id": i + 1, "name": c} for i, c in enumerate(classes)],
            "annotations": []}
    run_log, removed_total, filtered_total = [], 0, 0
    log_fields = ["image_id", "seconds", "peak_rss_mb", "detections", "removed_by_label_nms",
                  "removed_by_label_min_score"]
    log_f = open(out / "run_log.csv", "w", newline="")
    log_wr = csv.DictWriter(log_f, fieldnames=log_fields)
    log_wr.writeheader()
    log_f.flush()
    p = cfg["predict"]
    for n, meta in enumerate(images, 1):
        path = ROOT / meta["path"]
        with PeakRSS() as mem:
            t0 = time.perf_counter()
            r = model.predict(str(path), conf=p["conf"], iou=p["iou"], imgsz=p["imgsz"],
                              device=p["device"], retina_masks=p["retina_masks"], verbose=False)[0]
            h, w = r.orig_shape
            anns = []
            masks = r.masks.data.cpu().numpy() if r.masks is not None else []
            # synonyms of one label can fire on the same object: keep the best-scoring one
            labels = torch.tensor([prompt_label[int(c)] for c in r.boxes.cls], dtype=torch.int64)
            keep = batched_nms(r.boxes.xyxy.cpu(), r.boxes.conf.cpu(), labels, nms_iou).tolist()
            removed = [(texts[int(r.boxes.cls[i])], round(float(r.boxes.conf[i]), 4))
                       for i in range(len(r.boxes)) if i not in keep]
            filtered = [(texts[int(r.boxes.cls[i])], round(float(r.boxes.conf[i]), 4)) for i in keep
                        if float(r.boxes.conf[i]) < min_score.get(classes[int(labels[i])], 0.0)]
            keep = [i for i in keep if float(r.boxes.conf[i]) >= min_score.get(classes[int(labels[i])], 0.0)]
            for i in keep:
                x1, y1, x2, y2 = r.boxes.xyxy[i].tolist()
                polys = mask_to_polygons(masks[i], (h, w)) if len(masks) else []
                if not polys:
                    log(f"{exp} {meta['image_id']}: detection {i} has an empty mask, box kept")
                anns.append({
                    "image_id": n, "category_id": int(labels[i]) + 1,
                    "prompt": texts[int(r.boxes.cls[i])],
                    "bbox": [round(v, 1) for v in (x1, y1, x2 - x1, y2 - y1)],
                    "segmentation": [[round(float(v), 1) for v in q.reshape(-1)] for q in polys],
                    "area": round(sum(float(cv2.contourArea(q.astype(np.float32))) for q in polys), 1),
                    "iscrowd": 0, "score": round(float(r.boxes.conf[i]), 4), "model": weights})
            secs = time.perf_counter() - t0
        if (w, h) != (int(meta["width"]), int(meta["height"])):
            log(f"{exp} WARNING {meta['image_id']}: size {w}x{h} differs from metadata")
        coco["images"].append({"id": n, "image_id": meta["image_id"], "file_name": meta["path"],
                               "width": w, "height": h})
        for x in anns:
            x["id"] = len(coco["annotations"]) + 1
            coco["annotations"].append(x)
        run_log.append({"image_id": meta["image_id"], "seconds": round(secs, 3),
                        "peak_rss_mb": round(mem.mb), "detections": len(anns),
                        "removed_by_label_nms": len(removed), "removed_by_label_min_score": len(filtered)})
        removed_total += len(removed)
        filtered_total += len(filtered)
        log(f"{exp} {run_log[-1]}; removed by NMS: {removed}; removed by min score: {filtered}")

        # overlay: the saved polygons drawn on a reduced copy (for viewing only)
        s = 1600 / max(h, w)
        view = cv2.resize(cv2.imread(str(path)), None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        fill = view.copy()
        for x in anns:
            col = COLORS[(x["category_id"] - 1) % len(COLORS)]
            for q in x["segmentation"]:
                cv2.fillPoly(fill, [np.int32(np.array(q).reshape(-1, 2) * s)], col)
        view = cv2.addWeighted(fill, 0.4, view, 0.6, 0)
        for x in anns:
            col = COLORS[(x["category_id"] - 1) % len(COLORS)]
            bx, by, bw, bh = (int(v * s) for v in x["bbox"])
            cv2.rectangle(view, (bx, by), (bx + bw, by + bh), col, 2)
            cv2.putText(view, f"{classes[x['category_id'] - 1]} {x['score']:.2f}", (bx, max(by - 5, 14)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.55, col, 2)
        cv2.imwrite(str(out / "overlays" / f"{meta['image_id']}.jpg"), view)
        # live progress: this image's row is on disk before the next image starts
        log_wr.writerow(run_log[-1])
        log_f.flush()
        os.fsync(log_f.fileno())
        log(f"{exp} [{n}/{len(images)}] overlay + run_log row written for {meta['image_id']}")

    log_f.close()
    (out / "predictions.json").write_text(json.dumps(coco))
    if not a.out:
        pre = ROOT / "data/pre_annotations" / exp
        pre.mkdir(parents=True, exist_ok=True)
        shutil.copy(out / "predictions.json", pre / "predictions.json")
    log(f"{exp} done: {len(coco['annotations'])} detections in {len(images)} images; "
        f"{removed_total} removed by per-label NMS; {filtered_total} removed by per-label min score {min_score}")


if __name__ == "__main__":
    main()
