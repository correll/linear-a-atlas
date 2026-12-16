"""Z353 part B (key data/z353_key.json), run only after the gate of co/z353.py passes: the whole ledger on Linear B (the 200 cuts of
Z331, uncertain known words, stored rates) with the smooth usage rate against the table of four ranges. Adds 'part_B' to
data/z353_result.json."""
import os, sys, json, math, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; A = json.load(open(ROOT + "/data/z353_result.json")); assert A["gate"] == "PASSES", "the gate failed: the table stays"
os.environ["USAGETABLE"] = "1"; s1 = open(ROOT + "/analysis/co/z331.py").read(); sys.argv = ["z331"]; a = "BIN(us[w][1]) if UR.TABLE else float(us[w][1])"; assert s1.count(a) == 1; s1 = s1.replace(a, "us[w][1]")
G = {"__name__": "x"}; exec(compile(s1[:s1.index("def run(arm")], "z331", "exec"), G); cases, T5, NAME, cls, STO, mk, ledger, BIN = (G[k] for k in ("cases", "T5", "NAME", "cls", "STO", "mk", "ledger", "BIN"))
rate = lambda s: 1 / (1 + math.exp(-(A["a"] + A["b"] * s))); memo = {}
def state(w, nn, C, smooth):
    k_ = (w, nn, tuple(C), smooth)
    if k_ not in memo:
        C2 = [(f, k, (y if smooth else BIN(y)) if f == "usage" else y) for f, k, y in C]; q = dict(STO)
        if smooth: q.update({("usage", y): rate(y) for f, _k, y in C2 if f == "usage"})
        L, F = ledger(mk(w, C2, q), collections.Counter({w: nn})); x = L[w]; p, c = F[w]; t = T5[w]; memo[k_] = (-math.log(p[t]) - math.log(c[cls(t)]), x["label_p"], x["label"] == t or (x["label"] == "name" and t in NAME))
    return memo[k_]
CC = [c for c in cases if c[3]]; W = [c[1] for c in CC]; U = [i for i, c in enumerate(CC) if any(x[0] == "usage" for x in c[3])]; V = {m: [state(c[1], c[2], c[3], m) for c in CC] for m in (False, True)}; g = np.random.default_rng(353)
def boot(v, w):
    Q = sorted(set(w)); at = {x: i for i, x in enumerate(Q)}; ix = np.array([at[x] for x in w]); S, N = np.bincount(ix, v), np.bincount(ix); return [round(float(np.quantile([(lambda j: S[j].sum() / N[j].sum())(g.integers(0, len(Q), len(Q))) for _ in range(10000)], q)), 4) for q in (.025, .975)]
def hi(m): h = [(v, w) for v, w in zip(V[m], W) if v[1] >= .8]; return dict(cases=len(h), words=len({w for _v, w in h}), stated=round(float(np.mean([v[1] for v, _w in h])), 3), right=round(float(np.mean([v[2] for v, _w in h])), 3), ci95=boot(np.array([float(v[2]) for v, _w in h]), [w for _v, w in h]))
old = json.load(open(ROOT + "/data/z331_result.json"))["arms"]["stored"]["at_80"]; new = hi(False); assert (new["cases"], new["words"], new["right"]) == (old["cases"], old["words"], old["right"]), "the table arm must be the stored arm of Z331"
d = np.array([V[True][i][0] - V[False][i][0] for i in U]); w = [W[i] for i in U]; ci = boot(d, w)
A["part_B"] = dict(cases=len(U), words=len(set(w)), log_loss_table=round(float(np.mean([V[False][i][0] for i in U])), 4), log_loss_smooth=round(float(np.mean([V[True][i][0] for i in U])), 4), smooth_minus_table=round(float(d.mean()), 4), ci95=ci, at_80=dict(table=new, smooth=hi(True)), verdict="REJECTED" if ci[0] > 0 else "ADOPTED")
json.dump(A, open(ROOT + "/data/z353_result.json", "w"), indent=1); print(json.dumps(A["part_B"], indent=1))
