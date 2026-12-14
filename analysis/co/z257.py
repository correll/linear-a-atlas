"""Z257 (data/z257_key.json): log-linear pool of the Z256 channels with nested leave-one-sign-out weights."""
import os, json, math, itertools, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z256.py").read(); src = src[:src.index("rng = random.Random(256)")]
g = {"__name__": "z256part"}; exec(compile(src, "z256_part", "exec"), g)
KNOWN, CLASSES, cons, ch, prior, dist, SIGNS, cnt = (g[k] for k in ["KNOWN", "CLASSES", "cons", "ch", "prior", "dist", "SIGNS", "cnt"])
K = ["CRIB", "COMPANY", "ALT"]
D = {X: (prior(X), {k: dist(ch[k][X], prior(X)) for k in K}) for X in SIGNS}
def pool(X, w):
    pr, d = D[X]; lv = {c: (1 - sum(w)) * math.log(pr[c]) + sum(wk * math.log(d[k][c]) for wk, k in zip(w, K)) for c in CLASSES}
    m = max(lv.values()); z = sum(math.exp(v - m) for v in lv.values()); return {c: math.exp(v - m) / z for c, v in lv.items()}
GRID = list(itertools.product([0, .25, .5, 1], repeat=3))
LP = {w: {X: math.log(pool(X, w)[cons(X)]) for X in KNOWN} for w in GRID}
chosen = {}; nest = {}; top = {}
for X in KNOWN:
    w = max(GRID, key=lambda w: sum(LP[w][Y] for Y in KNOWN if Y != X)); chosen[X] = w
    p = pool(X, w); nest[X] = math.log(p[cons(X)]); top[X] = (max(p, key=p.get), max(p.values()))
crib = LP[(1, 0, 0)]
diff = np.array([nest[X] - crib[X] for X in KNOWN]); rng = np.random.default_rng(257)
flips = [(diff * rng.choice([-1, 1], len(diff))).mean() for _ in range(10000)]
acc_n = sum(top[X][0] == cons(X) for X in KNOWN)
acc_c = sum(max(pool(X, (1, 0, 0)).items(), key=lambda kv: kv[1])[0] == cons(X) for X in KNOWN)
rel = {}
for lo, hi in [(0, .3), (.3, .5), (.5, 1.01)]:
    xs = [X for X in KNOWN if lo <= top[X][1] < hi]; rel[f"{lo}-{min(hi, 1)}"] = f"{sum(top[X][0] == cons(X) for X in xs)}/{len(xs)}"
res = dict(signs=len(KNOWN), nested_mean_logp=round(float(np.mean(list(nest.values()))), 3), crib_mean_logp=round(float(np.mean(list(crib.values()))), 3),
           p_signflip=float(np.mean([f >= diff.mean() for f in flips])), nested_top1=acc_n, crib_top1=acc_c,
           chosen_settings=collections.Counter(str(w) for w in chosen.values()).most_common(5), reliability_by_top_prob=rel,
           best_full_data_setting=str(max(GRID, key=lambda w: sum(LP[w].values()))))
res["P1"] = dict(holds=res["nested_mean_logp"] > res["crib_mean_logp"] and res["p_signflip"] < 0.05)
res["P2"] = dict(holds=acc_n >= acc_c)
if res["P1"]["holds"]:
    w = max(GRID, key=lambda w: sum(LP[w].values()))
    res["P3_undeciphered"] = {X: sorted(((c, round(p, 2)) for c, p in pool(X, w).items()), key=lambda t: -t[1])[:4] for X in SIGNS if X not in KNOWN}
json.dump(res, open(ROOT + "/data/z257_result.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False))
