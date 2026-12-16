"""After Z366 (sensitivity run named in data/z366_key.json; the split by class shares is post hoc): the Linear A ledger with a usage rate for
each class voted, the smooth rate shifted on the logit scale until its mean meets the share right. Nothing in data/evidence.json changes.
'fit' measures the shifts on the cases of Z366 (about a minute, data/z366_shifts.json); without it they are read. Writes data/z366_ledger.json."""
import os, sys, json, collections, io, contextlib, math
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; FIT = "fit" in sys.argv[1:]; sys.argv = ["z366"]; g = {"__name__": "x"}
if FIT:
    src = open(ROOT + "/analysis/co/z366.py").read()
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(src[:src.index("tot = collections.Counter()")], "z366", "exec"), g)
    R, K4, k5, KX, rate = g["R"], g["U"]["K4"], g["k5"], g["U"]["KX"], g["rate"]; tot = collections.Counter()
    for w, _k, _t, _c, v in R: tot[k5(KX[w])] += v
    T_ = sum(tot.values()); flat = {k: .2 / (v / T_) for k, v in tot.items()}   # every class a fifth of the words, as in the ledger's prior
def fit(k, wt):
    Q = [(t, c, v * (wt[k5(KX[w])] if wt else 1)) for w, j, t, c, v in R if j == k]; N = sum(q[2] for q in Q); right = sum(c * v for _t, c, v in Q) / N; stated = sum(rate(t) * v for t, _c, v in Q) / N
    lo, hi = -8., 8.; lg = lambda t: math.log(rate(t) / (1 - rate(t)))
    for _ in range(60):
        m = (lo + hi) / 2; s = sum(v / (1 + math.exp(-(lg(t) + m))) for t, _c, v in Q) / N; lo, hi = (m, hi) if s < right else (lo, m)
    return dict(right=round(right, 4), stated=round(stated, 4), shift=round(m, 4))
if FIT: json.dump({"as measured": {k: fit(k, None) for k in K4}, "every class equally frequent": {k: fit(k, flat) for k in K4}}, open(ROOT + "/data/z366_shifts.json", "w"), indent=1)
V = json.load(open(ROOT + "/data/z366_shifts.json"))
ev = open(ROOT + "/analysis/co/evidence.py").read(); A3 = "json.dump(dict(summary=summ"; A1 = 'add(w, "usage", x["kind"], calp(x["share"]), x["share"]'; assert ev.count(A3) == ev.count(A1) == 1
def ledger(sh):
    s = ev.replace(A1, 'add(w, "usage", x["kind"], calp(x["share"]) if SH_ is None else 1 / (1 + (1 / calp(x["share"]) - 1) * 2.718281828459045 ** -SH_[x["kind"]]), x["share"]')
    G = {"__name__": "x", "__file__": ROOT + "/analysis/co/evidence.py", "SH_": sh}
    with contextlib.redirect_stdout(io.StringIO()): exec(compile(s[:s.index(A3)], "evidence", "exec"), G)
    return G["led"]
at = lambda L: {w: x["label"] for w, x in L.items() if x["label_p"] >= .8}
base = at(ledger(None)); assert base == at(json.load(open(ROOT + "/data/evidence.json"))["ledger"]), "the patched script does not give the stored ledger"
US = {r["word"]: r["kind"] for r in json.load(open(ROOT + "/data/evidence.json"))["rows"] if r["factor"] == "usage"}
out = dict(note="the ledger of Linear A with a usage rate for each class voted (Z366); sensitivity run, the stored ledger is unchanged", now=dict(words=len(base), labels=dict(collections.Counter(base.values()))), usage_words_at_80=sum(w in US for w in base), runs={})
for name, T in V.items():
    L = at(ledger({k: v["shift"] for k, v in T.items()})); out["runs"][name] = dict(classes=T, words=len(L), labels=dict(collections.Counter(L.values())), left={w: base[w] for w in sorted(set(base) - set(L))}, joined={w: L[w] for w in sorted(set(L) - set(base))}, label_changed={w: [base[w], L[w]] for w in sorted(base) if w in L and L[w] != base[w]})
json.dump(out, open(ROOT + "/data/z366_ledger.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
