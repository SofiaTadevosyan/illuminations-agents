"""Segment Armenian manuscript illuminations with YOLOE text prompts (promoted pipeline).

Promoted from EXP-004 (illumination level) / EXP-005 (page level), which share the same settings.
Defaults live in scripts/segment_config.yaml; labels are read from configs/labels.txt and the
model is checked against configs/models.yaml at run time.

Post-processing (logged): prompt -> label mapping, then NMS per label (label_nms_iou),
then the optional per-label minimum score (empty by default). No training, no preprocessing.

Usage (exactly one input mode):
  uv run python scripts/segment.py --split eval --out results/FINAL-eval [--level page|illumination]
  uv run python scripts/segment.py --images data/images/LSU1 --out DIR      # folder(s) of images
  uv run python scripts/segment.py --images a.jpg b.jpg --out DIR           # explicit image files
  uv run python scripts/segment.py --images list.txt --out DIR              # text file, one path per line
Options: --config FILE (default scripts/segment_config.yaml), --limit N, --pre-annotations DIR.

Outputs in --out: predictions.json (COCO), run_log.csv (one row per image, flushed immediately),
overlays/<image_id>.jpg (written right after each image).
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

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "scripts/segment_config.yaml"
IMG_EXT = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp", ".webp"}
COLORS = [(60, 60, 230), (60, 180, 60), (230, 130, 40), (200, 60, 200), (40, 200, 230), (120, 120, 120)]
PROC = psutil.Process()


def log(msg):
    line = f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} segment {msg}"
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


def load_labels():
    rows = [l.strip() for l in (ROOT / "configs/labels.txt").read_text().splitlines()
            if l.strip() and not l.startswith("#")]
    return [r.split("|")[0].strip() for r in rows]


def rel(p):
    p = Path(p).resolve()
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def resolve_images(a):
    """Return [(image_id, absolute path, level or '')] from --split or --images."""
    meta = {}
    mpath = ROOT / "data/metadata.csv"
    if mpath.exists():
        with open(mpath, newline="", encoding="utf-8") as f:
            meta = {m["image_id"]: m for m in csv.DictReader(f)}
    if a.split:
        splits = json.loads((ROOT / "data/splits.json").read_text())
        if a.split not in splits or not isinstance(splits[a.split], list):
            sys.exit(f"split '{a.split}' not found in data/splits.json")
        out = []
        for iid in splits[a.split]:
            if iid not in meta:
                sys.exit(f"{iid} from split '{a.split}' is missing in data/metadata.csv")
            out.append((iid, ROOT / meta[iid]["path"], meta[iid].get("level", "")))
    else:
        paths = []
        for s in a.images:
            p = Path(s)
            p = p if p.is_absolute() else Path.cwd() / p
            if p.is_dir():
                paths += sorted(q for q in p.rglob("*") if q.suffix.lower() in IMG_EXT)
            elif p.suffix.lower() == ".txt":
                for line in p.read_text().splitlines():
                    if line.strip() and not line.startswith("#"):
                        q = Path(line.strip())
                        paths.append(q if q.is_absolute() else ROOT / q)
            else:
                paths.append(p)
        by_path = {str((ROOT / m["path"]).resolve()): m for m in meta.values()}
        out = []
        for p in paths:
            if not p.exists():
                sys.exit(f"image not found: {p}")
            m = by_path.get(str(p.resolve()))
            out.append((m["image_id"] if m else p.stem, p, m.get("level", "") if m else ""))
    if a.level:
        out = [x for x in out if x[2] == a.level]
    ids = [x[0] for x in out]
    if len(set(ids)) != len(ids):
        sys.exit("duplicate image ids in the input")
    return out[:a.limit] if a.limit else out


def mask_to_polygons(mask, orig_shape):
    """All outer contours of a mask, scaled from the inference size to original pixels."""
    from ultralytics.utils import ops

    polys = []
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in contours:
        if len(c) < 3 or cv2.contourArea(c) <= 0:
            continue
        polys.append(ops.scale_coords(mask.shape, c.reshape(-1, 2).astype(np.float32), orig_shape))
    return polys


def write_overlay(path, anns, classes, dest):
    """Saved polygons drawn on a reduced copy of the image (viewing only)."""
    img = cv2.imread(str(path))
    h, w = img.shape[:2]
    s = min(1.0, 1600 / max(h, w))
    view = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1 else img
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
    cv2.imwrite(str(dest), view)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--split", help="split name in data/splits.json (e.g. dev, eval)")
    src.add_argument("--images", nargs="+", help="image folder(s), image file(s) or .txt list(s)")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--config", default=str(DEFAULT_CONFIG))
    ap.add_argument("--level", default="", help="keep only images of this metadata level (page|illumination)")
    ap.add_argument("--limit", type=int, default=0, help="first N images only (smoke test)")
    ap.add_argument("--pre-annotations", default="", help="also copy predictions.json into this directory")
    a = ap.parse_args()

    cfg = yaml.safe_load(Path(a.config).read_text())
    out = Path(a.out).resolve()
    (out / "overlays").mkdir(parents=True, exist_ok=True)
    if "data/annotations" in rel(out) or (a.pre_annotations and "data/annotations" in rel(a.pre_annotations)):
        sys.exit("refusing to write into data/annotations/")
    log(f"start: {' '.join(['python', *sys.argv])} config={rel(a.config)} out={out}")

    # vocabulary and permitted models, read at run time
    classes = load_labels()
    models = yaml.safe_load((ROOT / "configs/models.yaml").read_text())
    weights = cfg["model"]["weights"]
    family = cfg["model"].get("family", "yoloe")
    if weights not in models["families"][family]["allowed"]:
        sys.exit(f"{weights} is not permitted in configs/models.yaml families.{family}.allowed")
    prompts = [(q, label) for label, qs in cfg["prompts"].items() for q in qs]
    texts = [q for q, _ in prompts]
    unknown = [(q, label) for q, label in prompts if label not in classes]
    if unknown or len(set(texts)) != len(texts):
        sys.exit(f"prompts must be unique and map to a label in configs/labels.txt {classes}; unknown: {unknown}")
    prompt_label = [classes.index(label) for _, label in prompts]
    pp = cfg.get("postprocessing", {})
    nms_iou = pp["label_nms_iou"]
    min_score = pp.get("label_min_score") or {}
    if any(k not in classes for k in min_score):
        sys.exit(f"label_min_score keys must be labels in configs/labels.txt {classes}")

    images = resolve_images(a)
    if not images:
        sys.exit("no images to process")
    log(f"images ({len(images)}): {[i for i, _, _ in images]}; prompts: {prompts}; "
        f"post-processing: label mapping, per-label NMS iou={nms_iou}, label_min_score={min_score}")

    # weights are cached outside the (slow, synced) Drive folder
    cache = Path(cfg["model"].get("weights_cache") or ROOT / ".weights")
    cache.mkdir(parents=True, exist_ok=True)
    cwd = os.getcwd()
    os.chdir(cache)
    import torch
    from torchvision.ops import batched_nms
    from ultralytics import YOLOE

    t0 = time.perf_counter()
    model = YOLOE(weights)
    model.set_classes(texts, model.get_text_pe(texts))
    os.chdir(cwd)
    log(f"model {weights} ready in {time.perf_counter() - t0:.1f}s; rss={PROC.memory_info().rss / 2**20:.0f} MB")

    coco = {"info": {"pipeline": "scripts/segment.py", "config": rel(a.config),
                     "source_experiments": cfg.get("source_experiments", []), "model": weights,
                     "prompts": cfg["prompts"], "predict": cfg["predict"], "postprocessing": pp,
                     "note": "model predictions, not ground truth",
                     "date_created": datetime.now(timezone.utc).isoformat(timespec="seconds")},
            "images": [], "categories": [{"id": i + 1, "name": c} for i, c in enumerate(classes)],
            "annotations": []}
    fields = ["image_id", "level", "seconds", "peak_rss_mb", "detections", "removed_by_label_nms",
              "removed_by_label_min_score"]
    log_f = open(out / "run_log.csv", "w", newline="")
    log_wr = csv.DictWriter(log_f, fieldnames=fields)
    log_wr.writeheader()
    log_f.flush()
    p = cfg["predict"]
    tot_removed = tot_filtered = 0
    for n, (iid, path, level) in enumerate(images, 1):
        with PeakRSS() as mem:
            t0 = time.perf_counter()
            r = model.predict(str(path), conf=p["conf"], iou=p["iou"], imgsz=p["imgsz"],
                              device=p["device"], retina_masks=p["retina_masks"], verbose=False)[0]
            h, w = r.orig_shape
            masks = r.masks.data.cpu().numpy() if r.masks is not None else []
            labels = torch.tensor([prompt_label[int(c)] for c in r.boxes.cls], dtype=torch.int64)
            keep = batched_nms(r.boxes.xyxy.cpu(), r.boxes.conf.cpu(), labels, nms_iou).tolist()
            removed = [(texts[int(r.boxes.cls[i])], round(float(r.boxes.conf[i]), 4))
                       for i in range(len(r.boxes)) if i not in keep]
            thr = lambda i: min_score.get(classes[int(labels[i])], 0.0)  # noqa: E731
            filtered = [(texts[int(r.boxes.cls[i])], round(float(r.boxes.conf[i]), 4))
                        for i in keep if float(r.boxes.conf[i]) < thr(i)]
            keep = [i for i in keep if float(r.boxes.conf[i]) >= thr(i)]
            anns = []
            for i in keep:
                x1, y1, x2, y2 = r.boxes.xyxy[i].tolist()
                polys = mask_to_polygons(masks[i], (h, w)) if len(masks) else []
                if not polys:
                    log(f"{iid}: detection {i} has an empty mask, box kept")
                anns.append({
                    "image_id": n, "category_id": int(labels[i]) + 1,
                    "prompt": texts[int(r.boxes.cls[i])],
                    "bbox": [round(v, 1) for v in (x1, y1, x2 - x1, y2 - y1)],
                    "segmentation": [[round(float(v), 1) for v in q.reshape(-1)] for q in polys],
                    "area": round(sum(float(cv2.contourArea(q.astype(np.float32))) for q in polys), 1),
                    "iscrowd": 0, "score": round(float(r.boxes.conf[i]), 4), "model": weights})
            secs = time.perf_counter() - t0
        coco["images"].append({"id": n, "image_id": iid, "file_name": rel(path), "width": w, "height": h})
        for x in anns:
            x["id"] = len(coco["annotations"]) + 1
            coco["annotations"].append(x)
        row = {"image_id": iid, "level": level, "seconds": round(secs, 3), "peak_rss_mb": round(mem.mb),
               "detections": len(anns), "removed_by_label_nms": len(removed),
               "removed_by_label_min_score": len(filtered)}
        tot_removed += len(removed)
        tot_filtered += len(filtered)
        log(f"{row}; removed by NMS: {removed}; removed by min score: {filtered}")
        # live view: overlay and run_log row are on disk before the next image starts
        write_overlay(path, anns, classes, out / "overlays" / f"{iid}.jpg")
        log_wr.writerow(row)
        log_f.flush()
        os.fsync(log_f.fileno())
        log(f"[{n}/{len(images)}] overlay + run_log row written for {iid}")

    log_f.close()
    (out / "predictions.json").write_text(json.dumps(coco))
    if a.pre_annotations:
        pre = Path(a.pre_annotations).resolve()
        pre.mkdir(parents=True, exist_ok=True)
        shutil.copy(out / "predictions.json", pre / "predictions.json")
        log(f"pre-annotations copied to {pre}")
    log(f"done: {len(coco['annotations'])} detections in {len(images)} images; "
        f"{tot_removed} removed by per-label NMS; {tot_filtered} removed by label_min_score {min_score}")


if __name__ == "__main__":
    main()
