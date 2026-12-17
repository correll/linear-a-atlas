"""Z381 (key data/z381_key.json): which moves of a word in the report on an added tablet can be trusted? The breakdown of Z334 by the clue that
changed was made after its run and has no interval. Here it is tested on tablets that Z334 did not use: in the same 200 cuts of Linear B up to ten
other documents are left out and added back, with the rates of the ledger and with rates from the other half of the key words; intervals from
resampling words. Writes data/z381_result.json. 'dry': counts only."""
import os, sys, json, math, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv[1:]; s = open(ROOT + "/analysis/co/z334.py").read()
def sub(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
sub("r = random.Random(3340 + s); pool = [d for d in take if len(set(WD[d])) >= 3]", "r = random.Random(3340 + s); pool = [d for d in take if len(set(WD[d])) >= 3]; used = set(r.sample(pool, min(PER, len(pool)))); pool = [d for d in pool if d not in used]; r = random.Random(3810 + s)")
sub("rec[arm].append((s, d, w, w in WD[d], state(w, B.get(w), arm), state(w, e, arm)))", "rec[arm].append((s, d, w, w in WD[d], state(w, B.get(w), arm), state(w, e, arm), [c[0] for c in e[1]], [c[0] for c in (B.get(w) or (0, []))[1]], set(e[1]) - set((B.get(w) or (0, []))[1]), set((B.get(w) or (0, []))[1]) - set(e[1])))")
sys.argv = ["z334"]; G = {"__name__": "x"}; exec(compile(s[:s.index('print("documents"')], "z334", "exec"), G); rec = G["rec"]; g = np.random.default_rng(381)
def moved(x): return (x[4][0] != x[5][0] or x[4][1] != x[5][1]) and (max(abs(math.exp(x[5][i]) - math.exp(x[4][i])) for i in (0, 1)) >= .005 or (x[4][2], round(x[4][3], 2)) != (x[5][2], round(x[5][3], 2)))
def sort(x):
    new = sorted({f for f in x[6]} - {f for f in x[7]} - {"usage"}); ch = {c[0] for c in x[8] | x[9]} - {"usage"}; lost = {f for f in x[7]} - {f for f in x[6]} - {"usage"}
    return "a new clue from a list or a count" if new and not lost else "a clue of that kind changed or lost" if ch else "the usage vote only"
def boot(v, w):
    W = sorted(set(w)); ix = {a: i for i, a in enumerate(W)}; k = np.array([ix[a] for a in w]); S, N = np.bincount(k, v), np.bincount(k); J = g.integers(0, len(W), (10000, len(W))); return [round(float(q), 4) for q in np.quantile(S[J].sum(1) / N[J].sum(1), [.025, .975])]
out = dict(test="Z381", documents=G["docs"], arms={})
for arm, X in rec.items():
    R = {}
    for place, on in (("on the added document", True), ("elsewhere", False)):
        for kind in ("a new clue from a list or a count", "a clue of that kind changed or lost", "the usage vote only"):
            Y = [x for x in X if x[3] == on and moved(x) and sort(x) == kind]
            if DRY or not Y: R[f"{place} | {kind}"] = dict(moves=len(Y), words=len({x[2] for x in Y})); continue
            w = [x[2] for x in Y]; d = np.array([x[5][0] - x[4][0] for x in Y]); p = np.array([x[5][1] - x[4][1] for x in Y]); N = [x for x in Y if x[4][3] < .8 <= x[5][3]]
            R[f"{place} | {kind}"] = dict(moves=len(Y), words=len(set(w)), change_five=round(float(d.mean()), 4), ci95_five=boot(d, w), change_pooled=round(float(p.mean()), 4), ci95_pooled=boot(p, w), share_up=round(float((d > 0).mean()), 3),
                newly_at_80=dict(cases=len(N), words=len({x[2] for x in N}), **(dict(stated=round(float(np.mean([x[5][3] for x in N])), 3), right=round(float(np.mean([x[5][4] for x in N])), 3), ci95=boot(np.array([float(x[5][4]) for x in N]), [x[2] for x in N])) if N else {})))
            if kind.startswith("a new clue") and on:
                R["by clue"] = {}
                for f in ("list", "unit list", "entry slot", "people count"):
                    Z = [x for x in Y if f in x[6] and f not in x[7]]
                    if Z: R["by clue"][f] = dict(moves=len(Z), words=len({x[2] for x in Z}), change_five=round(float(np.mean([x[5][0] - x[4][0] for x in Z])), 4), ci95_five=boot(np.array([x[5][0] - x[4][0] for x in Z]), [x[2] for x in Z]))
    out["arms"][arm] = R
if DRY: print(json.dumps(out, indent=1)); print(sorted({f for x in rec["stored"] for f in x[6]})); sys.exit()
n, u = "on the added document | a new clue from a list or a count", "on the added document | the usage vote only"; A, B = out["arms"]["stored"], out["arms"]["cross-fitted"]
out["verdict_new_clue"] = "CONFIRMED" if min(A[n]["ci95_five"][0], B[n]["ci95_five"][0]) > 0 else "WITH THE RATES OF THE LEDGER ONLY" if A[n]["ci95_five"][0] > 0 else "NOT SHOWN"
out["verdict_usage_only"] = "NO GAIN OF A USEFUL SIZE" if max(A[u]["ci95_five"][1], B[u]["ci95_five"][1]) < .05 else "OPEN"
out["predictions"] = dict(P1=out["verdict_new_clue"] == "CONFIRMED", P2=out["verdict_usage_only"] == "NO GAIN OF A USEFUL SIZE", P3=A[n]["newly_at_80"].get("right", 0) >= .8)
json.dump(out, open(ROOT + "/data/z381_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
