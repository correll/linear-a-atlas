"""Z353 (key data/z353_key.json): the smooth usage rate of Z326 against the table of four ranges, on the cases of Z352 (known
words as uncertain as Linear A's). Writes data/z353_result.json. Part B (whole ledger) is co/z353b.py, run only after a pass."""
import os, sys, json, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path[:0] = [ROOT + "/analysis", ROOT + "/analysis/co"]; assert not os.environ.get("CLEANKNOWN")
s = open(ROOT + "/analysis/co/z352_usage.py").read()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
sub("[w])[0]; a.append((", "[w])[0]; WA.append(w); a.append(("); sub("    for w, v in V: b.append((", "    for w, v in V: WB.append(w); b.append(("); s = s[:s.index("if not DRY and not CLEAN: json.dump")]
U = {"__name__": "u", "WA": [], "WB": []}; exec(compile(s, "z352_usage", "exec"), U); assert not U["DRY"] and U["out"] == json.load(open(ROOT + "/data/z352_usage.json"))["bins"], "cases must be those of Z352"
z = open(ROOT + "/analysis/co/z326.py").read(); z = z[z.index("def fit("):z.index("def cases(")]; Z = {"np": np, "KC": U["KC"]}; exec(z, Z); fit, smooth, rng_of, BINS = Z["fit"], Z["smooth"], Z["rng_of"], U["KC"].BINS
R = [(w, t, c, 1.0) for w, (t, c) in zip(U["WA"], U["a"])] + [(w, t, c, U["weight"]) for w, (t, c) in zip(U["WB"], U["b"])]
W = [r[0] for r in R]; x, y, w = (np.array([r[k] for r in R], float) for k in (1, 2, 3)); b = np.array([rng_of(v) for v in x]); words = sorted(set(W)); random.Random(326).shuffle(words); fold = {v: i % 10 for i, v in enumerate(words)}; f = np.array([fold[v] for v in W]); ps, pt = np.zeros(len(R)), np.zeros(len(R))
for k in range(10):
    tr, te = f != k, f == k; ps[te] = smooth(fit(x[tr], y[tr], w[tr]), x[te])
    for i in range(4): q = tr & (b == i); pt[te & (b == i)] = (w[q] * y[q]).sum() / w[q].sum()
l = lambda p: -(y * np.log(p) + (1 - y) * np.log(1 - p)); ll = lambda p: float((w * l(p)).sum() / w.sum()); br = lambda p: float((w * (y - p) ** 2).sum() / w.sum()); at = {v: i for i, v in enumerate(words)}; wi = np.array([at[v] for v in W]); D, N = np.bincount(wi, w * (l(ps) - l(pt))), np.bincount(wi, w); g = np.random.default_rng(1); bs = [(lambda j: D[j].sum() / N[j].sum())(g.integers(0, len(words), len(words))) for _ in range(10000)]
t = fit(x, y, w); P = smooth(t, x); rg = {}
for i, (lo, hi) in enumerate(BINS):
    q = b == i; rg[f"{lo:.1f}-{min(hi, 1):.1f}"] = dict(cases=int(q.sum()), words=len({v for v, o in zip(W, q) if o}), right=round(float((w[q] * y[q]).sum() / w[q].sum()), 3), stated=round(float((w[q] * P[q]).sum() / w[q].sum()), 3))
c1, c2 = ll(ps) <= ll(pt), all(abs(v["right"] - v["stated"]) <= .05 for v in rg.values())
out = dict(test="Z353", cases=len(R), words=len(words), a=round(float(t[0]), 4), b=round(float(t[1]), 4), log_loss=dict(smooth=round(ll(ps), 4), table=round(ll(pt), 4), difference_ci95_over_words=[round(float(np.quantile(bs, q)), 4) for q in (.025, .975)]), brier=dict(smooth=round(br(ps), 4), table=round(br(pt), 4)), ranges=rg,
           rate_at={f"{v:.2f}": round(float(smooth(t, v)), 3) for v in (.3, .4, .5, .6, .69, .7, .71, .8, .9, 1)}, log_loss_no_higher=bool(c1), ranges_within_005=bool(c2), gate="PASSES" if c1 and c2 else "FAILS")
json.dump(out, open(ROOT + "/data/z353_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
