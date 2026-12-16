"""Check of Section 3.2 (NOT registered: the full run was started by mistake before a key was committed; the rules below were in the script, uncommitted): the last two claims of Section 3.2 with own code on the records. (A) the gain from document kinds on Linear B
thinned to a tenth of its documents, 1,000 thinnings, hand-made key, with and without word length; (B) four channels of evidence together against
the best single one, 200 fold splits, wide and hand-made key. Intervals over words. Writes data/section32_check.json. 'dry': known values only."""
import os, sys, json, re, math, random, itertools, collections, numpy as np
_r = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv[1:]; src = open(_r + "/analysis/co/z370.py").read(); sys.argv = ["x"]; exec(src[:src.index("def prepare(")].replace('DRY = "dry" in __import__("sys").argv[1:]', "")); rnd = lambda v: [round(float(t), 4) for t in v]
# ---- (A)
cl = sorted(set(H.values())); ci = {c: i for i, c in enumerate(cl)}; nc = len(cl); hw = sorted({u[0] for x in D for u in x[3] if u[0] in H}); wi = {w: i for i, w in enumerate(hw)}; y = np.array([ci[H[w]] for w in hw])
US = [(wi[u[0]], di, u[1:]) for di, x in enumerate(D) for u in x[3] if u[0] in wi]; uw, ud = np.array([u[0] for u in US]), np.array([u[1] for u in US])
def design(length):
    F = [u[2] if length else u[2][:3] for u in US]; fe = {f: i for i, f in enumerate(sorted({f for a in F for f in a}, key=str))}; X = np.zeros((len(US), len(fe)))
    for r, a in enumerate(F): X[r, [fe[f] for f in a]] = 1
    return X
XX = {True: design(True), False: design(False)}; sid = np.array([x[0] == "PY" for x in D]).astype(int); tk = np.array([x[1] for x in D]); sg = np.array([x[2] for x in D])
def thin(keep, length):
    """key words in the kept documents, in five folds: right from the slots, right with the kinds"""
    C = np.zeros((2, 10, 10)); np.add.at(C, (sid[keep], sg[keep], tk[keep]), 1); kd = C.argmax(2)[1 - sid, sg]; m = keep[ud]; X, W_, k = XX[length][m], uw[m], kd[ud[m]]; ws = np.unique(W_); fold = np.full(len(hw), -1); fold[ws] = np.arange(len(ws)) % 5; a, b = np.zeros(len(hw)), np.zeros(len(hw)); K1 = np.eye(10)[k]; Y1 = np.eye(nc)[y[W_]]
    for f in range(5):
        tr = fold[W_] != f; N = Y1[tr].T @ X[tr]; V = N.sum(0) > 0; pr = Y1[tr].sum(0); L = np.where(V, np.log((N + 1) / (N.sum(1, keepdims=True) + V.sum())), 0); M = Y1[tr].T @ K1[tr]; LK = np.log((M + 1) / (M.sum(1, keepdims=True) + 10)); te = ~tr; s = np.zeros((len(hw), nc)); np.add.at(s, W_[te], X[te] @ L.T); t = np.zeros((len(hw), nc)); np.add.at(t, W_[te], K1[te] @ LK.T); lp = np.log((pr + 1) / (pr.sum() + nc)); w = ws[fold[ws] == f]; a[w] = (s[w] + lp).argmax(1) == y[w]; b[w] = (s[w] + lp + t[w]).argmax(1) == y[w]
    return ws, a, b
# ---- (B)
from tokens import sign_class
KN5 = ["person", "place", "transaction", "religious", "other"]; MAP = dict(person=0, title=0, function=0, place=1, transaction=2, religious=3, qualifier=4, goods=4); XY = dict(KN=(35.298, 25.163), KH=(35.517, 24.02), PY=(37.028, 21.695), TH=(38.32, 23.319), MY=(37.731, 22.756), TI=(37.6, 22.8))
def km(a, b): p = math.pi / 180; x = math.sin((b[0] - a[0]) * p / 2) ** 2 + math.cos(a[0] * p) * math.cos(b[0] * p) * math.sin((b[1] - a[1]) * p / 2) ** 2; return 12742 * math.asin(math.sqrt(x))
oc = collections.defaultdict(list); lists = []
for d in aegean.load("damos"):
    if d.id[:2] not in XY: continue
    T = [t for t in d.tokens if t.kind.value in ("word", "logogram", "numeral")]; first = True; E = []
    for i, t in enumerate(T):
        if t.kind.value != "word": continue
        if "-" in t.text and not sign_class(t.text):
            n = T[i + 1] if i + 1 < len(T) else None; v = int(re.sub(r"\D", "", n.text) or 0) if n is not None and n.kind.value == "numeral" else None; q = "sign" if n is not None and n.kind.value == "logogram" else "-" if v is None else "1" if v == 1 else "2" if v < 10 else "10" if v < 100 else "100"
            oc[t.text].append((d.id, first, q, " Z" in d.id)); E += [t.text] if q != "-" else []
        first = False
    if len(E) > 1: lists.append(E)
def feats(o):
    f = sum(x[1] for x in o) / len(o); n = len({x[0] for x in o}); s = {x[0][:2] for x in o}; r = max((km(XY[a], XY[b]) for a, b in itertools.combinations(s, 2)), default=0)
    return collections.Counter(x[2] for x in o).most_common(1)[0][0], "never" if f == 0 else "most" if f >= .5 else "some", (n > 1) + (n > 3) + (n > 9), len(s) > 1, (r > 0) + (r >= 50), any(x[3] for x in o)
CHAN = dict(S=(0, 1, 2), N=(3, 7), G=(4, 5), C=(6,), all=(0, 1, 2, 3, 4, 5, 6, 7))
def prep(G):
    G = {w: MAP[k] for w, k in G.items() if k in MAP and w in oc}; ws = sorted(G); ix = {w: i for i, w in enumerate(ws)}; R = [(lambda f: (f[0], f[1], min(w.count("-") + 1, 4), f[2], f[3], f[4], f[5]))(feats(oc[w])) for w in ws]; AL = [(lambda f: (f[0], f[1], min(w.count("-") + 1, 4), f[2], f[3], f[4], f[5]))(feats(v)) for w, v in oc.items()]; F = []; nv = []
    for j in range(7): lv = {v: i for i, v in enumerate(sorted({a[j] for a in AL}, key=str))}; F.append([lv[r[j]] for r in R]); nv.append(len(lv))
    nb = [[] for _ in ws]
    for E in lists:
        for w in set(E):
            if w in ix: nb[ix[w]] += [ix[v] for v in E if v != w and v in ix]
    return ws, np.array([G[w] for w in ws]), np.array(F).T, nv, nb
def split(P, order):
    """for each channel and all together: right or not, and log2 of the probability of the true class, per word held out"""
    ws, yy, F, nv, nb = P; n = len(ws); fold = np.empty(n, int); fold[order] = np.arange(n) % 5; out = {c: np.zeros((2, n)) for c in CHAN}
    for f in range(5):
        tr = fold != f; ln = np.full(n, 5)
        for i in range(n):
            c = collections.Counter(int(yy[j]) for j in nb[i] if tr[j] and yy[j] != 2)
            if c: ln[i] = c.most_common(1)[0][0]
        A = np.c_[F, ln]; lev = nv + [len(set(ln)) if DRY else 5]; cn = np.bincount(yy[tr], minlength=5); LL = []
        for j in range(8): t = np.zeros((5, 12)); np.add.at(t, (yy[tr], A[tr, j]), 1); LL.append(np.log((t + .5) / (cn[:, None] + .5 * lev[j]))[:, A[~tr, j]].T)
        lp = np.log((cn + 1) / (cn.sum() + 5)); te = np.where(~tr)[0]
        for c, js in CHAN.items(): s = lp + sum(LL[j] for j in js); out[c][0, te] = s.argmax(1) == yy[te]; s = s - s.max(1, keepdims=True); out[c][1, te] = ((s - np.log(np.exp(s).sum(1, keepdims=True)))[np.arange(len(te)), yy[te]]) / math.log(2)
    return out
bal = lambda r, yy: np.mean([r[yy == c].mean() for c in np.unique(yy)])
PW, PH = prep({**SG.SERIES_GOLD, **H}), prep(H)   # the wide key of net/channel_ablation.py: hand key and series key, without the rare descriptive words
if DRY:
    o = list(PW[0]); random.Random(4).shuffle(o); ix = {w: i for i, w in enumerate(PW[0])}; r = split(PW, np.array([ix[w] for w in o])); st = json.load(open(ROOT + "/data/channel_ablation.json"))["linear_b_5fold"]
    print("words", len(PW[0]), len(PH[0]), "| classes hand key", np.bincount(PH[1]))
    for c in CHAN: print(c, "own", round(r[c][0].mean(), 3), round(bal(r[c][0], PW[1]), 3), round(r[c][1].mean(), 3), "| stored", st[c]["acc"], st[c]["bal"], st[c]["log2p"])
    ws, a, b = thin(np.ones(len(D), bool), True); print("all documents", len(ws), round(a[ws].mean(), 3), round(b[ws].mean(), 3)); g = np.random.default_rng(1); ws, a, b = thin(g.random(len(D)) < .1, True); print("one thinning", len(ws)); sys.exit()
g = np.random.default_rng(371); out = dict(test="check of Section 3.2", registered=False, thinnings=1000, splits=200, A={}, B={}); keeps = [g.random(len(D)) < .1 for _ in range(1000)]; J = g.integers(0, len(hw), (10000, len(hw)))
for length in (True, False):
    n, d, A0, per = np.zeros(len(hw)), np.zeros(len(hw)), np.zeros(len(hw)), []
    for k in keeps: ws, a, b = thin(k, length); n[ws] += 1; d[ws] += b[ws] - a[ws]; A0[ws] += a[ws]; per.append((b[ws] - a[ws]).mean())
    lo = np.quantile(d[J].sum(1) / n[J].sum(1), (.025, .975)); out["A"]["with length" if length else "without length"] = dict(words_per_thinning=round(float(n.sum() / 1000), 1), slots=round(float(A0.sum() / n.sum()), 4), gain=round(float(d.sum() / n.sum()), 4), gain_95=rnd(lo), thinnings_with_gain=round(float((np.array(per) > 0).mean()), 4), gain_10_90=rnd(np.quantile(per, (.1, .9))), verdict="HOLDS" if lo[0] > 0 else "NOT SHOWN"); print(length, out["A"], flush=True)
for nm, P in (("wide key", PW), ("hand-made key", PH)):
    yy = P[1]; nw = len(yy); M = {c: np.zeros((2, nw)) for c in CHAN}
    for s in range(200):
        for c, v in split(P, g.permutation(nw)).items(): M[c] += v / 200
    # words are resampled inside their class, so that every class stays present
    JJ = np.concatenate([g.choice(np.where(yy == c)[0], (10000, (yy == c).sum())) for c in np.unique(yy)], 1); yj = yy[JJ[0]]; B = lambda r: np.mean([r[JJ][:, yj == c].mean(1) for c in np.unique(yy)], 0); best = max("SNGC", key=lambda c: bal(M[c][0], yy)); o = dict(words=nw, per_class=dict(zip(KN5, np.bincount(yy, minlength=5).tolist())), commonest=round(float(np.bincount(yy).max() / nw), 4), best_single=best, channels={c: dict(balanced=round(float(bal(v[0], yy)), 4), right=round(float(v[0].mean()), 4), log2=round(float(v[1].mean()), 4)) for c, v in M.items()}, against={})
    for c in "SNGC": q = np.quantile(B(M["all"][0]) - B(M[c][0]), (.025, .975)); e = M["all"][0] - M[c][0]; l = M["all"][1] - M[c][1]; o["against"][c] = dict(balanced=round(float(bal(M["all"][0], yy) - bal(M[c][0], yy)), 4), balanced_95=rnd(q), right=round(float(e.mean()), 4), right_95=rnd(np.quantile(e[JJ].mean(1), (.025, .975))), log2=round(float(l.mean()), 4), log2_95=rnd(np.quantile(l[JJ].mean(1), (.025, .975))))
    o["verdict"] = "HOLDS" if o["against"][best]["balanced_95"][0] > 0 else "NOT SHOWN"; out["B"][nm] = o; print(nm, json.dumps(o), flush=True)
out["predictions"] = dict(P1=out["A"]["with length"]["verdict"] == "HOLDS", P2=out["A"]["without length"]["verdict"] == "NOT SHOWN", P3=out["B"]["wide key"]["verdict"] == "HOLDS", P4=out["B"]["hand-made key"]["verdict"] == "NOT SHOWN")
json.dump(out, open(ROOT + "/data/section32_check.json", "w"), indent=1); print(out["predictions"])
