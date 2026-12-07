"""Pack every object's photo and drawing into sprite sheets (8x8 cells of 360px) for the dashboard."""
import json, os, math
from PIL import Image, ImageOps
REPO = "/home/claude/dl/lineara/repo"
OUT = "/home/claude/work/enrich/sprites"; os.makedirs(OUT, exist_ok=True)
CELL, GRID = 360, 8
ins = json.load(open(f"{REPO}/items_analysis/inscriptions.json"))
index = {}
for kind, field in [("photo", "images"), ("drawing", "facsimileImages")]:
    items = [(n, r[field][0]) for n, r in ins if r.get(field) and os.path.exists(f"{REPO}/{r[field][0]}")]
    per = GRID * GRID
    for s in range(math.ceil(len(items) / per)):
        sheet = Image.new("RGB", (CELL * GRID, CELL * GRID), (255, 255, 255))
        for i, (name, path) in enumerate(items[s * per:(s + 1) * per]):
            try:
                im = Image.open(f"{REPO}/{path}"); im = ImageOps.exif_transpose(im).convert("RGB")
            except Exception as e:
                print("bad", path, e); continue
            w, h = im.size
            im.thumbnail((CELL - 8, CELL - 8), Image.LANCZOS)
            x, y = (i % GRID) * CELL, (i // GRID) * CELL
            sheet.paste(im, (x + (CELL - im.width) // 2, y + (CELL - im.height) // 2))
            index.setdefault(name, {})[kind] = {"sheet": f"{kind}_{s:02d}", "cell": i, "w": w, "h": h}
        sheet.save(f"{OUT}/{kind}_{s:02d}.jpg", quality=72, optimize=True, progressive=True)
json.dump(index, open(f"{OUT}/index.json", "w"))
print(len(index), sum('photo' in v for v in index.values()), sum('drawing' in v for v in index.values()))
