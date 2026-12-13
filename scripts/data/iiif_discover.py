"""Find UCLA manifests in the Index of Armenian Manuscripts, cache them, list their canvases.

  uv run python scripts/data/iiif_discover.py fetch LSU1 LSU2     # cache manifests
  uv run python scripts/data/iiif_discover.py summary LSU1        # labels / ranges
"""
import argparse
import csv
import io
import json

from common import DATA, get, log

INDEX = ("https://raw.githubusercontent.com/CVidalG/Index-of-Armenian-Manuscripts/"
         "refs/heads/master/index.tsv")


def text(v):
    """Flatten v2/v3 IIIF language values to a string."""
    if v is None:
        return ""
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        return "; ".join(filter(None, map(text, v)))
    if "@value" in v:
        return text(v["@value"])
    if "value" in v:
        return text(v["value"])
    return "; ".join(text(x) for x in v.values())


def _first(v):
    return v[0] if isinstance(v, list) else v


def canvases(m):
    """Yield canvas dicts (index starts at 1) from a v2 or v3 manifest."""
    v3 = "items" in m
    for i, c in enumerate(m["items"] if v3 else m["sequences"][0]["canvases"], 1):
        if not (c.get("items") if v3 else c.get("images")):
            continue  # canvas without an image (exists in UCLA manifests)
        body = (_first(c["items"][0]["items"][0]["body"]) if v3 else c["images"][0]["resource"])
        if body.get("type") == "Choice":
            body = body["items"][0]
        svc = _first(body.get("service")) or {}
        yield {"canvas_index": i, "canvas_id": c.get("id") or c.get("@id"),
               "label": text(c.get("label")), "width": c.get("width"), "height": c.get("height"),
               "service_id": (svc.get("id") or svc.get("@id") or "").rstrip("/")}


def rights(m):
    """(rights, attribution) exactly as stated in the manifest; empty if absent."""
    rs = m.get("requiredStatement")
    return text(m.get("rights") or m.get("license")), text(rs or m.get("attribution"))


def path(ms):
    """Cached manifest path; index ids may contain '/' (e.g. LSU170/766)."""
    return DATA / "manifests" / f"{ms.replace('/', '-')}.json"


def load(ms):
    return json.loads(path(ms).read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "summary"])
    ap.add_argument("ids", nargs="+")
    a = ap.parse_args()
    if a.cmd == "fetch":
        r = get(INDEX)
        if r is None or r.status_code != 200:
            raise SystemExit("index unreachable")
        rows = {x["ID"]: x for x in csv.DictReader(io.StringIO(r.content.decode("utf-8")), delimiter="\t")
                if "UCLA" in (x["Location"] or "")}
        log(f"index: {len(rows)} UCLA rows")
    for ms in a.ids:
        if a.cmd == "fetch":
            f = path(ms)
            if not f.exists():
                url = rows[ms]["IIIF Manifest"]
                r = get(url)
                if r is None or r.status_code != 200:
                    log(f"manifest FAILED {ms} {url} status={r.status_code if r is not None else None}")
                    continue
                f.write_bytes(r.content)
                log(f"manifest ok {ms} {url}")
        if not path(ms).exists():
            continue
        m = load(ms)
        cs = list(canvases(m))
        print(f"{ms} | {text(m.get('label'))} | {len(cs)} canvases | rights={rights(m)}")
        if a.cmd == "summary":
            print(json.dumps(m.get("metadata"), ensure_ascii=False)[:2500])
            print("ranges:", len(m.get("structures", [])))
            for c in cs:
                print(c["canvas_index"], c["label"], c["width"], c["height"], c["service_id"])


if __name__ == "__main__":
    main()
