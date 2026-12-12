"""Z206: counted tables from another archive smoothed toward uniform with alpha fitted on Knossos. Key: data/z206_key.json."""
import os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z201 as Z, z202 as Y
GRID = [1, 3, 10, 30, 100, 300]
def smoothed(C, a):
    T = {}
    for c, x in C.items():
        n = x["n"]; ns = x["cs"].sum()
        T[c] = dict(pm=(a / Y.NM + x["cm"]) / (a + n), ps=(a / Y.NS + x["cs"]) / (a + ns), q=min(.98, max(.02, (0.3 * a + x["nsex"]) / (a + n))), band=x["band"], n=n)
    return T
def ev(occ, T, names):
    s, S = Y.score(occ, T, names); return round(Z.logscore(s, names, S), 3), Y.tie_exact(s, names, S, k=50)
if __name__ == "__main__":
    names = sorted(B.PRES); Lo = Y.lore_tables(); kn, _ = B.build(("Knossos",)); py, _ = B.build(("Pylos",))
    fit = {str(a): ev(kn, smoothed(Y.counted(py), a), names) for a in GRID}; fit["lore"] = ev(kn, Lo, names)
    best = max(GRID, key=lambda a: (fit[str(a)][0], -a)); out = dict(knossos_fit=fit, alpha=best); print(out, flush=True)
    wins = 0
    for name, occ, tr in (("Pylos", py, kn), ("Thebes", B.build(("Thebes",))[0], kn + py), ("Mycenae+Tiryns", B.build(("Mycenae", "Tiryns"))[0], kn + py)):
        C = Y.counted(tr); r = dict(lore=ev(occ, Lo, names), alpha1=ev(occ, smoothed(C, 1), names), fitted=ev(occ, smoothed(C, best), names))
        r["all_alpha"] = {str(a): ev(occ, smoothed(C, a), names) for a in GRID}
        r["passes"] = bool(r["fitted"][0] >= r["lore"][0] - 0.3); wins += r["passes"]; out[name] = r; print(name, r, flush=True)
    out["verdict"] = "MATCH" if wins >= 2 else "FAILS"; out["wins"] = wins; print(out["verdict"], wins)
    json.dump(out, open(B.ROOT + "/data/z206_smoothed_counts.json", "w"), indent=1)
