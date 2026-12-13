"""Z246 (descriptive, no prediction): slot-by-slot table of the formula texts from Z235-Z237 roles."""
import os, json, collections
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z235.py").read(); src = src[:src.index("# P1 order")]
g = {"__name__": "z235part"}; exec(compile(src, "z235_part", "exec"), g)
src2 = open(ROOT + "/analysis/co/z235.py").read(); src2 = src2[src2.index("def role(w):"):src2.index("texts = []")]; exec(src2, g)
by, role, FORM, T, D = g["by"], g["role"], g["FORM"], g["T"], g["D"]
NAME = {0: "OPENER", 2: "SA-SA-RA-ME", 3: "U-NA-KA-NA-SI", 4: "I-PI-NA-MA", 5: "SI-RU-TE"}
V = {o["w"] for o in D["occ"]}; sg = lambda w: w.split("-")
grams = lambda w: {tuple(sg(w)[i:i + 3]) for i in range(len(sg(w)) - 2)}
ix = collections.defaultdict(set)
for w in V:
    for gm in grams(w): ix[gm].add(w)
adm = collections.Counter(o["w"] for o in D["occ"] if o["reg"] == "admin")
rows = []
for d in sorted(FORM, key=lambda d: -len(by[d])):
    ws = [o["w"] for o in by[d]]; out = []; last = -1
    for i, w in enumerate(ws):
        r = role(w)
        if r is not None: lab = NAME[r]; last = max(last, r)
        elif T.ROLES0.get((d, i)) == "PLACE": lab = "PLACE"
        elif last < 0: lab = "before opener/fixed words"
        elif last == 5 or (i == len(ws) - 1 and last >= 3): lab = "TAIL"
        else: lab = f"in slot after {NAME[last] if last in NAME else 'place'}"
        out.append(dict(word=w, slot=lab, in_accounts=adm[w], echoes=sorted({v for gm in grams(w) for v in ix[gm] if v != w})[:5]))
    rows.append(dict(doc=d, site=by[d][0]["site"], object=by[d][0]["cls"], words=out))
json.dump(rows, open(ROOT + "/data/z246_structure.json", "w"), indent=1, ensure_ascii=False)
for r in rows:
    if len(r["words"]) >= 4:
        print(r["doc"], r["site"]); [print("   ", x["slot"].ljust(28), x["word"].ljust(26), ("A%d" % x["in_accounts"]) if x["in_accounts"] else "", ", ".join(x["echoes"])) for x in r["words"]]
