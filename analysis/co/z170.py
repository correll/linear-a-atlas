"""Z170: which lore detail must be precise? Oracle lore (z162 L6) with errors (z169 scheme, e = 0.3) in ONE component
at a time (measure mix, sizes, sex flag, abundance band), the rest left exact; plus 'all' (= Z169 e 0.3). Pylos and
Knossos, 250 tablets x 5 draws x 5 noise seeds; exact assignment, greedy, M1."""
import os, sys, json, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L, z169 as E
def corrupt_one(specs, comp, e, rng):
    bad = E.corrupt(specs, e, rng); out = {}
    for c, s in specs.items():
        s = dict(s)
        if comp in ("measured", "all"): s["measured"] = bad[c]["measured"]
        if comp in ("sizes", "all"): s["sizes"] = bad[c]["sizes"]
        if comp in ("sexed", "all"): s["sexed"] = bad[c]["sexed"]
        if comp in ("abundance", "all"): s["abundance"] = bad[c]["abundance"]
        out[c] = s
    return out
if __name__ == "__main__":
    occ, ctx = B.build(); rows = []
    for site in ("Pylos", "Knossos"):
        O = [o for o in occ if o["site"] == site]; docs = sorted({o["doc"] for o in O})
        for comp in ("none", "measured", "sizes", "sexed", "abundance", "all"):
            V = []
            for seed in range(5):
                rng = random.Random(11 * 250 + seed); keep = set(rng.sample(docs, 250)); Os = [o for o in O if o["doc"] in keep]; orc = L.rung_specs(6, Os)
                for ns in range(5 if comp != "none" else 1):
                    V.append(L.scores(*L.unary(Os, orc if comp == "none" else corrupt_one(orc, comp, 0.3, random.Random(1000 * seed + ns)))))
            row = dict(site=site, corrupted=comp, exact=round(float(np.mean([v[0] for v in V])), 3), greedy=round(float(np.mean([v[1] for v in V])), 3), m1=round(float(np.mean([v[2] for v in V])), 3))
            rows.append(row); print(row, flush=True)
    json.dump(dict(rows=rows), open(B.ROOT + "/data/z170_component_error.json", "w"), indent=1)
