"""Series cohesion for the Statistics page (added to data/company_matrix.json after analysis/company_matrix.py):
for each consonant series, the mean rank (0 = closest, 0.5 = chance) of same-consonant signs among each sign's
company-similarity matches, Linear A, and Linear B Knossos averaged over 5 text samples of Linear A's size.
Rebuilt 7 Dec 2026; the first version's code was not saved."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random, collections
import numpy as np, aegean
src = open(ROOT + "/analysis/sign_neighbors_controls.py").read()
exec(src.split("LA = words(")[0].split('"""', 2)[2])     # split, words, model, loo
def cohesion(W):
    signs, idx, S, cnt = model(W); known = [s for s in signs if split(s) and split(s)[0]]
    ser = collections.defaultdict(list)
    for s in known:
        sib = [t for t in known if t != s and split(t)[0] == split(s)[0]]
        if not sib: continue
        order = sorted((t for t in known if t != s), key=lambda t: -S[idx[s], idx[t]])
        ser[split(s)[0].rstrip("23")].append(np.mean([order.index(t) / (len(order) - 1) for t in sib]))
    return {k: float(np.mean(v)) for k, v in ser.items()}
LA = words("lineara"); KN = words("damos", "KN"); nw = sum(len(w) for w in LA)
a = cohesion(LA); runs = []
for i in range(5):
    rng = random.Random(i); K = KN[:]; rng.shuffle(K); sub = []; c = 0
    for w in K:
        if c >= nw: break
        sub.append(w); c += len(w)
    runs.append(cohesion(sub))
rows = []
for s in sorted(a):
    b = [r[s] for r in runs if s in r]
    rows.append(dict(series=s, linear_a=round(a[s], 2), linear_b=round(float(np.mean(b)), 2) if b else None))
print(rows)
P = ROOT + "/data/company_matrix.json"
D = json.load(open(P))
D["series_cohesion"] = dict(note="Mean rank (0 = closest, 0.5 = chance) of same-consonant signs among each sign's matches; Linear B averaged over 5 text samples of Linear A size.", rows=rows)
json.dump(D, open(P, "w"), ensure_ascii=False)
