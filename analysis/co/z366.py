"""Z366 (key data/z366_key.json): is a usage vote right as often as stated for each class it votes for? The cases are those of Z352/Z353
(Linear A's mix of known words, as uncertain as Linear A's); the class of the vote is kept. Writes data/z366_result.json. 'dry': sizes only."""
import os, sys, json, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path[:0] = [ROOT + "/analysis", ROOT + "/analysis/co"]; DRY = "dry" in sys.argv[1:]; assert not os.environ.get("CLEANKNOWN") and not os.environ.get("USAGETABLE")
s = open(ROOT + "/analysis/co/z352_usage.py").read()
def sub(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a[:70]); s = s.replace(a, b)
sub("[w])[0]; a.append((", "[w])[0]; WA.append((w, K4[int(v.argmax())])); a.append(("); sub("    for w, v in V: b.append((", "    for w, v in V: WB.append((w, K4[int(v.argmax())])); b.append(("); s = s[:s.index("if not DRY and not CLEAN: json.dump")]
U = {"__name__": "u", "WA": [], "WB": []}; exec(compile(s, "z352_usage", "exec"), U)
if not DRY: assert U["out"] == json.load(open(ROOT + "/data/z352_usage.json"))["bins"], "cases must be those of Z352"
from usage_rate import rate
R = [(w, k, t, c, 1.0) for (w, k), (t, c) in zip(U["WA"], U["a"])] + [(w, k, t, c, U["weight"]) for (w, k), (t, c) in zip(U["WB"], U["b"])]
rows = [r for r in json.load(open(ROOT + "/data/evidence.json"))["rows"] if r["factor"] == "usage"]; LA = collections.Counter(r["kind"] for r in rows)
if DRY: print({k: (sum(r[1] == k for r in R), len({r[0] for r in R if r[1] == k}), LA[k]) for k in U["K4"]}); sys.exit()
k5 = lambda k: "person" if k in ("person", "title") else k if k in U["K4"] else "other"
def cell(Q):
    W = sorted({r[0] for r in Q}); at = {w: i for i, w in enumerate(W)}; i = np.array([at[r[0]] for r in Q]); w = np.array([r[4] for r in Q]); y = np.array([r[3] for r in Q], float); p = np.array([rate(r[2]) for r in Q])
    Y, P, N = (np.bincount(i, w * v) for v in (y, p, np.ones(len(Q)))); g = np.random.default_rng(366); J = g.integers(0, len(W), (10000, len(W))); n = N[J].sum(1); d = (Y - P)[J].sum(1) / n; e = Y[J].sum(1) / n
    q = lambda v: [round(float(x), 4) for x in np.quantile(v, (.025, .975))]; lo, hi = q(d); gap = float((Y - P).sum() / N.sum())
    return dict(cases=len(Q), words=len(W), stated=round(float(P.sum() / N.sum()), 4), right=round(float(Y.sum() / N.sum()), 4), right_95=q(e), gap=round(gap, 4), gap_95=[lo, hi],
                verdict="TOO FEW WORDS" if len(W) < 10 else "OVERSTATED" if hi < 0 else "UNDERSTATED" if lo > 0 else "AGREES" if abs(gap) <= .05 else "UNDECIDED")
tot = collections.Counter()
for w, _k, _t, _c, v in R: tot[k5(U["KX"][w])] += v
out = dict(test="Z366", draws=30, linear_a_rows=dict(LA), classes_of_the_scored_words={k: round(v / sum(tot.values()), 3) for k, v in tot.items()}, by_class={k: cell([r for r in R if r[1] == k]) for k in U["K4"]},
           strong_votes={k: cell(Q) for k in U["K4"] for Q in [[r for r in R if r[1] == k and r[2] >= .7]] if Q})
B = out["by_class"]; out["predictions"] = dict(P1=B["person"]["verdict"] in ("OVERSTATED",), P2=B["transaction"]["gap"] > B["person"]["gap"])
json.dump(out, open(ROOT + "/data/z366_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
