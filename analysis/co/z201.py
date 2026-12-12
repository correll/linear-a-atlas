"""Z201: Z200 with the literature's fitting criterion. rho is chosen on Knossos by the LOG SCORE: for each good whose
sign is present, log softmax over signs of the good's column of S (the probability the model gives the true sign),
summed over goods; finer grid; ties -> smaller rho. Tested unchanged as Z200 (exact, Pylos full + halves, Thebes,
Mycenae+Tiryns) and also by log score on each test archive."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L
GRID = [0.0, 0.001, 0.003, 0.01, 0.02, 0.03, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0]
def matrix(occ, rho):
    signs, names, W = L.unary(occ, L.rung_specs(4, occ)); _, _, W5 = L.unary(occ, L.rung_specs(5, occ))
    c = collections.Counter(o["s"] for o in occ); n = np.array([c[s] for s in signs], float)[:, None]
    return signs, names, W * (n / (1 + (n - 1) * rho)) + (W5 - W)
def logscore(signs, names, S):
    tot = 0.0; k = 0
    for j, g in enumerate(names):
        idx = [i for i, s in enumerate(signs) if B.gold_of(s) == g]
        if not idx: continue
        col = S[:, j] - S[:, j].max(); lp = col - np.log(np.exp(col).sum()); tot += float(np.logaddexp.reduce(lp[idx])); k += 1
    return tot / max(k, 1)
def both(occ, rho):
    s, n, S = matrix(occ, rho); return L.scores(s, n, S)[0], round(logscore(s, n, S), 3)
if __name__ == "__main__":
    kn, _ = B.build(("Knossos",)); fit = {r: both(kn, r) for r in GRID}; best = max(GRID, key=lambda r: (fit[r][1], -r)); out = dict(knossos_fit={str(r): v for r, v in fit.items()}, rho=best); print(out, flush=True)
    py, _ = B.build(("Pylos",)); docs = sorted({o["doc"] for o in py}); rng = random.Random(197); H = []
    for _ in range(20):
        h = set(rng.sample(docs, len(docs) // 2)); O = [o for o in py if o["doc"] in h]; H.append({k: both(O, r)[0] for k, r in (("rho", best), ("sum", 0.0), ("mean", 1.0))})
    out["pylos_full"] = {k: both(py, r) for k, r in (("rho", best), ("sum", 0.0), ("mean", 1.0))}
    out["pylos_halves_mean_exact"] = {k: round(float(np.mean([x[k] for x in H])), 3) for k in H[0]}
    for name, sites in (("Thebes", ("Thebes",)), ("Mycenae+Tiryns", ("Mycenae", "Tiryns"))):
        o2, _ = B.build(sites); out[name] = {k: both(o2, r) for k, r in (("rho", best), ("sum", 0.0), ("mean", 1.0))}
    print(json.dumps(out)); json.dump(out, open(B.ROOT + "/data/z201_tempered_logscore.json", "w"), indent=1)
