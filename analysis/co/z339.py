"""Z339 (key data/z339_key.json): (a) hands shuffled over the Haghia Triada tablets that record goods; (b) findspots
shuffled among a site's tablets, full sets, document-kind rule without religious words. Writes data/z339_result.json.
The agreement is the expectation over the random choice of one goods class per tablet, as a ratio of means.
Runs only in a scratch copy (ATLAS_ROOT); copy the result file from there. Ties between kinds go to the first in the alphabet."""
import os, sys, json, collections, contextlib, io
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; assert not os.path.exists(ROOT + "/.git"), "scratch copy only: the imported scripts write their own data files"
os.environ["NORELIG"] = "1"; sys.path.insert(0, ROOT + "/analysis/co"); sys.path.insert(0, ROOT + "/analysis/net"); N = 10000; rng = np.random.default_rng(339)
s = open(ROOT + "/analysis/net/specialisation.py").read(); s = s[:s.index("res = {}\nfor la, T in LA.items()")]; g = {"__name__": "x", "__file__": ROOT + "/analysis/net/specialisation.py"}
with contextlib.redirect_stdout(io.StringIO()): exec(compile(s, "specialisation", "exec"), g)
T = [t for t in g["LA"]["HT"] if t[2]]; C = sorted({c for t in T for c in t[2]}); P = np.array([[(c in t[2]) / len(t[2]) for c in C] for t in T]); M = P @ P.T; iu = np.triu_indices(len(T), 1); M = M[iu]
def kappa(h): q = (h[:, None] == h[None])[iu]; d = M[~q].mean(); return (M[q].mean() - d) / (1 - d)
h = np.array([t[0] for t in T]); k0 = kappa(h)
print("tablets", len(T), "hands", len(set(h)), "kappa", round(k0, 4))
s = open(ROOT + "/analysis/co/findspot_gate_lb.py").read(); FG = {"__name__": "x"}; exec(compile(s[:s.index("def evaluate(rows)")], "findspot_gate_lb", "exec"), FG)
rows = collections.defaultdict(list)
for site, r, sg, t in FG["rows"]: rows[site].append((r, sg, t))
def gain(room, sg, t, nr, ns, nt, minf):
    A = np.zeros((ns, nt)); np.add.at(A, (sg, t), 1); B = np.zeros((nr, ns, nt)); np.add.at(B, (room, sg, t), 1); i = np.arange(len(t))
    a = A[sg].copy(); a[i, t] -= 1; b = B[room, sg].copy(); b[i, t] -= 1; base = a.argmax(1); return ((np.where(b.sum(1) >= minf, b.argmax(1), base) == t).mean() - (base == t).mean())
if __name__ == "__main__" and "dry" not in sys.argv:
    z = np.array([kappa(rng.permutation(h)) for _ in range(N)]); out = dict(test="Z339", draws=N, ht=dict(tablets=len(T), hands=len(set(h)), kappa=round(float(k0), 4), p=round(float((1 + (z >= k0).sum()) / (1 + N)), 4), shuffled_mean=round(float(z.mean()), 4), shuffled_p95=round(float(np.percentile(z, 95)), 4)), findspot={})
    for site, R in rows.items():
        ix = [{x: i for i, x in enumerate(sorted({r[k] for r in R}))} for k in range(3)]; a, b, c = (np.array([ix[k][r[k]] for r in R]) for k in range(3)); n = [len(x) for x in ix]; mf = FG["MINF"]
        g0 = gain(a, b, c, *n, mf); z = np.array([gain(rng.permutation(a), b, c, *n, mf) for _ in range(N)])
        out["findspot"][site] = dict(tablets=len(R), gain=round(float(g0), 4), reach=int((z >= g0).sum()), p=round(float((1 + (z >= g0).sum()) / (1 + N)), 5), shuffled_max=round(float(z.max()), 4))
    json.dump(out, open(ROOT + "/data/z339_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
