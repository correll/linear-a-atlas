"""Z121 (pre-registered 21:2xZ; owner 16:22): object shape vs words on inscribed non-tablet documents."""
import os as _os, re, json, glob, collections, random
import aegean
from math import comb
ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
TXT = _os.path.expanduser("~/mnt/Downloads/linear-a-papers/txt")
LINE = re.compile(r"\b([A-Z]{2,4}) (Z[a-g]) (\d{1,3}) \([^)]*\) \([^)]*\),? ([^;(•\n]{3,80})")
CLS = [("libation table", r"libation table|offering table|altar"), ("small vessel", r"\bcup\b|\bbowl\b|ladle|chalice|conical|spoon|dish|lamp"),
       ("storage vessel", r"pithos|pithoi|\bjar\b|amphora|\bvase\b|jug|sherd|rim"), ("metal object", r"\bax\b|\baxe\b|double ax|\bpin\b|\bring\b|silver|gold|bronze"),
       ("figurine", r"figurine|statuette"), ("other", r".")]
shape = {}
for f in glob.glob(TXT + "/Younger_2024*.txt"):
    for m in LINE.finditer(open(f, errors="ignore").read()):
        k = f"{m.group(1)}{m.group(2)}{m.group(3)}"; d = m.group(4).strip()
        if k in shape: continue
        cls = next(c for c, rx in CLS if re.search(rx, d, re.I)); shape[k] = dict(description=d[:60], cls=cls)
json.dump(dict(_about="Shapes from Younger 2024 catalogue lines (local copy); short descriptive labels only.", shapes=shape), open(ROOT + "/data/object_shapes.json", "w"), indent=1, ensure_ascii=False)
SANCT = {"Iouktas", "Syme", "Psykhro", "Kophinas", "Arkhalkhori", "Vrysinas", "Kythera"}
FORM = re.compile(r"SA-SA-RA|A-TA-I-\*301|U-NA-KA-NA-SI|I-PI-NA-MA|SI-RU-TE|U-NA-RU-KA-NA-TI")
rows = []
for d in aegean.load("lineara"):
    k = re.sub(r"(?<=\d)[a-z]$", "", d.id)
    if k not in shape: continue
    W = [t.text for t in d.tokens if t.kind.value == "word"]
    rows.append(dict(id=d.id, site=d.meta.site, sanct=d.meta.site in SANCT, cls=shape[k]["cls"], form=any(FORM.search(w) for w in W), words=W))
def fisher(a, b, c, dd):
    n = a + b + c + dd; r1 = a + b; c1 = a + c
    return sum(comb(c1, x) * comb(n - c1, r1 - x) for x in range(a, min(r1, c1) + 1)) / comb(n, r1)
def tab(R):
    a = sum(r["form"] for r in R if r["cls"] == "libation table"); b = sum(not r["form"] for r in R if r["cls"] == "libation table")
    c = sum(r["form"] for r in R if r["cls"] != "libation table"); dd = sum(not r["form"] for r in R if r["cls"] != "libation table"); return a, b, c, dd
A = tab(rows); pa = fisher(*A)
S = tab([r for r in rows if r["sanct"]]); N = tab([r for r in rows if not r["sanct"]])
def mh(R):   # sum over strata of formula objects that are libation tables
    return sum(r["form"] and r["cls"] == "libation table" for r in R)
obs = mh(rows); rng = random.Random(121); null = []
for _ in range(10000):
    R2 = []
    for st_ in (True, False):
        g = [r for r in rows if r["sanct"] == st_]; cl = [r["cls"] for r in g]; rng.shuffle(cl)
        R2 += [dict(r, cls=c) for r, c in zip(g, cl)]
    null.append(mh(R2))
pb = (1 + sum(x >= obs for x in null)) / 10001
desc = collections.defaultdict(collections.Counter)
for r in rows:
    for w in set(r["words"]): desc[w][r["cls"]] += 1
rec = {w: dict(c) for w, c in desc.items() if sum(c.values()) >= 2}
out = dict(shapes_found=len(shape), objects_joined=len(rows), by_class=dict(collections.Counter(r["cls"] for r in rows)),
           a=dict(table=A, share_table=round(A[0] / max(1, A[0] + A[1]), 3), share_other=round(A[2] / max(1, A[2] + A[3]), 3), p=round(pa, 6)),
           b=dict(sanctuary=S, other_sites=N, p_within_site_class=round(pb, 4)), c_words_on_2plus_objects=rec)
json.dump(out, open(ROOT + "/data/z121_object_shapes.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in out.items() if k != "c_words_on_2plus_objects"}, ensure_ascii=False)); print(rec)
