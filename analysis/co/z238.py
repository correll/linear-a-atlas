"""Z238 (data/z238_key.json): 3-sign echoes of formula / account vocabulary in the other non-accounting texts."""
import os, sys, json, collections, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z235.py").read(); src = src[:src.index("# P1 order")]
g = {"__name__": "z235part"}; exec(compile(src, "z235_part", "exec"), g)
by, NONACC, FORM, OTHER, D = g["by"], g["NONACC"], g["FORM"], g["OTHER"], g["D"]
sg = lambda w: w.split("-")
grams = lambda w: {tuple(sg(w)[i:i + 3]) for i in range(len(sg(w)) - 2)}
FV = {o["w"] for d in FORM for o in by[d]}; AV = {o["w"] for o in D["occ"] if o["reg"] == "admin" and o["doc"] not in NONACC}
def index(V):
    ix = collections.defaultdict(set)
    for w in V:
        for gm in grams(w): ix[gm].add(w)
    return ix
FI, AI = index(FV), index(AV)
def echo(w, ix): return sorted({v for gm in grams(w) for v in ix.get(gm, ()) if v != w})
TGT = sorted({o["w"] for d in OTHER for o in by[d] if len(sg(o["w"])) >= 3})
pool = collections.defaultdict(list)
for w in {o["w"] for o in D["occ"]} - set(TGT) - FV:
    if len(sg(w)) >= 3: pool[min(len(sg(w)), 7)].append(w)
rate = lambda ws, ix: float(np.mean([bool(echo(w, ix)) for w in ws]))
oF, oA = rate(TGT, FI), rate(TGT, AI); rng = random.Random(238); nF = []; nA = []
for _ in range(10000):
    s = [rng.choice(pool[min(len(sg(w)), 7)]) for w in TGT]; nF.append(rate(s, FI)); nA.append(rate(s, AI))
res = dict(targets=len(TGT),
           P1=dict(formula_echo=round(oF, 3), null=round(float(np.mean(nF)), 3), p=float(np.mean([x >= oF for x in nF]))),
           P2=dict(account_echo=round(oA, 3), null=round(float(np.mean(nA)), 3), p_excess=float(np.mean([x >= oA for x in nA]))),
           P3={d: {o["w"]: dict(formula=echo(o["w"], FI), accounts=echo(o["w"], AI)[:8]) for o in by[d]} for d in ("KNZf31", "KNZc6", "KNZc7")},
           all_formula_echoes={w: echo(w, FI) for w in TGT if echo(w, FI)})
res["P1"]["holds"] = res["P1"]["p"] < 0.05; res["P2"]["holds"] = res["P2"]["p_excess"] > 0.05
json.dump(res, open(ROOT + "/data/z238_result.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
