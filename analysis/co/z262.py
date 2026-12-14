"""Z262 (data/z262_key.json): thinned gate for cross-script sign company; nearest sign vs series pooling vs smoothing."""
import os, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z260.py").read(); src = src[:src.index("pred = predict(LA)")]
g = {"__name__": "z260part"}; exec(compile(src, "z260_part", "exec"), g)
LA, LB, LBP, NB, ni, cons, PLAIN, cntA, PB = (g[k] for k in ["LA", "LB", "LBP", "NB", "ni", "cons", "PLAIN", "cntA", "PB"])
nN = len(NB); MB = np.array([PB[y] for y in LBP]); SER = sorted({cons(y) for y in LBP}); SI = {c: [i for i, y in enumerate(LBP) if cons(y) == c] for c in SER}
TOK = [(w, i) for w in LA for i in range(len(w))]   # word types; occurrences = positions in types
def raw(words, X):
    f = np.zeros(2 * nN + 3)
    for w in words:
        for i, x in enumerate(w):
            if x != X: continue
            if i > 0 and w[i - 1] in ni and w[i - 1] != x: f[ni[w[i - 1]]] += 1
            if i < len(w) - 1 and w[i + 1] in ni and w[i + 1] != x: f[nN + ni[w[i + 1]]] += 1
            f[2 * nN + (0 if i == 0 else 2 if i == len(w) - 1 else 1)] += 1
    return f
def vec(f):
    parts = [f[:nN], f[nN:2 * nN], f[2 * nN:]]; return np.sqrt(np.concatenate([p / p.sum() if p.sum() else p for p in parts]) / 3)
ALLSIGNS = sorted(cntA); AVG = sum(raw(LA, X) for X in ALLSIGNS if PLAIN.match(X))
def smooth(f, a=5):
    out = f.copy()
    for lo, hi in [(0, nN), (nN, 2 * nN), (2 * nN, 2 * nN + 3)]:
        s = AVG[lo:hi]; out[lo:hi] += a * s / s.sum()
    return out
def methods(f):
    s = MB @ vec(f); A = cons(LBP[int(np.argmax(s))])
    B = max(SER, key=lambda c: s[SI[c]].mean())
    s2 = MB @ vec(smooth(f)); C = max(SER, key=lambda c: s2[SI[c]].mean())
    return dict(A=A, B=B, C=C), {c: s2[SI[c]].mean() for c in SER}
def thin(words, X, k, rng):
    occ = [(w, i) for w in words for i, x in enumerate(w) if x == X]
    keep = set(rng.sample(range(len(occ)), min(k, len(occ)))); out = []; j = 0
    for w in words:
        w2 = list(w)
        for i, x in enumerate(w):
            if x == X:
                if j not in keep: w2[i] = "#"
                j += 1
        out.append(tuple(w2))
    return out
WL = sorted(LA); occs = collections.Counter(x for w in WL for x in w)
FREQ = [X for X in sorted(occs) if PLAIN.match(X) and occs[X] >= 40]
rng = random.Random(262); acc = {m: {} for m in "ABC"}
for X in FREQ:
    hits = collections.Counter()
    for _ in range(20):
        r, _ = methods(raw(thin(WL, X, 10, rng), X))
        for m in "ABC": hits[m] += r[m] == cons(X)
    for m in "ABC": acc[m][X] = hits[m] / 20
mean = {m: float(np.mean(list(acc[m].values()))) for m in "ABC"}
best = max("BC", key=lambda m: mean[m])
d = np.array([acc[best][X] - acc["A"][X] for X in FREQ]); fr = np.random.default_rng(262)
pf = float(np.mean([(d * fr.choice([-1, 1], len(d))).mean() >= d.mean() for _ in range(10000)]))
plainA = sorted(x for x in occs if PLAIN.match(x)); null = []
for _ in range(200):
    p = plainA[:]; rng.shuffle(p); m = dict(zip(plainA, p)); W2 = [tuple(m.get(x, x) for x in w) for w in WL]; h = 0
    for X in FREQ:
        r, _ = methods(raw(thin(W2, X, 10, rng), X)); h += r[best] == cons(X)
    null.append(h / len(FREQ))
res = dict(signs=len(FREQ), mean_acc_10_uses=mean, best=best, p_signflip=pf, null_mean=round(float(np.mean(null)), 3), p_null=float(np.mean([x >= mean[best] for x in null])),
           per_sign={X: {m: acc[m][X] for m in "ABC"} for X in FREQ})
res["P1"] = dict(holds=pf < 0.05 and mean[best] > mean["A"]); res["P2"] = dict(holds=res["p_null"] < 0.01)
app = {}
for X in sorted(occs):
    if PLAIN.match(X) or occs[X] < 5 or not (X.startswith("*") or X[-1].isdigit()): continue
    r, sc = methods(raw(WL, X)); app[X] = dict(uses=occs[X], top3=[c for c, _ in sorted(sc.items(), key=lambda kv: -kv[1])[:3]], method_A=r["A"], method_B=r["B"])
res["P3"] = app
json.dump(res, open(ROOT + "/data/z262_result.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in res.items() if k not in ("per_sign", "P3")})
for X, v in app.items(): print(X, v)
