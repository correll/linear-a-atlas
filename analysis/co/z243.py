"""Z243 (data/z243_key.json): word length by register."""
import os, json, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z239.py").read(); src = src[:src.index("rng = random.Random(239)")]
g = {"__name__": "z239part"}; exec(compile(src, "z239_part", "exec"), g)
src5 = open(ROOT + "/analysis/co/z235.py").read(); src5 = src5[:src5.index("# P1 order")]; g5 = {"__name__": "z235part"}; exec(compile(src5, "z235_part", "exec"), g5)
by, D, sg, GROUPS, FORM, role = g["by"], g["D"], g["sg"], g["GROUPS"], g["FORM"], g["role"]
OTHER, NONACC = g5["OTHER"], g5["NONACC"]; ins = set(GROUPS["all3"])
P = [o["w"] for d in ins for o in by[d]]
O = sorted({o["w"] for d in OTHER if d not in ins for o in by[d]} - set(P))
A = sorted({o["w"] for o in D["occ"] if o["doc"] not in NONACC})
F = sorted({o["w"] for d in FORM for o in by[d] if role(o["w"]) is None})
L = lambda ws: float(np.mean([len(sg(w)) for w in ws])); rng = random.Random(243)
n1 = [L(rng.sample(A, len(O))) for _ in range(10000)]; n2 = [L(rng.sample(O, len(P))) for _ in range(10000)]
lo, hi = np.percentile(n2, [2.5, 97.5])
res = dict(n=dict(A=len(A), O=len(O), P=len(P), F=len(F)), mean=dict(A=round(L(A), 2), O=round(L(O), 2), P=round(L(P), 2), F=round(L(F), 2)),
           P1=dict(p=float(np.mean([x >= L(O) for x in n1])), holds=float(np.mean([x >= L(O) for x in n1])) < 0.05),
           P2=dict(O_draws_95=[round(lo, 2), round(hi, 2)], p_longer=float(np.mean([x >= L(P) for x in n2])), holds=bool(lo <= L(P) <= hi)))
json.dump(res, open(ROOT + "/data/z243_result.json", "w"), indent=1); print(json.dumps(res, indent=1))
