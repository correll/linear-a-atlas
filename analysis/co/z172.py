"""Z172: held-out oracle. Z162's oracle lore was measured on the same 250 tablets it then reads (in-sample). Here the
lore is measured on the site's OTHER tablets (all tablets not in the 250) and used to read the 250. Pylos and Knossos,
5 draws; observables full and Linear A-like ('la'); exact, greedy, M1. Compares in-sample oracle (Z162), held-out
oracle (this), neighbour-site lore (Z163) and hand lore (Z162 L5)."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L, z163 as N
if __name__ == "__main__":
    occ, ctx = B.build(); rows = []
    for site in ("Pylos", "Knossos"):
        O = [o for o in occ if o["site"] == site]; docs = sorted({o["doc"] for o in O}); R = collections.defaultdict(list)
        for seed in range(5):
            rng = random.Random(11 * 250 + seed); keep = set(rng.sample(docs, 250))
            Os = [o for o in O if o["doc"] in keep]; Src = [o for o in O if o["doc"] not in keep]
            held = L.rung_specs(6, Src); ins = L.rung_specs(6, Os)
            for name, sp in (("in_sample", ins), ("held_out", held)):
                for obs in ("full", "la"): R[(name, obs)].append(N.read(Os, sp, obs))
        for (name, obs), V in R.items():
            row = dict(site=site, oracle=name, obs=obs, exact=round(float(np.mean([v[0] for v in V])), 3), greedy=round(float(np.mean([v[1] for v in V])), 3), m1=round(float(np.mean([v[2] for v in V])), 3))
            rows.append(row); print(row, flush=True)
    json.dump(dict(rows=rows), open(B.ROOT + "/data/z172_heldout_oracle.json", "w"), indent=1)
