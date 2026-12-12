"""Z169: how accurate must lore be? Oracle lore (z162 rung L6: each good described from its true sign's uses) is
corrupted at error rate e: measure mix -> (1-e) m + e Dirichlet(1); each size bucket toggled with probability e (never
empty); sex flag flipped with probability e; abundance band replaced by a random band with probability e.
e in {0, 0.1, 0.2, 0.3, 0.5}; Pylos and Knossos, 250 tablets x 5 draws x 5 noise seeds; exact assignment, greedy, M1."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L
def corrupt(specs, e, rng):
    out = {}
    for c, s in specs.items():
        s = dict(s); m = s["measured"]; d = np.random.default_rng(rng.randrange(1 << 30)).dirichlet(np.ones(len(B.MEAS)))
        s["measured"] = {k: (1 - e) * m.get(k, 0.0) + e * d[i] for i, k in enumerate(B.MEAS)}
        sz = [b for b in B.SIZES if (b in s["sizes"]) != (rng.random() < e)]; s["sizes"] = sz or [rng.choice(B.SIZES)]
        if rng.random() < e: s["sexed"] = not s["sexed"]
        if rng.random() < e: s["abundance"] = rng.choice(B.BANDS)
        out[c] = s
    return out
if __name__ == "__main__":
    occ, ctx = B.build(); rows = []
    for site in ("Pylos", "Knossos"):
        O = [o for o in occ if o["site"] == site]; docs = sorted({o["doc"] for o in O})
        for e in (0.0, 0.1, 0.2, 0.3, 0.5):
            V = []
            for seed in range(5):
                rng = random.Random(11 * 250 + seed); keep = set(rng.sample(docs, 250)); Os = [o for o in O if o["doc"] in keep]
                orc = L.rung_specs(6, Os)
                for ns in range(5 if e > 0 else 1):
                    V.append(L.scores(*L.unary(Os, corrupt(orc, e, random.Random(1000 * seed + ns)))))
            row = dict(site=site, e=e, exact=round(float(np.mean([v[0] for v in V])), 3), greedy=round(float(np.mean([v[1] for v in V])), 3), m1=round(float(np.mean([v[2] for v in V])), 3))
            rows.append(row); print(row, flush=True)
    json.dump(dict(rows=rows, hand_lore_L5_250={"Pylos": [0.316, 0.318, 0.616], "Knossos": [0.175, 0.292, 0.382]}), open(B.ROOT + "/data/z169_lore_error.json", "w"), indent=1)
