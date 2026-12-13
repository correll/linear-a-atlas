"""Z240 (data/z240_key.json): Knossos-only null for the Z239 isolation."""
import os, json, collections, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z239.py").read(); src = src[:src.index("rng = random.Random(239)")]
g = {"__name__": "z239part"}; exec(compile(src, "z239_part", "exec"), g)
by, D, sg, echoes, GROUPS, pool = g["by"], g["D"], g["sg"], g["echoes"], g["GROUPS"], g["pool"]
ins = set(GROUPS["all3"])
kn = {o["w"] for o in D["occ"] if o["site"] == "Knossos" and o["doc"] not in ins} - {o["w"] for d in ins for o in by[d]}
kp = collections.defaultdict(list)
for w in kn: kp[min(len(sg(w)), 8)].append(w)
def pick(rng, P, n):
    for L in [n] + [n - 1, n + 1, n - 2, n + 2, n - 3]:
        if P.get(L): return rng.choice(P[L])
rng = random.Random(240); words = [o["w"] for d in GROUPS["all3"] for o in by[d]]
nullK = []; nullA = []
for _ in range(10000):
    s = [pick(rng, kp, min(len(sg(w)), 8)) for w in words]; nullK.append(sum(echoes(w, set(s)) for w in s))
for _ in range(2000):
    s = [pick(rng, pool, min(len(sg(w)), 8)) for w in words]; nullA.append(sum(echoes(w, set(s)) for w in s))
res = dict(knossos_types=len(kn), by_length={L: len(v) for L, v in sorted(kp.items())}, echoing=0,
           P1=dict(null_mean_knossos=round(float(np.mean(nullK)), 2), p_fewer=float(np.mean([x <= 0 for x in nullK]))),
           P2=dict(knossos_echo_rate=round(float(np.mean(nullK)) / len(words), 3), all_echo_rate=round(float(np.mean(nullA)) / len(words), 3)))
res["P1"]["holds"] = res["P1"]["p_fewer"] < 0.05
json.dump(res, open(ROOT + "/data/z240_result.json", "w"), indent=1); print(json.dumps(res, indent=1))
