"""Z241 (data/z241_key.json): are the signs of the gold pin / ink cups rarer than those of same-length Linear A words?"""
import os, json, collections, random, math
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z239.py").read(); src = src[:src.index("rng = random.Random(239)")]
g = {"__name__": "z239part"}; exec(compile(src, "z239_part", "exec"), g)
by, D, sg, GROUPS, pool, FORM, role = g["by"], g["D"], g["sg"], g["GROUPS"], g["pool"], g["FORM"], g["role"]
ins = set(GROUPS["all3"]); T = [o["w"] for d in GROUPS["all3"] for o in by[d]]
cnt = collections.Counter(s for o in D["occ"] if o["doc"] not in ins for s in sg(o["w"])); N = sum(cnt.values())
top = {s for s, _ in cnt.most_common(40)}
lf = lambda s: math.log((cnt[s] + 0.5) / N)
def stats(ws):
    ss = [s for w in ws for s in sg(w)]
    return float(np.mean([lf(s) for s in ss])), float(np.mean([s not in top for s in ss]))
o1, o2 = stats(T); rng = random.Random(241); n1 = []; n2 = []
for _ in range(10000):
    a, b = stats([rng.choice(pool[min(len(sg(w)), 8)]) for w in T]); n1.append(a); n2.append(b)
var = [o["w"] for d in FORM for o in by[d] if role(o["w"]) is None and len(by[d]) >= 5]
fix = [o["w"] for d in FORM for o in by[d] if role(o["w"]) is not None]
res = dict(P1=dict(mean_logfreq=round(o1, 3), null=round(float(np.mean(n1)), 3), p_lower=float(np.mean([x <= o1 for x in n1]))),
           P2=dict(outside_top40=round(o2, 3), null=round(float(np.mean(n2)), 3), p_higher=float(np.mean([x >= o2 for x in n2]))),
           P3=dict(formula_variable=[round(x, 3) for x in stats(var)], formula_fixed=[round(x, 3) for x in stats(fix)]),
           rare_signs_used=sorted({s for w in T for s in sg(w) if s not in top}, key=lambda s: cnt[s]), rare_counts={s: cnt[s] for w in T for s in sg(w) if s not in top})
res["P1"]["holds"] = res["P1"]["p_lower"] < 0.05; res["P2"]["holds"] = res["P2"]["p_higher"] < 0.05
json.dump(res, open(ROOT + "/data/z241_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
