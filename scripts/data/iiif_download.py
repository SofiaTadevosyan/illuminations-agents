"""Download the canvases in data/candidates.csv as whole images (no region, no post-processing).

Requests full/full; only if the server refuses that size, falls back to full/!2048,2048 (recorded).
"""
import csv
import hashlib
import io
from datetime import datetime, timezone

from PIL import Image

from common import DATA, ROOT, get, log

logf = DATA / "download_log.csv"
FIELDS = ["url", "path", "status", "sha256", "size_requested", "width", "height", "bytes", "date"]
done = {}
if logf.exists():
    done = {r["path"]: r for r in csv.DictReader(logf.open(encoding="utf-8")) if r["status"] == "ok"}
n = {"ok": 0, "skipped": 0, "failed": 0}
with logf.open("a", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, FIELDS)
    if fh.tell() == 0:
        w.writeheader()
    for c in csv.DictReader((DATA / "candidates.csv").open(encoding="utf-8")):
        ms = c["manuscript_id"]
        dst = DATA / "images" / ms / f"{ms}_{int(c['canvas_index']):04d}.jpg"
        rel = str(dst.relative_to(ROOT))
        if dst.exists():
            same = rel in done and hashlib.sha256(dst.read_bytes()).hexdigest() == done[rel]["sha256"]
            log(f"skip {rel}: " + ("same sha256" if same else "exists but differs from log, not overwritten"))
            n["skipped"] += 1
            continue
        for size in ("full", "!2048,2048"):
            url = f"{c['service_id']}/full/{size}/0/default.jpg"
            r = get(url)
            if r is None or r.status_code not in (400, 403, 413, 501):
                break  # only a refused size justifies the fallback
        row = {"url": url, "path": rel, "size_requested": size,
               "date": datetime.now(timezone.utc).date().isoformat()}
        try:
            if r is None or r.status_code != 200:
                raise ValueError(f"HTTP {r.status_code if r is not None else 'no response'}")
            im = Image.open(io.BytesIO(r.content))
            im.load()
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(r.content)  # bytes exactly as served
            row |= {"status": "ok", "sha256": hashlib.sha256(r.content).hexdigest(),
                    "width": im.width, "height": im.height, "bytes": len(r.content)}
            n["ok"] += 1
            log(f"ok {rel} {im.width}x{im.height} {url}")
        except (ValueError, OSError) as e:
            row["status"] = f"failed: {e}"
            n["failed"] += 1
            log(f"FAILED {url}: {e}")
        w.writerow(row)
log(f"download summary {n}")
