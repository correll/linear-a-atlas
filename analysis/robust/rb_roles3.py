"""Robustness for roles3 at 10,000 permutations: drop the ending feature; keep only features Linear B also has;
5 nearest neighbours instead of centroids; drop the persons known only through the Greek adaptation."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, sys
import numpy as np
src = open(ROOT + "/analysis/roles3.py").read()
exec(src[:src.index("acc = loo(Y)")])          # features M (standardised), labels Y, loo()
sys.path.insert(0, ROOT + "/analysis/robust"); from perm10k import log
rng = random.Random(5); M0 = M.copy(); NP = 10000
def test(fn, Y, n=NP):
    a = fn(Y); nl = np.empty(n)
    for i in range(n):
        y = Y[:]; rng.shuffle(y); nl[i] = fn(y)
    return a, float(nl.mean()), float(((nl >= a).sum() + 1) / (n + 1))
COLS = ["num", "log", "first", "last", "ones", "sites", "vot", "len", "ending"]
out = {}
M = M0[:, [i for i, c in enumerate(COLS) if c != "ending"]]; out["no ending"] = test(loo, Y)
M = M0[:, [i for i, c in enumerate(COLS) if c not in ("ending", "vot")]]; out["shared features"] = test(loo, Y)
M = M0
def knn(Y, k=5):
    """5 nearest neighbours; neighbours tied with the 5th are all counted (identical usage profiles are common),
    and a tied vote goes to the class with the nearer mean distance"""
    D = np.linalg.norm(M[:, None] - M[None], axis=2); np.fill_diagonal(D, np.inf)
    Ya = np.array(Y); hit = 0
    for i in range(len(Y)):
        r = np.sort(D[i])[k - 1]; nb = np.where(D[i] <= r + 1e-12)[0]
        c = collections.Counter(Ya[nb]); top = max(c.values())
        best = min((k2 for k2 in c if c[k2] == top), key=lambda k2: D[i][nb][Ya[nb] == k2].mean())
        hit += best == Y[i]
    return hit / len(Y)
out["knn5"] = test(knn, Y, 3000)
K2 = json.load(open(ROOT + "/data/knowledge.json"))
other = {f["s"][2:] for f in K2["facts"] if f["p"] in ("in_linear_b_as", "function") and f["s"].startswith("w:")}
keep = [i for i, (w, k) in enumerate(X) if not (k == "person" and w not in other)]
M = M0[keep]; out["no adaptation-only persons"] = test(loo, [Y[i] for i in keep])
for k, v in out.items(): print(k, [round(x, 4) for x in v])
log("roles3", "Without the -RE/-RU ending as a feature", 0.0005, round(out["no ending"][2], 5), NP, "analysis/robust/rb_roles3.py", f"accuracy {out['no ending'][0]:.3f}")
log("roles3", "Linear A with only features Linear B also has (no offering-object share, no ending)", 0.0005, round(out["shared features"][2], 5), NP, "analysis/robust/rb_roles3.py", f"accuracy {out['shared features'][0]:.3f}")
json.dump({k: dict(accuracy=v[0], shuffled=v[1], p=v[2]) for k, v in out.items()}, open(ROOT + "/data/roles3_robust.json", "w"), indent=1)
