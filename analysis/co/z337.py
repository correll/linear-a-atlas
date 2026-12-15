"""Z337 (key data/z337_key.json): is the ledger usable as an order of words? On fresh cuts of Linear B (made as in Z331, other seeds)
the probability shown for a word is compared between words whose label is right and words whose label is wrong. Argument 'dry'
prints only counts; otherwise writes data/z337_result.json. Reads the repository (ATLAS_ROOT)."""
import os, sys, json
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv[1:]; s1 = open(ROOT + "/analysis/co/z331.py").read(); sys.argv = ["z331"] + (["dry"] if DRY else [])
for a, b in (("random.Random(3310 + s)", "random.Random(337000 + s)"), ("random.Random(331).sample(sorted(GOLD)", "random.Random(337).sample(sorted(GOLD)")): assert s1.count(a) == 1, a; s1 = s1.replace(a, b)
G = {"__name__": "x"}; exec(compile(s1[:s1.index("g = np.random.default_rng(331)")], "z331", "exec"), G); run, T5, NAME, GOLD = (G[k] for k in ("run", "T5", "NAME", "GOLD"))
KW = sorted(GOLD); IX = {w: i for i, w in enumerate(KW)}; CL = sorted(set(T5.values()) | {"name"}); T = np.array([CL.index(T5[w]) for w in KW]); ISN = np.array([c in NAME for c in CL]); g = np.random.default_rng(337)
def auc(r, m, ok, wt):
    """weighted chance that a right case stands above a wrong one; ties count half. r = rank code of p, m = number of codes"""
    a, b = np.bincount(r, wt * ok, m), np.bincount(r, wt * ~ok, m); d = a.sum() * b.sum(); return float((a * (np.cumsum(b) - b / 2)).sum() / d) if d else np.nan
def order(P):
    w = np.array([IX[x["w"]] for x in P]); lab = np.array([CL.index(x["lab"]) for x in P]); u, r = np.unique([round(x["p"], 3) for x in P], return_inverse=True); m = len(u); one = np.ones(len(P)); right = lambda t: (lab == t[w]) | ((lab == CL.index("name")) & ISN[t[w]])
    ok = right(T); assert ok.tolist() == [bool(x["ok"]) for x in P]; o = auc(r, m, ok, one); U = np.unique(w); bs = [auc(r, m, ok, np.bincount(g.choice(U, len(U)), minlength=len(KW))[w]) for _ in range(10000)]; null = [auc(r, m, right(g.permutation(T)), one) for _ in range(10000)]
    return dict(cases=len(P), words=len(U), right=round(float(ok.mean()), 3), wrong_words=len(np.unique(w[~ok])), auc=round(o, 3), ci95=[round(float(np.nanquantile(bs, q)), 3) for q in (.025, .975)], shuffled=round(float(np.nanmean(null)), 3), p=(sum(v >= o for v in null) + 1) / 10001)
res = {}
for arm in ("stored", "cross-fitted"):
    P = run(arm); O = run(arm, True); print(arm, "cases", len(P), "words", len({x["w"] for x in P}), "at 80%", sum(x["p"] >= .8 for x in P))
    if DRY: continue
    q = np.argsort([-x["p"] for x in P], kind="stable"); res[arm] = {"all words with a clue": order(P), "two or more clues": order([x for x in P if x["k"] > 1]), "at 80% or better": order([x for x in P if x["p"] >= .8]), "below 80%": order([x for x in P if x["p"] < .8]), "ordered by the strongest clue, all words": order(O),
        "quarters, best first": [dict(stated=round(float(np.mean([P[i]["p"] for i in z])), 3), right=round(float(np.mean([P[i]["ok"] for i in z])), 3), words=len({P[i]["w"] for i in z})) for z in np.array_split(q, 4)]}
if DRY: print("dry run complete, nothing written"); sys.exit()
a, b = res["stored"]["all words with a clue"], res["cross-fitted"]["all words with a clue"]; good = lambda x: x["ci95"][0] > .5 and x["p"] < .05
out = dict(test="Z337", cuts=200, arms=res, verdict="HOLDS" if good(a) and good(b) else "UNDECIDED" if good(a) or good(b) else "FAILS"); json.dump(out, open(ROOT + "/data/z337_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
