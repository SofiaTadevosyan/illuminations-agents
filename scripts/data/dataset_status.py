"""Rebuild data/metadata.csv, data/splits.json and data/dataset_summary.json from what is on disk."""
import csv
import hashlib
import itertools
import json
import random
from collections import Counter
from datetime import datetime, timezone

from common import DATA, ROOT, log


def read(p):
    return list(csv.DictReader(p.open(encoding="utf-8"))) if p.exists() else []


cands = {f"{c['manuscript_id']}_{int(c['canvas_index']):04d}": c for c in read(DATA / "candidates.csv")}
dl = {r["path"]: r for r in read(DATA / "download_log.csv") if r["status"] == "ok"}
problems, annotated = [], set()
for f in (DATA / "annotations").rglob("*.json"):  # read-only
    try:
        annotated |= {i["file_name"].split("/")[-1].rsplit(".", 1)[0]
                      for i in json.loads(f.read_text(encoding="utf-8")).get("images", [])}
    except (ValueError, KeyError, AttributeError) as e:
        problems.append(f"unreadable annotation {f.name}: {e}")

rows, seen = [], {}
for p in sorted((DATA / "images").rglob("*.jpg")):
    rel, iid = str(p.relative_to(ROOT)), p.stem
    c, d = cands.get(iid), dl.get(rel)
    if not c or not d:
        problems.append(f"image without metadata: {rel}")
        continue
    sha = hashlib.sha256(p.read_bytes()).hexdigest()
    if sha != d["sha256"]:
        problems.append(f"sha256 differs from download log: {rel}")
    if sha in seen:
        problems.append(f"duplicate content: {rel} = {seen[sha]}")
    seen[sha] = rel
    rows.append({"image_id": iid, "path": rel, "manuscript_id": c["manuscript_id"],
                 "manuscript_label": c["manuscript_label"], "level": c["level"],
                 "level_checked": c["level_checked"], "level_note": c["level_note"],
                 "canvas_label": c["label"], "canvas_id": c["canvas_id"], "manifest_url": c["manifest_url"],
                 "iiif_url": d["url"], "size_requested": d["size_requested"],
                 "width": d["width"], "height": d["height"], "sha256": sha, "rights": c["rights"],
                 "attribution": c["attribution"], "repository": c["repository"],
                 "rights_contact": c["rights_contact"], "download_date": d["date"],
                 "has_annotation": iid in annotated})
ids = {r["image_id"] for r in rows}
problems += [f"metadata without file: {i}" for i in sorted(set(cands) - ids)]
problems += [f"annotation refers to missing image: {i}" for i in sorted(annotated - ids)]
no_rights = sum(not r["rights"] and not r["attribution"] for r in rows)
if no_rights:
    problems.append(f"{no_rights} images: manifest gives no rights/licence or attribution field")
with (DATA / "metadata.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, rows[0].keys())
    w.writeheader()
    w.writerows(rows)

# Whole manuscripts per split: both levels in each split, >= 4 images per level in dev,
# then closest to 70 % of images in dev; ties broken with seed 42.
sf = DATA / "splits.json"
old = json.loads(sf.read_text()) if sf.exists() else None
if old and set(old["dev"]) | set(old["eval"]) == ids:
    split = old  # never reshuffle an existing complete split
else:
    ms = sorted({r["manuscript_id"] for r in rows})
    options = []
    for k in range(1, len(ms)):
        for dev in itertools.combinations(ms, k):
            d = Counter(r["level"] for r in rows if r["manuscript_id"] in dev)
            e = Counter(r["level"] for r in rows if r["manuscript_id"] not in dev)
            if min(d["page"], d["illumination"]) >= 4 and min(e["page"], e["illumination"]) >= 1:
                options.append((abs(sum(d.values()) / len(rows) - 0.7), dev))
    if not options:
        raise SystemExit("no manuscript split satisfies the level constraints")
    best = min(o[0] for o in options)
    dev = random.Random(42).choice([o[1] for o in options if o[0] == best])
    split = {"dev": [r["image_id"] for r in rows if r["manuscript_id"] in dev],
             "eval": [r["image_id"] for r in rows if r["manuscript_id"] not in dev], "by": "manuscript"}
    sf.write_text(json.dumps(split, indent=2))
where = {i: s for s in ("dev", "eval") for i in split[s]}
summary = {"images": len(rows), "manuscripts": len({r["manuscript_id"] for r in rows}),
           "annotated_images": sum(r["has_annotation"] for r in rows),
           "per_manuscript": Counter(r["manuscript_id"] for r in rows),
           "per_level": Counter(r["level"] for r in rows),
           "per_split_level": Counter(f"{where[r['image_id']]}/{r['level']}" for r in rows),
           "problems": problems, "updated": datetime.now(timezone.utc).isoformat(timespec="seconds")}
(DATA / "dataset_summary.json").write_text(json.dumps(summary, indent=2))
log(f"dataset status: {len(rows)} images, problems={problems}")
print(json.dumps(summary, indent=2))
