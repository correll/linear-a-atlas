"""Meaning search, step 14: are the kind confidences honest? The kind ensemble (step 4) gives each word the share
of 2,000 bootstrap fits that choose each kind. A share is only useful if words given 80% are right about 80% of the
time. Test: leave each labelled word out, fit the ensemble on the rest (500 fits: bootstrap of labelled words,
random 70% of features, nearest centroid), and record the top share and whether the top kind is right.
Linear A: the 42 words with outside labels (roles3). Linear B: gold kinds of Knossos + Pylos words (lb_gold.py and
roles3_lb's list), the four kinds Linear A has (person, place, transaction incl. function words, religious), words
with 3+ uses, and 30 random subsets of Linear A's size and mix. Reliability per share bin, Brier score, and the same
with labels shuffled. Writes data/kind_calibration.json."""
import json, collections, random, sys, os
import numpy as np, aegean
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
K4 = ["person", "place", "transaction", "religious"]
def la_data():
    src = open(os.path.join(HERE, "roles3.py")).read(); g = {"__name__": "x"}
    exec(src[:src.index("acc = loo(Y)")], g)
    W = [w for w, k in g["lab"].items() if g["st"][w]["n"] >= 1]
    return np.array([g["feat"](w) for w in W]), [g["lab"][w] for w in W], W
def lb_data():
    from lb_gold import GOLD
    src = open(os.path.join(HERE, "roles3_lb.py")).read(); g = {"__name__": "x"}
    exec(src[:src.index("lab = {w: k")], g)
    lab = {w: k for k, L in g["LAB"].items() for w in L}
    for w, k in GOLD.items():
        k = "transaction" if k == "function" else k
        if k in K4: lab.setdefault(w, k)
    st = collections.defaultdict(lambda: dict(n=0, num=0, log=0, first=0, last=0, ones=0, nums=0, sites=set()))
    for d in aegean.load("damos"):
        if d.id[:2] not in ("KN", "PY"): continue
        toks = [t for t in d.tokens if t.kind.value != "separator"]; wi = [i for i, t in enumerate(toks) if t.kind.value == "word"]
        for i in wi:
            w = toks[i].text
            if w not in lab: continue
            s = st[w]; s["n"] += 1; nx = toks[i + 1] if i + 1 < len(toks) else None
            if nx is not None and nx.kind.value == "numeral": s["num"] += 1; s["nums"] += 1; s["ones"] += nx.text == "1"
            if nx is not None and nx.kind.value == "logogram": s["log"] += 1
            s["first"] += i == wi[0]; s["last"] += i == wi[-1]; s["sites"].add(d.id[:2])
    def feat(w):
        s = st[w]; n = max(s["n"], 1)
        return [s["num"] / n, s["log"] / n, s["first"] / n, s["last"] / n, s["ones"] / max(s["nums"], 1), len(s["sites"]) / 2, min(w.count("-") + 1, 6) / 6]
    W = [w for w in lab if st[w]["n"] >= 3]
    return np.array([feat(w) for w in W]), [lab[w] for w in W], W
def loo_ensemble(F, Y, B, rng):
    """for each word: top share and correctness of an ensemble fitted without it"""
    Z = (F - F.mean(0)) / (F.std(0) + 1e-9); y = np.array([K4.index(k) for k in Y]); n = len(Y); out = []
    for i in range(n):
        tr = np.array([j for j in range(n) if j != i]); votes = np.zeros(4)
        for _ in range(B):
            idx = tr[rng.integers(0, len(tr), len(tr))]; cols = rng.random(Z.shape[1]) < 0.7
            if cols.sum() < 3: cols[rng.choice(Z.shape[1], 3, replace=False)] = True
            best, bj = np.inf, -1
            for c in range(4):
                r = idx[y[idx] == c]
                if len(r) == 0: continue
                dd = np.linalg.norm(Z[i, cols] - Z[r][:, cols].mean(0))
                if dd < best: best, bj = dd, c
            votes[bj] += 1
        s = votes / B; out.append((float(s.max()), int(s.argmax() == y[i]), float(s[y[i]])))
    return out
BINS = [(0, .5), (.5, .7), (.7, .9), (.9, 1.01)]
def summary(rows):
    rows = np.array(rows); res = {}
    for lo, hi in BINS:
        m = (rows[:, 0] >= lo) & (rows[:, 0] < hi)
        res[f"{lo:.1f}-{min(hi, 1):.1f}"] = dict(words=int(m.sum()), mean_share=round(float(rows[m, 0].mean()), 3) if m.any() else None,
                                                   accuracy=round(float(rows[m, 1].mean()), 3) if m.any() else None)
    brier = float(np.mean((1 - rows[:, 2]) ** 2))
    return dict(words=len(rows), accuracy=round(float(rows[:, 1].mean()), 3), mean_top_share=round(float(rows[:, 0].mean()), 3), brier_true_kind=round(brier, 3), bins=res)
if __name__ == "__main__":
    B = int(sys.argv[1]) if len(sys.argv) > 1 else 500; rng = np.random.default_rng(4); out = {}
    F, Y, W = la_data(); print("Linear A labels", collections.Counter(Y))
    out["Linear A"] = summary(loo_ensemble(F, Y, B, rng))
    sh = []
    for s in range(10):
        Ys = Y[:]; random.Random(s).shuffle(Ys); sh += loo_ensemble(F, Ys, B // 5, rng)
    out["Linear A, labels shuffled"] = summary(sh)
    Fb, Yb, Wb = lb_data(); print("Linear B labels", collections.Counter(Yb))
    out["Linear B, all labelled words"] = summary(loo_ensemble(Fb, Yb, B // 2, rng))
    mix = collections.Counter(Y); by = collections.defaultdict(list)
    for i, k in enumerate(Yb): by[k].append(i)
    rows = []
    for s in range(30):
        r = random.Random(100 + s); idx = [i for k, m in mix.items() for i in r.sample(by[k], min(m, len(by[k])))]
        rows += loo_ensemble(Fb[idx], [Yb[i] for i in idx], B // 5, rng)
    out["Linear B, subsets of Linear A's size and mix"] = summary(rows)
    for k, v in out.items():
        print(k, {a: v[a] for a in ("words", "accuracy", "mean_top_share", "brier_true_kind")})
        for b, x in v["bins"].items(): print("   ", b, x)
    json.dump(dict(fits=B, bins=[f"{a}-{b}" for a, b in BINS], results=out), open(os.path.join(os.path.dirname(HERE), "data/kind_calibration" + ("_nolen" if os.environ.get("NOLEN") else "") + ".json"), "w"), indent=1)   # evidence update 10 Dec: NOLEN=1 writes kind_calibration_nolen.json
