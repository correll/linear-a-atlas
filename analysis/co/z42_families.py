"""P31 Z42 (pre-registered 14:35Z): stem families (Z41: recurring stem + one-sign variant used once) as crossings.
For each stem-variant pair: does the variant's tablet share (a) a commodity family with the stem's tablets, (b) the
site, (c) a Schoep type? Null: the variant's tablet replaced by a random tablet with the same property defined (10,000
draws of all pairs). Writes data/z42_families.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, collections, random
import aegean
FAM = [("grain", r"^(GRA|HORD)"), ("wine", r"^VIN"), ("oil", r"^OLE"), ("olives", r"^OLIV"), ("figs", r"^(NI|FIC)\b"), ("CYP", r"^CYP"),
       ("cloth", r"^TELA"), ("livestock", r"^(\*21|\*22|\*23|\*85|CAP)"), ("people", r"^(VIR|MUL)")]
A = json.load(open(ROOT + "/data/annotations.json")); TY = {}
for d, x in A.items():
    m = re.search(r"Schoep 2002 type ([IV]+[ab]?)", json.dumps(x, ensure_ascii=False))
    if m: TY[d] = m.group(1)
Z41 = json.load(open(ROOT + "/data/z40_hapax_splits.json"))["Z41"]["words"]
DOC = {}; WD = collections.defaultdict(set)
for d in aegean.load("lineara"):
    f = {n for t in d.tokens if t.kind.value == "logogram" for n, rx in FAM if re.match(rx, t.text)}
    DOC[d.id] = dict(site=d.meta.site, fam=f, type=TY.get(d.id))
    for t in d.tokens:
        if t.kind.value == "word": WD[t.text].add(d.id)
pairs = [(v, stem) for v, L in Z41.items() for (_, _, stem) in L]
rng = random.Random(42); out = {"pairs": len(pairs)}
def run(key, share):
    P = [(v, s) for v, s in pairs if any(share(DOC[i], None) is not None for i in WD[v]) and any(share(DOC[i], None) is not None for i in WD[s])]
    pool = [i for i in DOC if share(DOC[i], None) is not None]
    def hit(vdocs, s): return any(share(DOC[a], DOC[b]) for a in vdocs for b in WD[s] if a != b)
    obs = sum(hit(WD[v], s) for v, s in P); null = []
    for _ in range(10000): null.append(sum(hit([rng.choice(pool)], s) for v, s in P))
    out[key] = dict(pairs=len(P), shared=obs, null_mean=round(sum(null) / len(null), 2), p=round((1 + sum(x >= obs for x in null)) / 10001, 4))
    print(key, out[key], flush=True)
run("commodity", lambda a, b: (bool(a["fam"]) or None) if b is None else bool(a["fam"] & b["fam"]))
run("site", lambda a, b: True if b is None else a["site"] == b["site"])
run("Schoep type", lambda a, b: (a["type"] is not None or None) if b is None else (a["type"] is not None and a["type"] == b["type"]))
json.dump(out, open(ROOT + "/data/z42_families.json", "w"), indent=1)
