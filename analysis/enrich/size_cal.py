"""Calibrate GORILA drawing scale (pixels per cm) per volume from OCR'd dimension captions, then estimate size of every drawn object."""
import json, re, os, glob, collections, statistics
REPO = "/home/claude/dl/lineara/repo"; OCR = "/home/claude/dl/gorila_ocr"
INS = dict((n, r) for n, r in json.load(open(f"{REPO}/items_analysis/inscriptions.json")))
SPR = json.load(open("enrich/sprites/index.json"))
num = r"(\d{1,2}[,.]\d{1,2})"
DIM = re.compile(num + r"\s*[x×X%]\s*" + num + r"(?:\s*[x×X%]\s*" + num + ")?")
page_objs = collections.defaultdict(list)
for n, r in INS.items():
    u = r.get("imageRightsURL", "")
    m = re.match(r"papers/GORILA-Vol(\d)\.pdf#page=(\d+)", u)
    if m and n in SPR and "drawing" in SPR[n]: page_objs[(int(m.group(1)), int(m.group(2)))].append(n)
ratios = collections.defaultdict(list); pairs = []
for (v, p), objs in page_objs.items():
    f = f"{OCR}/v{v}/p{p:03d}.txt"
    if not os.path.exists(f): continue
    t = open(f, errors="ignore").read()
    dims = []
    for m in DIM.finditer(t):
        a, b = float(m.group(1).replace(",", ".")), float(m.group(2).replace(",", "."))
        if 0.5 <= a <= 40 and 0.5 <= b <= 40: dims.append((a, b))
    bases = sorted(set(re.sub(r"[a-z]$", "", o) for o in objs))
    if len(bases) == 1 and len(dims) == 1:
        a, b = dims[0]
        for o in objs:
            w, h = SPR[o]["drawing"]["w"], SPR[o]["drawing"]["h"]
            r1 = max(w, h) / max(a, b)
            ratios[v].append(r1); pairs.append((v, o, a, b, w, h, r1))
cal = {}
for v, rs in sorted(ratios.items()):
    rs = sorted(rs); q = lambda f: rs[int(f * (len(rs) - 1))]
    cal[v] = statistics.median(rs)
    print(f"vol {v}: n={len(rs)} median px/cm={cal[v]:.1f} IQR={q(.25):.1f}-{q(.75):.1f}")
json.dump({"cal": cal, "pairs": pairs}, open("enrich/size_cal.json", "w"))
