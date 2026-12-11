"""Z142 (pre-registered in CLAUDE.md): does the generator's stability predict correctness on Linear B?"""
import os, json, random, numpy as np
from scipy.stats import spearmanr
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
rows = []
for s in range(142, 147):
    O = json.load(open(ROOT + f"/data/_scratch/z142_lb_out_{s}.json"))
    rows += [(s, v["stability"], v["correctness"], len(v["words"])) for v in O.values()]
seed = np.array([r[0] for r in rows]); S = np.array([r[1] for r in rows]); C = np.array([r[2] for r in rows])
rho = spearmanr(S, C).correlation
rng = random.Random(142); ge = 0
for _ in range(10000):
    S2 = S.copy()
    for s in range(142, 147):
        m = np.where(seed == s)[0]; v = list(S2[m]); rng.shuffle(v); S2[m] = v
    ge += spearmanr(S2, C).correlation >= rho
hi = S >= .8
bins = {}
for lo, up in ((0, .5), (.5, .65), (.65, .8), (.8, .9), (.9, 1.01)):
    m = (S >= lo) & (S < up); bins[f"{lo}-{min(up, 1)}"] = dict(tablets=int(m.sum()), accuracy=round(float(C[m].mean()), 3) if m.any() else None)
LA = json.load(open(ROOT + "/data/_scratch/z142_la_out.json")); SL = np.array([v["stability"] for v in LA.values()])
out = dict(tablets=len(rows), rho=round(float(rho), 4), p_val=(ge + 1) / 10001, overall_accuracy=round(float(C.mean()), 3),
           stable_tablets=int(hi.sum()), stable_accuracy=round(float(C[hi].mean()), 3) if hi.any() else None,
           unstable_tablets=int((~hi).sum()), unstable_accuracy=round(float(C[~hi].mean()), 3),
           by_stability=bins, linear_a=dict(tablets=len(SL), share_stable=round(float((SL >= .8).mean()), 3), median_stability=round(float(np.median(SL)), 3)),
           linear_b_share_stable=round(float(hi.mean()), 3))
out["PASS"] = out["rho"] > 0 and out["p_val"] < .05 and (out["stable_accuracy"] or 0) >= .75
json.dump(out, open(ROOT + "/data/z142_stability.json", "w"), indent=1); print(json.dumps(out, indent=1))
