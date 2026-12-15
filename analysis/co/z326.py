"""Z326 (key data/z326_key.json): a usage rate that rises smoothly with the vote share against the table of four ranges.
Argument 'A' (gate; writes data/z326_result.json) or 'B' (pair calibration and transfer with the smooth rate; needs A;
writes data/z326b_result.json)."""
import os, sys, json, random, collections, math
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; G = {"__name__": "x"}; SRC = open(ROOT + "/analysis/co/z325.py").read(); CUT = SRC.index('if sys.argv[1] == "A":')
exec(compile(SRC[:CUT], "z325", "exec"), G); KC, K4, votes, loo, M = G["KC"], G["K4"], G["votes"], G["loo"], G["M"]
def fit(x, y, w):
    """weighted logistic regression of right on the share; returns a, b"""
    X = np.stack([np.ones_like(x), x], 1); t = np.zeros(2)
    for _ in range(50):
        p = 1 / (1 + np.exp(-X @ t)); d = np.linalg.solve((X * (w * p * (1 - p))[:, None]).T @ X, X.T @ (w * (y - p))); t += d
        if abs(d).max() < 1e-10: break
    return t
smooth = lambda t, x: 1 / (1 + np.exp(-(t[0] + t[1] * np.asarray(x, float))))
rng_of = lambda s: next(i for i, (lo, hi) in enumerate(KC.BINS) if lo <= s < hi)
def cases():
    Fb, Yb, Wb = KC.lb_data(); _, Yla, _ = KC.la_data(); mix = collections.Counter(Yla)
    KC.K4 = K4 + ["title", "goods", "qualifier"]; Fx, Yx, Wx = KC.lb_data(); KC.K4 = K4; KX = dict(zip(Wx, Yx)); X = [w for w in sorted(Wx) if w not in set(Wb)]; FX = np.array([Fx[Wx.index(w)] for w in X])
    by = collections.defaultdict(list)
    for i, k in enumerate(Yb): by[k].append(i)
    wt = 42 / len(Wb); rng = np.random.default_rng(325); R = []
    for s in range(30):
        r = random.Random(100 + s); idx = [i for k, m in mix.items() for i in r.sample(by[k], min(m, len(by[k])))]; ys = [Yb[i] for i in idx]
        R += [(Wb[i], t, ok, 1.0) for i, (t, ok, _) in zip(idx, loo(Fb[idx], ys, M, rng))]; mu, sd = Fb[idx].mean(0), Fb[idx].std(0) + 1e-9
        for w, v in zip(X, votes((Fb[idx] - mu) / sd, np.array([K4.index(k) for k in ys]), (FX - mu) / sd, M, rng)): R.append((w, float(v.max()), int(KX[w] == "title" and K4[int(v.argmax())] == "person"), wt))
    return R
if sys.argv[1] == "A":
    R = cases(); W = [r[0] for r in R]; x, y, w = (np.array([r[k] for r in R], float) for k in (1, 2, 3)); b = np.array([rng_of(s) for s in x]); words = sorted(set(W)); random.Random(326).shuffle(words); fold = {v: i % 10 for i, v in enumerate(words)}; f = np.array([fold[v] for v in W])
    ps, pt = np.zeros(len(R)), np.zeros(len(R))
    for k in range(10):
        tr, te = f != k, f == k; ps[te] = smooth(fit(x[tr], y[tr], w[tr]), x[te])
        for i in range(4): q = tr & (b == i); pt[te & (b == i)] = (w[q] * y[q]).sum() / w[q].sum()
    ll = lambda p: float(-(w * (y * np.log(p) + (1 - y) * np.log(1 - p))).sum() / w.sum()); br = lambda p: float((w * (y - p) ** 2).sum() / w.sum())
    per = {v: None for v in words}; D = w * (-(y * np.log(ps) + (1 - y) * np.log(1 - ps)) + (y * np.log(pt) + (1 - y) * np.log(1 - pt))); wi = np.array([words.index(v) for v in W]); Dw, Ww = np.bincount(wi, D), np.bincount(wi, w); g = np.random.default_rng(1); bs = [(lambda j: Dw[j].sum() / Ww[j].sum())(g.integers(0, len(words), len(words))) for _ in range(5000)]
    t = fit(x, y, w); P = smooth(t, x); rg = {}
    for i, (lo, hi) in enumerate(KC.BINS):
        q = b == i; rg[f"{lo:.1f}-{min(hi, 1):.1f}"] = dict(cases=int(q.sum()), right=round(float((w[q] * y[q]).sum() / w[q].sum()), 3), stated=round(float((w[q] * P[q]).sum() / w[q].sum()), 3))
    Z5 = json.load(open(ROOT + "/data/z325_result.json"))["bins"]; assert all(abs(rg[k]["right"] - Z5[k]["incl"]) < .002 for k in Z5), "cases must be those of Z325"
    c1, c2 = ll(ps) <= ll(pt), all(abs(v["right"] - v["stated"]) <= .05 for v in rg.values())
    out = dict(test="Z326 A", cases=len(R), words=len(words), a=round(float(t[0]), 4), b=round(float(t[1]), 4), log_loss=dict(smooth=round(ll(ps), 4), table=round(ll(pt), 4), difference_ci95_over_words=[round(float(np.quantile(bs, q)), 4) for q in (.025, .975)]), brier=dict(smooth=round(br(ps), 4), table=round(br(pt), 4)),
               ranges=rg, rate_at={f"{s:.2f}": round(float(smooth(t, s)), 3) for s in (.3, .4, .5, .6, .69, .7, .71, .8, .9, 1)}, log_loss_no_higher=bool(c1), ranges_within_005=bool(c2), replaces_table=bool(c1 and c2))
    json.dump(out, open(ROOT + "/data/z326_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
else:
    A = json.load(open(ROOT + "/data/z326_result.json")); T = (A["a"], A["b"]); RAW = []; s = SRC[CUT:]
    def sub(a, b):
        global s; assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
    sub('"Z325 B"', '"Z326 B"'); sub('"/data/z325b_result.json"', '"/data/z326b_result.json"')
    sub("    KC.loo_ensemble = loo; exec(", '''    sub('_u = J("unit_lists_step25_handkey")', 'calp = SMOOTH\\n_u = J("unit_lists_step25_handkey")'); sub("rows += [(binof(a), b)", "rows += [(a, b)"); sub("rows.append((binof(float(v.max())), ", "rows.append((float(v.max()), ")
    sub("cases[site] = rows; bins = {}", "RAW.append((site, rows)); rows = [(binof(x), c) for x, c in rows]; cases[site] = rows; bins = {}")
    KC.loo_ensemble = loo; exec(''')
    sub('"VOTES": votes}', '"VOTES": votes, "SMOOTH": SMOOTH, "RAW": RAW}')
    G.update(SMOOTH=lambda v: float(smooth(T, v)), RAW=RAW); exec(compile(s, "z325B", "exec"), G)
    o = json.load(open(ROOT + "/data/z326b_result.json")); assert [r[0] for r in RAW] == ["KN", "PY", "KN", "PY"]
    for k, (kn, py) in (("linear_a_mix", RAW[:2]), ("same_mix", RAW[2:])):
        C = {"KN": np.array(kn[1], float), "PY": np.array(py[1], float)}; tr = {}
        for a, b in (("KN", "PY"), ("PY", "KN")):
            st = smooth(fit(C[a][:, 0], C[a][:, 1], np.ones(len(C[a]))), C[b][:, 0]); tr[f"{a}->{b}"] = dict(cases=len(C[b]), stated=round(float(st.mean()), 3), observed=round(float(C[b][:, 1].mean()), 3), gap=round(abs(float(st.mean() - C[b][:, 1].mean())), 3))
        m = max(v["gap"] for v in tr.values()); o[k]["transfer_smooth"] = tr; o[k]["verdict_smooth"] = "TRANSFERS" if m <= .10 else "FAILS" if m > .20 else "PARTLY"; print(k, o[k]["verdict_smooth"], tr)
    json.dump(o, open(ROOT + "/data/z326b_result.json", "w"), indent=1)
