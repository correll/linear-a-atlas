"""Z167: robustness of Z165 to small changes in the size lore. 300 perturbed lore files: for each good, with probability
0.5 one size bucket is added or removed at random (never leaving it empty); everything else as Z165 (k = 20, exact
assignment). Reported: distribution of exact hits and M1; share of perturbations with exact >= 0.4."""
import os, sys, json, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z164 as A, z166 as L
if __name__ == "__main__":
    la = A.build(); rng = random.Random(167); res = []
    for t in range(300):
        sp = L.specs(3)
        for c, s in sp.items():
            if rng.random() < 0.5:
                sz = list(s["sizes"]); other = [x for x in B.SIZES if x not in sz]
                if (rng.random() < 0.5 and len(sz) > 1) or not other: sz.remove(rng.choice(sz))
                else: sz.append(rng.choice(other))
                s["sizes"] = sz
        r = L.run(la, sp); res.append(dict(exact=r["exact"], m1=r["m1"], right=r["assignment_right"]))
    ex = np.array([r["exact"] for r in res]); m1 = np.array([r["m1"] for r in res])
    from collections import Counter
    out = dict(n=len(res), exact_mean=round(float(ex.mean()), 3), exact_quantiles={q: float(np.quantile(ex, q)) for q in (0.05, 0.25, 0.5, 0.75, 0.95)},
               share_exact_ge_0_4=round(float((ex >= 0.4).mean()), 3), m1_mean=round(float(m1.mean()), 3), share_m1_ge_0_6=round(float((m1 >= 0.6).mean()), 3),
               how_often_each_good_right=dict(Counter(g for r in res for g in r["right"]).most_common()))
    print(json.dumps(out)); json.dump(out, open(B.ROOT + "/data/z167_size_robustness.json", "w"), indent=1)
