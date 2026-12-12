"""Z203: Z202 with kappa (the lore's weight in uses) fitted on Knossos by log score. Key: data/z203_key.json."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L, z201 as Z, z202 as Y
GRID = [1, 3, 10, 30, 100, 300, 1000, 10000]
def run(occ, train, names, Lo, kappa):
    C = Y.counted(train)
    T = Lo if kappa == "lore" else Y.data_tables(C) if kappa == "data" else merged(Lo, C, kappa)
    s, S = Y.score(occ, T, names); return dict(logscore=round(Z.logscore(s, names, S), 3), exact=Y.tie_exact(s, names, S))
def merged(Lo, C, k):
    Y.KAPPA = float(k); return Y.merged_tables(Lo, C)
if __name__ == "__main__":
    names = sorted(B.PRES); Lo = Y.lore_tables()
    kn, _ = B.build(("Knossos",)); py, _ = B.build(("Pylos",))
    fit = {str(k): run(kn, py, names, Lo, k) for k in GRID + ["lore", "data"]}
    best = max(GRID, key=lambda k: (fit[str(k)]["logscore"], -k))
    if fit["lore"]["logscore"] > fit[str(best)]["logscore"]: best = "lore"
    out = dict(knossos_fit=fit, kappa=best); print(out, flush=True)
    tests = {"Pylos": (py, kn), "Thebes": (B.build(("Thebes",))[0], kn + py), "Mycenae+Tiryns": (B.build(("Mycenae", "Tiryns"))[0], kn + py)}
    wins = 0
    for name, (occ, tr) in tests.items():
        r = {str(k): run(occ, tr, names, Lo, k) for k in [best, 10, "lore", "data"]}
        ok = r[str(best)]["logscore"] >= max(r["lore"]["logscore"], r["data"]["logscore"]) and r[str(best)]["logscore"] >= r["10"]["logscore"]
        r["passes"] = bool(ok); wins += ok; out[name] = r; print(name, r, flush=True)
    out["verdict"] = "CARRIES" if wins >= 2 else "FAILS"; out["wins"] = wins; print(out["verdict"], wins)
    json.dump(out, open(B.ROOT + "/data/z203_kappa_fit.json", "w"), indent=1)
