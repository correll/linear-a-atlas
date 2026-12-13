"""Z244 (data/z244_key.json): echo rate of other non-accounting words; pin/cups against them."""
import os, json, collections, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z239.py").read(); src = src[:src.index("rng = random.Random(239)")]
g = {"__name__": "z239part"}; exec(compile(src, "z239_part", "exec"), g)
src5 = open(ROOT + "/analysis/co/z235.py").read(); src5 = src5[:src5.index("# P1 order")]; g5 = {"__name__": "z235part"}; exec(compile(src5, "z235_part", "exec"), g5)
by, sg, ix, grams, GROUPS, pool = g["by"], g["sg"], g["ix"], g["grams"], g["GROUPS"], g["pool"]
OTHER = g5["OTHER"]; ins = set(GROUPS["all3"])
first = {}
for d in OTHER:
    if d in ins: continue
    for o in by[d]:
        if len(sg(o["w"])) >= 3: first.setdefault(o["w"], d)
docw = {d: {o["w"] for o in by[d]} for d in by}
def ech(w, excl): return any(v != w and v not in excl for gm in grams(w) for v in ix[gm])
O = sorted(first); oO = sum(ech(w, docw[first[w]]) for w in O)
rng = random.Random(244); n1 = []
for _ in range(10000):
    s = [rng.choice(pool[min(len(sg(w)), 8)]) for w in O]; n1.append(sum(ech(w, set(s)) for w in s))
P = [o["w"] for d in GROUPS["all3"] for o in by[d]]
op = collections.defaultdict(list)
for w in O: op[len(sg(w))].append(w)
def near(L):
    for k in [L, L - 1, L + 1, L - 2, L + 2, L - 3, L + 3, L - 4, L + 4, L - 5]:
        if op.get(k): return k
n2 = []
for _ in range(10000):
    s = [rng.choice(op[near(len(sg(w)))]) if len(sg(w)) >= 3 else None for w in P]
    n2.append(sum(ech(w, docw[first[w]]) for w in s if w))
res = dict(O_words=len(O), O_echoing=oO, O_rate=round(oO / len(O), 3), random_mean=round(float(np.mean(n1)), 2), random_rate=round(float(np.mean(n1)) / len(O), 3),
           P1=dict(p_fewer=float(np.mean([x <= oO for x in n1]))), O_by_length={k: len(v) for k, v in sorted(op.items())},
           P2=dict(pin_cups_echoing=0, O_matched_mean=round(float(np.mean(n2)), 2), p_fewer=float(np.mean([x <= 0 for x in n2]))),
           O_echoing_words=sorted(w for w in O if ech(w, docw[first[w]])))
res["P1"]["holds"] = res["P1"]["p_fewer"] < 0.05; res["P2"]["holds"] = res["P2"]["p_fewer"] < 0.05
json.dump(res, open(ROOT + "/data/z244_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
