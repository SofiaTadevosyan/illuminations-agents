"""EXP-007 hybrid pipeline, both dev tracks (illumination + page) in one run.

  1. YOLOE text prompts -> human figure (same settings as EXP-004/005).
  2. Florence-2-base <CAPTION_TO_PHRASE_GROUNDING> -> boxes for animal / plant / architecture phrases,
     phrase mapped to its label, boxes > max_box_area_frac of the image dropped, per-label NMS.
  3. MobileSAM box prompts -> one mask per kept Florence box.
Overlay and run_log row are written right after each image (live view).

  uv run --extra vlm python experiments/EXP-007/run.py --config experiments/EXP-007/config.yaml [--limit N --out DIR]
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
from unittest.mock import patch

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
    """All outer contours of a mask, scaled from the mask size to original pixels."""
    from ultralytics.utils import ops

    polys = []
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in contours:
        if len(c) < 3 or cv2.contourArea(c) <= 0:
            continue
        pts = c.reshape(-1, 2).astype(np.float32)
        if tuple(mask.shape[:2]) != tuple(orig_shape[:2]):
            pts = ops.scale_coords(mask.shape, pts, orig_shape)
        polys.append(pts)
    return polys


def iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def greedy_label_nms(dets, thr):
    """dets: dicts with box, label, score, order. Per label, keep highest score, ties -> lower order."""
    keep, removed = [], []
    for d in sorted(dets, key=lambda d: (-d["score"], d["order"])):
        if any(k["label"] == d["label"] and iou(k["box"], d["box"]) > thr for k in keep):
            removed.append(d)
        else:
            keep.append(d)
    return keep, removed


def check_allowed(models, family, name):
    if name not in models["families"][family]["allowed"]:
        sys.exit(f"{name} is not permitted in configs/models.yaml families.{family}.allowed")
    log(f"model check: {name} listed in configs/models.yaml families.{family}.allowed")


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
    ycfg, fcfg, scfg, post = cfg["yoloe"], cfg["florence"], cfg["sam"], cfg["postprocessing"]
    check_allowed(models, "yoloe", ycfg["weights"])
    check_allowed(models, "vlm", fcfg["model"])
    check_allowed(models, "sam", scfg["weights"])

    yprompts = [(q, label) for label, qs in ycfg["prompts"].items() for q in qs]
    fphrases = [(q, label) for label, qs in fcfg["phrases"].items() for q in qs]
    for name, pr in (("yoloe.prompts", yprompts), ("florence.phrases", fphrases)):
        texts = [q for q, _ in pr]
        bad = [(q, l) for q, l in pr if l not in classes]
        if bad or len(set(texts)) != len(texts):
            sys.exit(f"{name} must be unique and map to labels in configs/labels.txt {classes}; bad: {bad}")
    ytexts = [q for q, _ in yprompts]
    yprompt_label = [classes.index(l) for _, l in yprompts]
    phrase_label = {q: classes.index(l) for q, l in fphrases}
    phrase_order = {q: i for i, (q, _) in enumerate(fphrases)}
    caption = ". ".join(q for q, _ in fphrases) + "."

    # images: split, both levels, metadata order inside each level
    split = set(json.loads((ROOT / "data/splits.json").read_text())[cfg["data"]["split"]])
    with open(ROOT / "data/metadata.csv", newline="", encoding="utf-8") as f:
        meta_rows = list(csv.DictReader(f))
    images = []  # (meta, level, level_image_id)
    for level, expected in cfg["data"]["levels"].items():
        lv = [m for m in meta_rows if m["image_id"] in split and m["level"] == level]
        if len(lv) != expected:
            sys.exit(f"expected {expected} {level} images in split {cfg['data']['split']}, found {len(lv)}")
        images += [(m, level, k) for k, m in enumerate(lv, 1)]
    if a.limit:
        images = images[:a.limit]
    log(f"{exp} images ({len(images)}): {[(m['image_id'], lv) for m, lv, _ in images]}")
    log(f"{exp} yoloe prompts: {yprompts}; florence caption: {caption!r}")

    # models (weights cached outside the slow, synced Drive folder)
    cache = Path(ycfg["weights_cache"])
    cache.mkdir(parents=True, exist_ok=True)
    os.chdir(cache)
    import torch
    from PIL import Image
    from torchvision.ops import batched_nms
    from transformers import AutoModelForCausalLM, AutoProcessor
    from transformers.dynamic_module_utils import get_imports
    from ultralytics import SAM, YOLOE

    if cfg.get("torch_threads"):  # runtime setting only (torch defaults to 1 thread in this environment)
        torch.set_num_threads(int(cfg["torch_threads"]))

    rss0 = PROC.memory_info().rss / 2**20
    t0 = time.perf_counter()
    yoloe = YOLOE(ycfg["weights"])
    yoloe.set_classes(ytexts, yoloe.get_text_pe(ytexts))
    t_y = time.perf_counter() - t0

    def no_flash(fn):  # the remote code lists flash_attn as an import; it is not needed on CPU
        return [i for i in get_imports(fn) if i != "flash_attn"]

    t0 = time.perf_counter()
    with patch("transformers.dynamic_module_utils.get_imports", no_flash):
        flo = AutoModelForCausalLM.from_pretrained(
            fcfg["model"], revision=fcfg["revision"], trust_remote_code=True,
            torch_dtype=getattr(torch, fcfg["dtype"]), attn_implementation="eager").to(fcfg["device"]).eval()
    flo_proc = AutoProcessor.from_pretrained(fcfg["model"], revision=fcfg["revision"], trust_remote_code=True)
    t_f = time.perf_counter() - t0

    t0 = time.perf_counter()
    sam = SAM(scfg["weights"])
    t_s = time.perf_counter() - t0
    rss_loaded = PROC.memory_info().rss / 2**20
    log(f"{exp} models ready: yoloe {t_y:.1f}s, florence {t_f:.1f}s, sam {t_s:.1f}s; "
        f"rss {rss0:.0f} -> {rss_loaded:.0f} MB with all three loaded; torch threads {torch.get_num_threads()}")

    model_tag = {"yoloe": ycfg["weights"], "florence": f"{fcfg['model']}+{scfg['weights']}"}
    coco = {"info": {"experiment": exp, "models": [ycfg["weights"], fcfg["model"], scfg["weights"]],
                     "note": "model predictions, not ground truth; Florence-2 detections have a fixed score "
                             f"{fcfg['score']} (no model confidence)",
                     "date_created": datetime.now(timezone.utc).isoformat(timespec="seconds")},
            "images": [], "categories": [{"id": i + 1, "name": c} for i, c in enumerate(classes)],
            "annotations": []}
    log_fields = (["image_id", "level", "seconds", "peak_rss_mb", "yoloe_s", "florence_s", "sam_s",
                   "detections", "yoloe_raw", "yoloe_removed_by_label_nms", "florence_raw",
                   "florence_unmapped", "florence_dropped_large", "florence_removed_by_label_nms",
                   "sam_masks", "sam_empty"] + [f"n_{c.replace(' ', '_')}" for c in classes])
    log_f = open(out / "run_log.csv", "w", newline="")
    log_wr = csv.DictWriter(log_f, fieldnames=log_fields)
    log_wr.writeheader()
    log_f.flush()
    yp, gen, max_frac, nms_thr = ycfg["predict"], fcfg["generate"], post["max_box_area_frac"], post["label_nms_iou"]
    totals = {k: 0 for k in ("florence_raw", "florence_unmapped", "florence_dropped_large",
                             "florence_removed_by_label_nms")}
    for n, (meta, level, level_id) in enumerate(images, 1):
        path = ROOT / meta["path"]
        with PeakRSS() as mem:
            t_all = time.perf_counter()
            # 1. YOLOE human figure (unchanged from EXP-004/005)
            t0 = time.perf_counter()
            bgr = cv2.imread(str(path))  # decoded once, as downloaded (ultralytics also reads paths with cv2.imread)
            r = yoloe.predict(bgr, conf=yp["conf"], iou=yp["iou"], imgsz=yp["imgsz"],
                              device=yp["device"], retina_masks=yp["retina_masks"], verbose=False)[0]
            h, w = r.orig_shape
            anns = []
            ymasks = r.masks.data.cpu().numpy() if r.masks is not None else []
            labels = torch.tensor([yprompt_label[int(c)] for c in r.boxes.cls], dtype=torch.int64)
            keep = batched_nms(r.boxes.xyxy.cpu(), r.boxes.conf.cpu(), labels,
                               post["yoloe_label_nms_iou"]).tolist()
            y_removed = len(r.boxes) - len(keep)
            for i in keep:
                x1, y1, x2, y2 = r.boxes.xyxy[i].tolist()
                polys = mask_to_polygons(ymasks[i], (h, w)) if len(ymasks) else []
                anns.append({
                    "image_id": n, "category_id": int(labels[i]) + 1, "prompt": ytexts[int(r.boxes.cls[i])],
                    "bbox": [round(v, 1) for v in (x1, y1, x2 - x1, y2 - y1)],
                    "segmentation": [[round(float(v), 1) for v in q.reshape(-1)] for q in polys],
                    "area": round(sum(float(cv2.contourArea(q.astype(np.float32))) for q in polys), 1),
                    "iscrowd": 0, "score": round(float(r.boxes.conf[i]), 4), "model": model_tag["yoloe"],
                    "stage": "yoloe"})
            yoloe_s = time.perf_counter() - t0

            # 2. Florence-2 phrase grounding (image as downloaded; the processor resizes internally)
            t0 = time.perf_counter()
            img = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))  # channel order for the HF processor
            inp = flo_proc(text=fcfg["task"] + caption, images=img, return_tensors="pt")
            with torch.inference_mode():
                ids = flo.generate(input_ids=inp["input_ids"], pixel_values=inp["pixel_values"], **gen)
            raw = flo_proc.batch_decode(ids, skip_special_tokens=False)[0]
            res = flo_proc.post_process_generation(raw, task=fcfg["task"], image_size=img.size)[fcfg["task"]]
            del img, inp
            dets, unmapped, large = [], [], []
            for box, ph in zip(res["bboxes"], res["labels"]):
                ph = ph.strip()
                box = [float(v) for v in box]
                if ph not in phrase_label:
                    unmapped.append((ph, [round(v) for v in box]))
                    continue
                frac = (box[2] - box[0]) * (box[3] - box[1]) / (w * h)
                d = {"box": box, "phrase": ph, "label": phrase_label[ph], "score": fcfg["score"],
                     "order": phrase_order[ph], "frac": frac}
                (large if frac > max_frac else dets).append(d)
            dets, f_removed = greedy_label_nms(dets, nms_thr)
            florence_s = time.perf_counter() - t0

            # 3. MobileSAM: one mask per kept Florence box
            t0 = time.perf_counter()
            sam_empty = 0
            if dets:
                sr = sam.predict(bgr, bboxes=[d["box"] for d in dets], device=scfg["device"],
                                 verbose=False)[0]  # ultralytics SAM default: multimask_output=False
                smasks = sr.masks.data.cpu().numpy()
                for d, m in zip(dets, smasks):
                    polys = mask_to_polygons(m, (h, w))
                    if polys:
                        allp = np.concatenate(polys)
                        bx1, by1 = allp.min(0)
                        bx2, by2 = allp.max(0)
                    else:
                        sam_empty += 1
                        bx1, by1, bx2, by2 = d["box"]
                        log(f"{exp} {meta['image_id']}: SAM mask empty for {d['phrase']}, Florence box kept")
                    anns.append({
                        "image_id": n, "category_id": d["label"] + 1, "prompt": d["phrase"],
                        "bbox": [round(float(v), 1) for v in (bx1, by1, bx2 - bx1, by2 - by1)],
                        "grounding_box": [round(v, 1) for v in d["box"]],
                        "segmentation": [[round(float(v), 1) for v in q.reshape(-1)] for q in polys],
                        "area": round(sum(float(cv2.contourArea(q.astype(np.float32))) for q in polys), 1),
                        "iscrowd": 0, "score": fcfg["score"], "model": model_tag["florence"],
                        "stage": "florence+sam"})
                del sr, smasks
            sam_s = time.perf_counter() - t0
            secs = time.perf_counter() - t_all
        if (w, h) != (int(meta["width"]), int(meta["height"])):
            log(f"{exp} WARNING {meta['image_id']}: size {w}x{h} differs from metadata")
        coco["images"].append({"id": n, "image_id": meta["image_id"], "file_name": meta["path"],
                               "width": w, "height": h, "level": level, "level_image_id": level_id})
        for x in anns:
            x["id"] = len(coco["annotations"]) + 1
            coco["annotations"].append(x)
        row = {"image_id": meta["image_id"], "level": level, "seconds": round(secs, 3),
               "peak_rss_mb": round(mem.mb), "yoloe_s": round(yoloe_s, 3), "florence_s": round(florence_s, 3),
               "sam_s": round(sam_s, 3), "detections": len(anns), "yoloe_raw": len(r.boxes),
               "yoloe_removed_by_label_nms": y_removed, "florence_raw": len(res["bboxes"]),
               "florence_unmapped": len(unmapped), "florence_dropped_large": len(large),
               "florence_removed_by_label_nms": len(f_removed), "sam_masks": len(dets), "sam_empty": sam_empty}
        for i, c in enumerate(classes):
            row[f"n_{c.replace(' ', '_')}"] = sum(x["category_id"] == i + 1 for x in anns)
        for k in totals:
            totals[k] += row[k]
        log(f"{exp} {row}")
        log(f"{exp} {meta['image_id']} florence raw: {list(zip(res['labels'], [[round(v) for v in b] for b in res['bboxes']]))}")
        log(f"{exp} {meta['image_id']} unmapped: {unmapped}; dropped large (> {max_frac}): "
            f"{[(d['phrase'], round(d['frac'], 2)) for d in large]}; removed by label NMS: "
            f"{[(d['phrase'], [round(v) for v in d['box']]) for d in f_removed]}")

        # overlay: saved polygons on a reduced copy (viewing only); gray = Florence boxes dropped as too large
        s = 1600 / max(h, w)
        view = cv2.resize(bgr, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        fill = view.copy()
        for x in anns:
            col = COLORS[(x["category_id"] - 1) % len(COLORS)]
            for q in x["segmentation"]:
                cv2.fillPoly(fill, [np.int32(np.array(q).reshape(-1, 2) * s)], col)
        view = cv2.addWeighted(fill, 0.4, view, 0.6, 0)
        for d in large:
            x1, y1, x2, y2 = (int(v * s) for v in d["box"])
            cv2.rectangle(view, (x1, y1), (x2, y2), COLORS[-1], 1)
            cv2.putText(view, f"dropped {d['phrase']} {d['frac']:.2f}", (x1 + 3, y2 - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, COLORS[-1], 1)
        for x in anns:
            col = COLORS[(x["category_id"] - 1) % len(COLORS)]
            bx, by, bw, bh = (int(v * s) for v in x["bbox"])
            cv2.rectangle(view, (bx, by), (bx + bw, by + bh), col, 2)
            tag = f"{x['prompt']}" if x["stage"] != "yoloe" else f"{classes[x['category_id'] - 1]} {x['score']:.2f}"
            cv2.putText(view, tag, (bx, max(by - 5, 14)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, col, 2)
        cv2.imwrite(str(out / "overlays" / f"{meta['image_id']}.jpg"), view)
        # live progress: this image's row is on disk before the next image starts
        log_wr.writerow(row)
        log_f.flush()
        os.fsync(log_f.fileno())
        log(f"{exp} [{n}/{len(images)}] overlay + run_log row written for {meta['image_id']}")

    log_f.close()
    (out / "predictions.json").write_text(json.dumps(coco))
    # per-level files with exactly the EXP-004 (illumination) / EXP-005 (page) image ids
    for level in cfg["data"]["levels"]:
        ims = [im for im in coco["images"] if im["level"] == level]
        idmap = {im["id"]: im["level_image_id"] for im in ims}
        sub = dict(coco, images=[dict(im, id=idmap[im["id"]]) for im in ims],
                   annotations=[dict(x, image_id=idmap[x["image_id"]]) for x in coco["annotations"]
                                if x["image_id"] in idmap])
        (out / f"predictions_{level}.json").write_text(json.dumps(sub))
    if not a.out:
        pre = ROOT / "data/pre_annotations" / exp
        pre.mkdir(parents=True, exist_ok=True)
        for fn in ["predictions.json"] + [f"predictions_{lv}.json" for lv in cfg["data"]["levels"]]:
            shutil.copy(out / fn, pre / fn)
    log(f"{exp} done: {len(coco['annotations'])} detections in {len(images)} images; florence totals {totals}")


if __name__ == "__main__":
    main()
