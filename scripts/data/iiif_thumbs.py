"""Contact sheets of IIIF thumbnails, for choosing canvases by eye (never part of the dataset).

  uv run python scripts/data/iiif_thumbs.py OUT_DIR LSU1:1-24 LSU2:1-40:2   # ms:first-last[:step]
"""
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from common import get, log
from iiif_discover import canvases, load

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
W, H, COLS, PER = 180, 260, 10, 40
for spec in sys.argv[2:]:
    ms, rng, *step = spec.split(":")
    a, b = map(int, rng.split("-"))
    keep = set(range(a, b + 1, int(step[0]) if step else 1))
    cs = [c for c in canvases(load(ms)) if c["canvas_index"] in keep]
    fails = 0
    for p in range(0, len(cs), PER):
        part = cs[p:p + PER]
        sheet = Image.new("RGB", (W * COLS, H * ((len(part) - 1) // COLS + 1)), "white")
        d = ImageDraw.Draw(sheet)
        for k, c in enumerate(part):
            x, y = W * (k % COLS), H * (k // COLS)
            f = out / f"{ms}_{c['canvas_index']:04d}.jpg"
            if not f.exists():
                r = get(f"{c['service_id']}/full/{W},/0/default.jpg")
                if r is None or r.status_code != 200:
                    fails += 1
                    continue
                f.write_bytes(r.content)
            im = Image.open(io.BytesIO(f.read_bytes())).convert("RGB")
            sheet.paste(im.crop((0, 0, W, min(im.height, H - 14))), (x, y + 14))
            d.text((x + 4, y + 1), f"{ms} #{c['canvas_index']}", fill="red")
        name = out / f"sheet_{ms}_{part[0]['canvas_index']:04d}.jpg"
        sheet.save(name)
        print(name)
    log(f"thumbnails {spec}: {len(cs)} viewed, {fails} failed")
