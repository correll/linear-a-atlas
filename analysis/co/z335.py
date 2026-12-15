"""Z335 (key data/z335_key.json): the paper's own gate inside the whole ledger. On fresh cuts of Linear B (made as in Z331, other
seeds) the ledger is computed with and without each clue; log loss on the hidden key words that carry the clue. Argument
'dry' prints only counts; otherwise writes data/z335_result.json. Reads the repository (ATLAS_ROOT)."""
import os, sys, json, math, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv[1:]; s1 = open(ROOT + "/analysis/co/z331.py").read(); sys.argv = ["z331"] + (["dry"] if DRY else [])
for a, b in (("random.Random(3310 + s)", "random.Random(335000 + s)"), ("random.Random(331).sample(sorted(GOLD)", "random.Random(335).sample(sorted(GOLD)")): assert s1.count(a) == 1, a; s1 = s1.replace(a, b)
G = {"__name__": "x"}; exec(compile(s1[:s1.index("def run(arm")], "z331", "exec"), G); cases, T5, NAME, cls, STO, mk, ledger, GOLD, RT, half = (G[k] for k in ("cases", "T5", "NAME", "cls", "STO", "mk", "ledger", "GOLD", "RT", "half"))
FACT = ["usage", "list", "unit list", "entry slot", "people count"]; memo = {}
def state(w, nn, C, arm, drop=None):
    """sum of the five-class and the pooled-class log loss; label; stated; right. Rates keep the cell of the full set of clues."""
    k_ = (w, min(nn, 3), tuple(C), arm, drop)
    if k_ in memo: return memo[k_]
    if arm == "stored": C2, q, const = C, STO, {}
    else:
        q = RT[half[w]]; un = any(f == "unit list" for f, _k, _y in C); C2 = [(f, k, key + (" | in" if un else " | out")) if f == "list" else (f, k, key) for f, k, key in C]
        const = dict(SE=dict(coarse_rates=dict(list={k[1]: v for k, v in q.items() if k[0] == "class list"}, unit_list=q.get(("class unit list", "with list"), .5))), SL={}, _XO={}, _XE={"unit list, no list vote | person, title or place": dict(share=q.get(("class unit list", "alone"), .5))}, _XC={"unit only": 1}, _PCRATE=round(q.get(("people count", ""), .5), 3))
    R = [r for r in mk(w, C2, q) if r["factor"] != drop]
    if not R: v = (-math.log(.2) - math.log(.25), None, 0.0, False)
    else: L, F = ledger(R, G["collections"].Counter({w: nn}), **const); x = L[w]; p, c = F[w]; t = T5[w]; v = (-math.log(p[t]) - math.log(c[cls(t)]), x["label"], x["label_p"], x["label"] == t or (x["label"] == "name" and t in NAME))
    memo[k_] = v; return v
CC = [c for c in cases if c[3]]; cnt = {f: (sum(any(x[0] == f for x in c[3]) for c in CC), len({c[1] for c in CC if any(x[0] == f for x in c[3])})) for f in FACT}; print("cases and words with each clue", cnt)
if DRY: [state(c[1], c[2], c[3], a, f) for c in CC for a in ("stored", "cross-fitted") for f in (None, *FACT)]; print("dry run complete, nothing written"); sys.exit()
g = np.random.default_rng(335)
def boot(v, w):
    W = sorted(set(w)); ix = np.array([W.index(x) for x in w]); S, N = np.bincount(ix, v), np.bincount(ix); return [round(float(np.quantile([(lambda j: S[j].sum() / N[j].sum())(g.integers(0, len(W), len(W))) for _ in range(10000)], q)), 3) for q in (.025, .975)]
def at80(V, W):
    h = [(v, w) for v, w in zip(V, W) if v[2] >= .8]; return dict(cases=len(h), words=len({w for _v, w in h}), stated=round(float(np.mean([v[2] for v, _w in h])), 3), right=round(float(np.mean([v[3] for v, _w in h])), 3), ci95=boot(np.array([float(v[3]) for v, _w in h]), [w for _v, w in h]))
res = {}; whole = {}
for arm in ("stored", "cross-fitted"):
    full = [state(c[1], c[2], c[3], arm) for c in CC]; W = [c[1] for c in CC]; whole[arm] = {"all clues": at80(full, W)}
    for f in FACT:
        out = [state(c[1], c[2], c[3], arm, f) for c in CC]; whole[arm]["without " + f] = at80(out, W)
        for name, sel in (("all words with the clue", lambda c: True), ("words with another clue too", lambda c: len(c[3]) > 1)):
            ix = [i for i, c in enumerate(CC) if any(x[0] == f for x in c[3]) and sel(c)]
            if not ix: continue
            d = np.array([full[i][0] - out[i][0] for i in ix]); w = [W[i] for i in ix]; res.setdefault(f, {}).setdefault(arm, {})[name] = dict(cases=len(ix), words=len(set(w)), with_minus_without=round(float(d.mean()), 4), ci95=boot(d, w), mean_over_words=round(float(np.mean([d[[j for j, x in enumerate(w) if x == y]].mean() for y in sorted(set(w))])), 4))
for f in FACT:
    a, b = res[f]["stored"]["all words with the clue"], res[f]["cross-fitted"]["all words with the clue"]; res[f]["verdict"] = "UNDERPOWERED" if a["words"] < 10 else "PASSES" if a["ci95"][1] < 0 and b["with_minus_without"] < 0 else "LEAVES"
json.dump(dict(test="Z335", cuts=200, clues=res, labels_at_80=whole), open(ROOT + "/data/z335_result.json", "w"), indent=1); print(json.dumps(res, indent=1)); print(json.dumps(whole, indent=1))
