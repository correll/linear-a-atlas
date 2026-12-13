"""Z245 (data/z245_key.json): 2-sign echoes between the gold pin and the two ink cups."""
import os, json, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z239.py").read(); src = src[:src.index("rng = random.Random(239)")]
g = {"__name__": "z239part"}; exec(compile(src, "z239_part", "exec"), g)
by, sg, pool = g["by"], g["sg"], g["pool"]
W = {d: [o["w"] for o in by[d]] for d in ("KNZf31", "KNZc6", "KNZc7")}
run = lambda w, k: {tuple(sg(w)[i:i + k]) for i in range(len(sg(w)) - k + 1)}
def pairs(A, B, k=2):
    out = [(a, b, sorted("-".join(x) for x in run(a, k) & run(b, k))) for a in A for b in B]; return [x for x in out if x[2]]
rnd = lambda ws, rng: [rng.choice(pool[min(len(sg(w)), 8)]) for w in ws]
rng = random.Random(245); res = {}
for key, (x, ys) in {"P1": ("KNZc6", ["KNZc7"]), "P2": ("KNZf31", ["KNZc6", "KNZc7"])}.items():
    B = [w for y in ys for w in W[y]]; obs = pairs(W[x], B); null = []
    for _ in range(10000): null.append(len(pairs(rnd(W[x], rng), [w for y in ys for w in rnd(W[y], rng)])))
    res[key] = dict(pairs=len(obs), null_mean=round(float(np.mean(null)), 2), p=float(np.mean([n >= len(obs) for n in null])), shared=obs, holds=float(np.mean([n >= len(obs) for n in null])) < 0.05)
allw = [(d, w) for d, ws in W.items() for w in ws]
res["P3"] = dict(three_sign=[(d1, a, d2, b, s) for i, (d1, a) in enumerate(allw) for (d2, b) in allw[i + 1:] if d1 != d2 for s in [sorted("-".join(x) for x in run(a, 3) & run(b, 3))] if s])
json.dump(res, open(ROOT + "/data/z245_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
