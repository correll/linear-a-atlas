"""Z336 (key data/z336_key.json): the three clues that failed the gate singly (Z335) tested as one block, on fresh cuts, and the
labels at 80% of the ledger that has only the usage and list clues. Argument 'dry' prints only counts; otherwise writes
data/z336_result.json. Reads the repository (ATLAS_ROOT)."""
import os, sys, json, math, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv[1:]; s1 = open(ROOT + "/analysis/co/z331.py").read(); sys.argv = ["z331"] + (["dry"] if DRY else [])
for a, b in (("random.Random(3310 + s)", "random.Random(336000 + s)"), ("random.Random(331).sample(sorted(GOLD)", "random.Random(336).sample(sorted(GOLD)")): assert s1.count(a) == 1, a; s1 = s1.replace(a, b)
G = {"__name__": "x"}; exec(compile(s1[:s1.index("def run(arm")], "z331", "exec"), G); cases, T5, NAME, cls, STO, mk, ledger, GOLD, RT, half = (G[k] for k in ("cases", "T5", "NAME", "cls", "STO", "mk", "ledger", "GOLD", "RT", "half"))
BLOCK = ("unit list", "entry slot", "people count"); FACT = [BLOCK]; memo = {}
def state(w, nn, C, arm, drop=None):
    """sum of the five-class and the pooled-class log loss; label; stated; right. Rates keep the cell of the full set of clues."""
    k_ = (w, min(nn, 3), tuple(C), arm, drop)
    if k_ in memo: return memo[k_]
    if arm == "stored": C2, q, const = C, STO, {}
    else:
        q = RT[half[w]]; un = any(f == "unit list" for f, _k, _y in C); C2 = [(f, k, key + (" | in" if un else " | out")) if f == "list" else (f, k, key) for f, k, key in C]
        const = dict(SE=dict(coarse_rates=dict(list={k[1]: v for k, v in q.items() if k[0] == "class list"}, unit_list=q.get(("class unit list", "with list"), .5))), SL={}, _XO={}, _XE={"unit list, no list vote | person, title or place": dict(share=q.get(("class unit list", "alone"), .5))}, _XC={"unit only": 1}, _PCRATE=round(q.get(("people count", ""), .5), 3))
    R = [r for r in mk(w, C2, q) if not drop or r["factor"] not in drop]
    if not R: v = (-math.log(.2) - math.log(.25), None, 0.0, False)
    else: L, F = ledger(R, G["collections"].Counter({w: nn}), **const); x = L[w]; p, c = F[w]; t = T5[w]; v = (-math.log(p[t]) - math.log(c[cls(t)]), x["label"], x["label_p"], x["label"] == t or (x["label"] == "name" and t in NAME))
    memo[k_] = v; return v
CC = [c for c in cases if c[3]]; W = [c[1] for c in CC]; BL = [i for i, c in enumerate(CC) if any(x[0] in BLOCK for x in c[3])]; print("cases with the block", len(BL), "words", len({W[i] for i in BL}))
if DRY: [state(c[1], c[2], c[3], a, f) for c in CC for a in ("stored", "cross-fitted") for f in (None, BLOCK)]; print("dry run complete, nothing written"); sys.exit()
g = np.random.default_rng(336)
def boot(v, w):
    Y = sorted(set(w)); ix = np.array([Y.index(x) for x in w]); S, N = np.bincount(ix, v), np.bincount(ix); return [round(float(np.quantile([(lambda j: S[j].sum() / N[j].sum())(g.integers(0, len(Y), len(Y))) for _ in range(10000)], q)), 3) for q in (.025, .975)]
KW = sorted(GOLD)
def at80(V, w):
    h = [(v, x) for v, x in zip(V, w) if v[2] >= .8]
    if not h: return dict(cases=0, words=0)
    o = float(np.mean([v[3] for v, _x in h])); null = []
    for _ in range(10000): m = dict(zip(KW, g.permutation([T5[k] for k in KW]))); null.append(np.mean([v[1] == m[x] or (v[1] == "name" and m[x] in NAME) for v, x in h]))
    return dict(cases=len(h), words=len({x for _v, x in h}), stated=round(float(np.mean([v[2] for v, _x in h])), 3), right=round(o, 3), ci95=boot(np.array([float(v[3]) for v, _x in h]), [x for _v, x in h]), shuffled=round(float(np.mean(null)), 3), p=(sum(v >= o for v in null) + 1) / 10001, share_of_hidden_words=round(len(h) / len(cases), 4), by_label={k: [sum(v[1] == k for v, _x in h), round(float(np.mean([v[3] for v, _x in h if v[1] == k])), 3)] for k in sorted({v[1] for v, _x in h})})
res = {}; lab = {}
for arm in ("stored", "cross-fitted"):
    full = [state(c[1], c[2], c[3], arm) for c in CC]; out = [state(c[1], c[2], c[3], arm, BLOCK) for c in CC]; d = np.array([full[i][0] - out[i][0] for i in BL]); w = [W[i] for i in BL]
    res[arm] = dict(cases=len(BL), words=len(set(w)), with_minus_without=round(float(d.mean()), 4), ci95=boot(d, w)); lab[arm] = {"all five clues": at80(full, W), "usage and list": at80(out, W)}
a, b = res["stored"], res["cross-fitted"]; block = "PASSES" if a["ci95"][1] < 0 and b["with_minus_without"] < 0 else "LEAVES"; q = lab["stored"]["all five clues" if block == "PASSES" else "usage and list"]
out = dict(test="Z336", cuts=200, block=res, block_verdict=block, labels_at_80=lab, ledger_verdict="UNDERPOWERED" if q["words"] < 10 else "HOLDS" if q["right"] >= .8 and q["p"] < .05 else "FAILS")
json.dump(out, open(ROOT + "/data/z336_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
