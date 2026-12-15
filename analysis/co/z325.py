"""Z325 (key data/z325_key.json): usage-clue rates, pair calibration and transfer with as many refits per case as the ledger's
vote needs (20,000 instead of 100). Argument 'A' (check and rates) or 'B' (Z322 repeated with those rates; needs A).
Writes data/z325_result.json (A) and data/z325b_result.json (B)."""
import os, sys, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; os.environ["NOLEN"] = "1"; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import kind_calibration as KC
M = 20000; K4 = list(KC.K4)
def votes(Z, y, T, B, rng):
    """share of B refits (bootstrap of the rows of Z, random 70% of the features, at least three) that give each class to each row of T"""
    n, f = Z.shape; C = rng.multinomial(n, np.full(n, 1 / n), size=B).astype(float); cols = rng.random((B, f)) < 0.7
    for b in np.where(cols.sum(1) < 3)[0]: cols[b, rng.choice(f, 3, replace=False)] = True
    D = np.full((B, len(T), 4), np.inf)
    for c in range(4):
        q = np.where(y == c)[0]
        if not len(q): continue
        s = C[:, q].sum(1); ok = s > 0; m = C[ok][:, q] @ Z[q] / s[ok, None]
        D[ok, :, c] = np.sqrt((((T[None] - m[:, None]) ** 2) * cols[ok][:, None]).sum(2))
    best = D.argmin(2); return np.stack([(best == c).mean(0) for c in range(4)], 1)
def loo(F, Y, B, rng):
    Z = (F - F.mean(0)) / (F.std(0) + 1e-9); y = np.array([K4.index(k) for k in Y]); out = []
    for i in range(len(Y)):
        tr = np.arange(len(Y)) != i; s = votes(Z[tr], y[tr], Z[i:i + 1], B, rng)[0]; out.append((float(s.max()), int(s.argmax() == y[i]), float(s[y[i]])))
    return out
def rates(B):
    Fb, Yb, Wb = KC.lb_data(); _, Yla, _ = KC.la_data(); mix = collections.Counter(Yla)
    KC.K4 = K4 + ["title", "goods", "qualifier"]; Fx, Yx, Wx = KC.lb_data(); KC.K4 = K4; KX = dict(zip(Wx, Yx)); X = [w for w in sorted(Wx) if w not in set(Wb)]; FX = np.array([Fx[Wx.index(w)] for w in X])
    by = collections.defaultdict(list)
    for i, k in enumerate(Yb): by[k].append(i)
    weight = 42 / len(Wb); rng = np.random.default_rng(325); a = []; b = []
    for s in range(30):
        r = random.Random(100 + s); idx = [i for k, m in mix.items() for i in r.sample(by[k], min(m, len(by[k])))]; ys = [Yb[i] for i in idx]
        a += [(t, ok) for t, ok, _ in loo(Fb[idx], ys, B, rng)]; mu, sd = Fb[idx].mean(0), Fb[idx].std(0) + 1e-9
        for w, v in zip(X, votes((Fb[idx] - mu) / sd, np.array([K4.index(k) for k in ys]), (FX - mu) / sd, B, rng)): b.append((float(v.max()), int(KX[w] == "title" and K4[int(v.argmax())] == "person")))
    out = {}
    for lo, hi in KC.BINS:
        p = [c for t, c in a if lo <= t < hi]; q = [c for t, c in b if lo <= t < hi]
        out[f"{lo:.1f}-{min(hi, 1):.1f}"] = dict(four_class_cases=len(p), four_class_right=round(sum(p) / len(p), 3), added_cases=len(q), added_right=sum(q), incl=round((sum(p) + weight * sum(q)) / (len(p) + weight * len(q)), 3))
    return out
if sys.argv[1] == "A":
    Z = json.load(open(ROOT + "/data/z321_result.json"))["bins"]; chk = rates(100); gap = {b: round(chk[b]["incl"] - Z[b]["incl"], 3) for b in Z}; ok = max(abs(v) for v in gap.values()) <= .04; print("check", gap, ok, flush=True)
    out = dict(test="Z325 A", refits=M, check_100_refits=dict(gap_to_z321=gap, passes=ok, bins=chk), bins=rates(M)); json.dump(out, open(ROOT + "/data/z325_result.json", "w"), indent=1); print(json.dumps(out["bins"], indent=1))
else:
    s = open(ROOT + "/analysis/co/z322.py").read()
    def sub(a, b):
        global s; assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
    sub('UX = J("z321_result")["bins"]', 'UX = J("z325_result")["bins"]')
    i, j = s.index("    for a in range(n):\n        tr = np.array"), s.index("    xs = sorted(random.Random(500 + s)")
    s = s[:i] + "    for a, (t, k, ok) in enumerate(LOOK(Fb[idx], [Yb[i] for i in idx], M, rng)): use[Wb[idx[a]]] = (k, t)\n" + s[j:]
    sub("/ (Fb[idx].std(0) + 1e-9), 100, xrng)", "/ (Fb[idx].std(0) + 1e-9), M, xrng)"); sub("KC.loo_ensemble(F[idx], ys, 100, rng)", "KC.loo_ensemble(F[idx], ys, M, rng)"); sub("(F[ch] - mu) / sg, 100, xr)", "(F[ch] - mu) / sg, M, xr)")
    i, j = s.index("def classify("), s.index("by = collections.defaultdict(list)\n"); s = s[:i] + "classify = lambda Zs, y, ZX, B, rng: VOTES(Zs, y, ZX, B, rng)\n" + s[j:]
    sub('dict(test="Z322"', 'dict(test="Z325 B", refits=M'); sub("/data/z322_result.json", "/data/z325b_result.json")
    def look(F, Y, B, rng):
        Z = (F - F.mean(0)) / (F.std(0) + 1e-9); y = np.array([K4.index(k) for k in Y])
        for i in range(len(Y)):
            tr = np.arange(len(Y)) != i; v = votes(Z[tr], y[tr], Z[i:i + 1], B, rng)[0]; yield float(v.max()), K4[int(v.argmax())], None
    KC.loo_ensemble = loo; exec(compile(s, "z322_matched", "exec"), {"__name__": "x", "M": M, "LOOK": look, "VOTES": votes})
