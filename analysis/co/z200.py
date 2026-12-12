"""Z200: the tempered join from the evidence-combination literature (Miller & Dunson 2019 coarsening; exchangeable
correlation between uses): a sign's n uses count as n_eff = n / (1 + (n - 1) * rho) independent uses; rho = 0 is the
summed likelihood (Z198-Z199), rho = 1 the average (Z193-Z197). Writing layer = mean per-use log ratio x n_eff;
abundance per sign. rho chosen on Knossos (full corpus, grid below, ties -> smaller rho), then tested unchanged on
Pylos (full + 20 halves, seed 197), Thebes, Mycenae+Tiryns against rho = 0 and rho = 1."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L
GRID = [0.0, 0.003, 0.01, 0.03, 0.1, 0.3, 1.0]
def run(occ, rho):
    signs, names, W = L.unary(occ, L.rung_specs(4, occ)); _, _, W5 = L.unary(occ, L.rung_specs(5, occ))
    c = collections.Counter(o["s"] for o in occ); n = np.array([c[s] for s in signs], float)[:, None]
    S = W * (n / (1 + (n - 1) * rho)) + (W5 - W)
    return L.scores(signs, names, S)[0]
if __name__ == "__main__":
    kn, _ = B.build(("Knossos",)); fit = {r: run(kn, r) for r in GRID}; best = max(GRID, key=lambda r: (fit[r], -r)); out = dict(knossos_fit=fit, rho=best); print(out, flush=True)
    py, _ = B.build(("Pylos",)); docs = sorted({o["doc"] for o in py}); rng = random.Random(197); H = []
    for _ in range(20):
        h = set(rng.sample(docs, len(docs) // 2)); O = [o for o in py if o["doc"] in h]; H.append({k: run(O, r) for k, r in (("rho", best), ("sum", 0.0), ("mean", 1.0))})
    out["pylos_full"] = {k: run(py, r) for k, r in (("rho", best), ("sum", 0.0), ("mean", 1.0))}
    out["pylos_halves_mean"] = {k: round(float(np.mean([x[k] for x in H])), 3) for k in H[0]}
    out["pylos_halves_rho_ge_best_other"] = round(float(np.mean([x["rho"] >= max(x["sum"], x["mean"]) for x in H])), 2)
    for name, sites in (("Thebes", ("Thebes",)), ("Mycenae+Tiryns", ("Mycenae", "Tiryns"))):
        o2, _ = B.build(sites); out[name] = {k: run(o2, r) for k, r in (("rho", best), ("sum", 0.0), ("mean", 1.0))}
    print(json.dumps(out)); json.dump(out, open(B.ROOT + "/data/z200_tempered_join.json", "w"), indent=1)
