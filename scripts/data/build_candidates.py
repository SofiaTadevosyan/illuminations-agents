"""Join scripts/data/selection.csv with the cached manifests -> data/candidates.csv."""
import csv
from pathlib import Path

from common import DATA
from iiif_discover import canvases, load, rights, text

FIELDS = ["manuscript_id", "manuscript_label", "canvas_index", "canvas_id", "label", "width", "height",
          "service_id", "manifest_url", "rights", "attribution", "repository", "rights_contact",
          "level", "level_checked", "level_note", "reason"]
# manifest URLs as fetched (the @id inside UCLA manifests points to an internal host)
urls = {}
for line in (DATA.parent / "logs" / "downloader.log").read_text(encoding="utf-8").splitlines():
    p = line.split()
    if p[1:3] == ["manifest", "ok"]:
        urls[p[3].replace("/", "-")] = p[4]
rows = []
for s in csv.DictReader((Path(__file__).parent / "selection.csv").open(encoding="utf-8")):
    m = load(s["manuscript_id"])
    c = next(c for c in canvases(m) if c["canvas_index"] == int(s["canvas_index"]))
    meta = {text(x["label"]): text(x["value"]) for x in m.get("metadata", [])}
    r, a = rights(m)
    rows.append({**s, **c, "manuscript_label": text(m.get("label")), "rights": r, "attribution": a,
                 "repository": meta.get("Repository", ""), "rights_contact": meta.get("Rights contact", ""),
                 "manifest_url": urls[s["manuscript_id"]]})
with (DATA / "candidates.csv").open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, FIELDS)
    w.writeheader()
    w.writerows(rows)
print(len(rows), "candidates")
