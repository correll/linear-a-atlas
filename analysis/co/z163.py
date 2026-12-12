"""Z163: lore from a neighbouring read archive. Each good's description (measure mix, sizes, sex share, abundance) is
estimated from its TRUE sign at the source site (z162 rung L6 on the source), then used to read the signs of the target
site, whose signs are hidden. Observables 'la' (measured vs counted, z159) and 'full'. Knossos -> Pylos and Pylos -> Knossos;
target all tablets and 250 (5 draws). Metrics as z162 (exact assignment, greedy, M1 top-3)."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L, z159 as Z9
def read(target_occ, specs, obs):
    if obs == "la":
        keep = B.MEAS; B.MEAS = ["measured", "count"]
        try: s, n, Sm = L.unary(Z9.la_occ(target_occ), {c: Z9.la_spec(v) for c, v in specs.items()})
        finally: B.MEAS = keep
    else: s, n, Sm = L.unary(target_occ, specs)
    return L.scores(s, n, Sm)
if __name__ == "__main__":
    occ, ctx = B.build(); res = []
    for src, tgt in (("Knossos", "Pylos"), ("Pylos", "Knossos")):
        S = [o for o in occ if o["site"] == src]; T = [o for o in occ if o["site"] == tgt]; specs = L.rung_specs(6, S)
        docs = sorted({o["doc"] for o in T})
        for n in (None, 250):
            R = collections.defaultdict(list)
            for seed in ([0] if n is None else range(5)):
                rng = random.Random(13 * (n or 0) + seed); keep = set(docs) if n is None else set(rng.sample(docs, n)); Ts = [o for o in T if o["doc"] in keep]
                for obs in ("la", "full"): R[obs].append(read(Ts, specs, obs))
            row = dict(source=src, target=tgt, size=n or len(docs), **{obs: [round(float(np.mean([x[k] for x in v])), 3) for k in range(3)] for obs, v in R.items()})
            res.append(row); print(row, flush=True)
    json.dump(dict(columns=["exact assignment hit", "greedy hit", "M1 top-3"], rows=res), open(B.ROOT + "/data/z163_neighbour_lore.json", "w"), indent=1)
