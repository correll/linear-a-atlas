"""Z171: equal-sized control for Z170. Instead of 'e = 0.3' (which changes components by different amounts), ONE
component of the oracle lore (measure mix, sizes, sex flag, abundance band) is permuted among the goods (each good gets
another good's value), the rest stays exact. Loss = oracle exact minus shuffled exact = the information that component
carries beyond the others. Pylos and Knossos, 250 tablets x 5 draws x 10 permutations; exact, greedy, M1."""
import os, sys, json, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L
def shuffle_one(specs, comp, rng):
    keys = sorted(specs); vals = [specs[k][comp] for k in keys]; rng.shuffle(vals)
    out = {k: dict(specs[k]) for k in keys}
    for k, v in zip(keys, vals): out[k][comp] = v
    return out
if __name__ == "__main__":
    occ, ctx = B.build(); rows = []
    for site in ("Pylos", "Knossos"):
        O = [o for o in occ if o["site"] == site]; docs = sorted({o["doc"] for o in O})
        for comp in ("none", "measured", "sizes", "sexed", "abundance"):
            V = []
            for seed in range(5):
                rng = random.Random(11 * 250 + seed); keep = set(rng.sample(docs, 250)); Os = [o for o in O if o["doc"] in keep]; orc = L.rung_specs(6, Os)
                for ns in range(10 if comp != "none" else 1):
                    V.append(L.scores(*L.unary(Os, orc if comp == "none" else shuffle_one(orc, comp, random.Random(1000 * seed + ns)))))
            row = dict(site=site, shuffled=comp, exact=round(float(np.mean([v[0] for v in V])), 3), greedy=round(float(np.mean([v[1] for v in V])), 3), m1=round(float(np.mean([v[2] for v in V])), 3))
            rows.append(row); print(row, flush=True)
    json.dump(dict(rows=rows), open(B.ROOT + "/data/z171_component_shuffle.json", "w"), indent=1)
