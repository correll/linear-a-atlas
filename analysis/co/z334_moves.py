"""Description added after Z334 (no test): which clue changed for the words that move elsewhere and on the added document, stored
rates. Writes only data/z334_moves.json."""
import os, sys, json, math, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; s = open(ROOT + "/analysis/co/z334.py").read(); a = "            for arm in rec: rec[arm].append((s, d, w, w in WD[d], state(w, B.get(w), arm), state(w, e, arm)))"
assert s.count(a) == 1; s = s.replace(a, "            x, y = state(w, B.get(w), 'stored'), state(w, e, 'stored'); p, q = set((B.get(w) or (0, []))[1]), set(e[1]); rec['stored'].append((s, d, w, w in WD[d], x, y, tuple(sorted({c[0] for c in p ^ q}))))")
sys.argv = ["z334"]; G = {"__name__": "x"}; exec(compile(s[:s.index("g = np.random.default_rng(334)")], "z334", "exec"), G); out = {}
for place, on in (("on the added document", True), ("elsewhere", False)):
    Y = [x for x in G["rec"]["stored"] if x[3] == on and (x[4][0] != x[5][0] or x[4][1] != x[5][1]) and (max(abs(math.exp(x[5][i]) - math.exp(x[4][i])) for i in (0, 1)) >= .005 or (x[4][2], round(x[4][3], 2)) != (x[5][2], round(x[5][3], 2)))]; c = {}   # a move as Z334 counts it
    for nm, f in (("usage vote only", lambda t: t == ("usage",)), ("a clue of the lists or counts", lambda t: t != ("usage",))):
        Z = [x for x in Y if f(x[6])]; new = [x for x in Z if x[4][3] < .8 <= x[5][3]]; c[nm] = dict(moves=len(Z), mean_change_five=round(float(np.mean([x[5][0] - x[4][0] for x in Z])), 3) if Z else None, newly_at_80=len(new), right=round(float(np.mean([x[5][4] for x in new])), 3) if new else None)
    out[place] = dict(moves=len(Y), **c)
R = json.load(open(ROOT + "/data/z334_result.json"))["arms"]["stored"]; assert all(R[k]["moves"] == out[k]["moves"] for k in out); json.dump(out, open(ROOT + "/data/z334_moves.json", "w"), indent=1); print(json.dumps(out, indent=1))
