"""P7 core method check: does combining evidence channels beat every single channel on known answers?
Channels (each a set of categorical features of a word, likelihoods P(value | kind) learned on labelled words):
  S  text statistics   quantity after the word, position on the document, length in signs
  N  network           number of documents; kinds of the labelled words listed with it (list neighbours)
  G  geography         one site or several; reach (largest distance between its findspots: 0, <50, 50+ km)
  C  context           object type (accounts only / other objects); type of findspot (palace, villa, town, sanctuary)
Known answer 1: Linear B (Knossos + Pylos + Thebes + Mycenae + Tiryns + Khania), 5-fold over the key (hand key +
series key), all channels learned from the training folds only. Known answer 2: Linear A's literature-free anchors
(data/litfree.json), leave-one-out, Linear B tables as a prior (shrinkage m = 10, as in the store).
Writes data/channel_ablation.json: accuracy for each single channel, each leave-one-channel-out, and all."""
import os, sys, re, json, math, random, itertools, collections
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from tokens import sign_class
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
from support import support as SUPPORT
KINDS = ["person", "place", "transaction", "religious", "other"]
MAP_LB = {"person": "person", "title": "person", "function": "person", "place": "place", "transaction": "transaction", "religious": "religious", "qualifier": "other", "goods": "other"}
CH = {"S": ["quantity", "position", "length"], "N": ["spread", "listnb"], "G": ["sites", "reach"], "C": ["support", "context"], "P": ["hands"]}
LBXY = {"KN": (35.298, 25.163), "KH": (35.517, 24.02), "PY": (37.028, 21.695), "TH": (38.32, 23.319), "MY": (37.731, 22.756), "TI": (37.6, 22.8)}
SITES = {s["site"]: s for s in json.load(open(ROOT + "/data/sites.json"))}
def km(a, b):
    p = math.pi / 180; x = math.sin((b[0] - a[0]) * p / 2) ** 2 + math.cos(a[0] * p) * math.cos(b[0] * p) * math.sin((b[1] - a[1]) * p / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(x))
def qclass(t):
    if t is None: return "nothing"
    if t.kind.value == "logogram": return "commodity sign"
    if t.kind.value == "numeral":
        n = int(re.sub(r"\D", "", t.text) or 0); return "1" if n == 1 else "2-9" if n < 10 else "10-99" if n < 100 else "100+"
    return "nothing"
def ctype(st):
    st = st or "unknown"
    return "sanctuary" if "sanctuary" in st else st if st in ("palace", "villa", "town") else "other"
def extract(docs, site_of, xy_of, nonadmin, ctx_of):
    occ = collections.defaultdict(list); lists = []
    for d in docs:
        toks = [t for t in d.tokens if t.kind.value in ("word", "logogram", "numeral")]
        first = next((i for i, t in enumerate(toks) if t.kind.value == "word"), None); E = []
        for i, t in enumerate(toks):
            if t.kind.value != "word" or "-" not in t.text or sign_class(t.text): continue
            nxt = toks[i + 1] if i + 1 < len(toks) else None
            if nxt is not None and nxt.kind.value in ("numeral", "logogram"): E.append(t.text)
            occ[t.text].append(dict(doc=d.id, site=site_of(d), first=i == first, q=qclass(nxt), z=nonadmin(d), c=ctx_of(d), h=(getattr(d.meta, "scribe", "") or "").replace("?", "").strip()))
        if len(E) >= 2: lists.append(E)
    F = {}
    for w, oc in occ.items():
        q = collections.Counter(o["q"] for o in oc).most_common(1)[0][0]; fs = sum(o["first"] for o in oc) / len(oc); nd = len({o["doc"] for o in oc})
        ss = {o["site"] for o in oc}; pts = [xy_of(s) for s in ss if xy_of(s)]; rc = max((km(a, b) for a, b in itertools.combinations(pts, 2)), default=0)
        F[w] = dict(quantity=q, position="never" if fs == 0 else "mostly" if fs >= .5 else "sometimes", length=str(min(len(w.split("-")), 4)),
                    spread="1" if nd == 1 else "2-3" if nd <= 3 else "4-9" if nd <= 9 else "10+", sites="one" if len(ss) == 1 else "several",
                    reach="0" if rc == 0 else "<50" if rc < 50 else "50+", support="other objects" if any(o["z"] for o in oc) else "accounts only",
                    context=collections.Counter(o["c"] for o in oc).most_common(1)[0][0],
                    hands=(lambda hs, nd: "no hand" if not hs else "one hand" if len(hs) == 1 and nd > 1 else "single doc" if nd == 1 else "2" if len(hs) == 2 else "3+")({o["h"] for o in oc if o["h"]}, len({o["doc"] for o in oc})))
    nb = collections.defaultdict(list)
    for E in lists:
        for w in sorted(set(E)): nb[w].append([v for v in E if v != w])
    return F, nb
def add_listnb(F, nb, labels):
    for w in F:
        c = collections.Counter(labels[v] for L in nb.get(w, []) for v in L if v in labels and labels[v] != "transaction")
        F[w]["listnb"] = c.most_common(1)[0][0] if c else "none"
def tables(F, lab, feats):
    T = {f: collections.defaultdict(collections.Counter) for f in feats}; n = collections.Counter()
    for w, k in lab.items():
        if w in F:
            n[k] += 1
            for f in feats: T[f][k][F[w][f]] += 1
    return T, n
def probs(Tb, nb_, Ta, na, m, vals, feats):
    P = {}
    for f in feats:
        P[f] = {}
        for k in KINDS:
            lb = {v: (Tb[f][k][v] + .5) / (nb_[k] + .5 * len(vals[f])) for v in vals[f]}
            P[f][k] = {v: (Ta[f][k][v] + m * lb[v]) / (na[k] + m) if (na[k] + m) > 0 else lb[v] for v in vals[f]} if Ta is not None else lb
    return P
def post(Fw, P, prior, feats):
    lp = {k: math.log(prior[k]) + sum(math.log(max(P[f][k].get(Fw[f], 1e-6), 1e-6)) for f in feats) for k in KINDS}
    mx = max(lp.values()); z = sum(math.exp(v - mx) for v in lp.values()); return {k: math.exp(v - mx) / z for k, v in lp.items()}
COMBOS = {"S": "S", "N": "N", "G": "G", "C": "C", "P": "P", "all": "SNGC", "all+P": "SNGCP", "no S": "NGC", "no N": "SGC", "no G": "SNC", "no C": "SNG"}
def score(rows):
    """rows: (truth, posterior) -> accuracy, balanced accuracy, mean log2 probability of the truth"""
    acc = sum(max(p, key=p.get) == t for t, p in rows) / len(rows)
    rec = [sum(max(p, key=p.get) == t for t, p in rows if t == k) / sum(t == k for t, _ in rows) for k in KINDS if any(t == k for t, _ in rows)]
    ll = sum(math.log2(max(p[t], 1e-9)) for t, p in rows) / len(rows)
    return dict(acc=round(acc, 3), bal=round(sum(rec) / len(rec), 3), log2p=round(ll, 3))
def feats_of(c): return [f for ch in c for f in CH[ch]]
# --- Linear B
lb_docs = [d for d in aegean.load("damos") if d.id[:2] in LBXY]
FB, NBB = extract(lb_docs, lambda d: d.id[:2], lambda s: LBXY.get(s), lambda d: " Z" in d.id, lambda d: "palace")
gold = {w: MAP_LB[k] for w, k in {**SERIES_GOLD, **GOLD}.items() if k in MAP_LB and w in FB}
words = sorted(gold); random.Random(4).shuffle(words); folds = [words[i::5] for i in range(5)]
res_lb = {}; ROWS_LB = {}; ROWS_LA = {}
for name, c in COMBOS.items():
    fe = feats_of(c); rows = []
    for k in range(5):
        test = set(folds[k]); train = {w: gold[w] for w in gold if w not in test}
        add_listnb(FB, NBB, train); vals = {f: sorted({FB[w][f] for w in FB}) for f in fe}
        T, n = tables(FB, train, fe); P = probs(T, n, None, None, 0, vals, fe)
        prior = {kk: (n[kk] + 1) / (sum(n.values()) + 5) for kk in KINDS}
        for w in sorted(test):
            rows.append((gold[w], post(FB[w], P, prior, fe)))
    res_lb[name] = score(rows); ROWS_LB[name] = rows
res_lb["majority"] = round(max(collections.Counter(gold.values()).values()) / len(gold), 3); res_lb["words"] = len(gold)
print("Linear B", res_lb)
# --- Linear A (literature-free anchors), Linear B tables as prior
add_listnb(FB, NBB, gold)
la_docs = list(aegean.load("lineara"))
def site_la(d): return d.meta.site
def xy_la(s): return (SITES[s]["lat"], SITES[s]["lon"]) if s in SITES and SITES[s].get("lat") is not None else None
FA, NBA = extract(la_docs, site_la, xy_la, lambda d: re.search(r"[A-Z]Z[a-g]", d.id) is not None, lambda d: ctype(SITES.get(d.meta.site, {}).get("site_type")))
for w in FB: FB[w]["context"] = "palace"
ANC = {w: k for w, k in json.load(open(ROOT + "/data/litfree.json"))["literature_free_anchors"]["words"].items() if w in FA}
res_la = {}
for name, c in COMBOS.items():
    fe = feats_of(c); rows = []
    for w, k in ANC.items():
        rest = {x: y for x, y in ANC.items() if x != w}; add_listnb(FA, NBA, rest)
        vals = {f: sorted({F[x][f] for F in (FA, FB) for x in F}) for f in fe}
        Tb, nb_ = tables(FB, gold, fe); Ta, na = tables(FA, rest, fe); P = probs(Tb, nb_, Ta, na, 10, vals, fe)
        nn = collections.Counter(rest.values()); prior = {kk: (nn[kk] + 1) / (len(rest) + 5) for kk in KINDS}
        rows.append((k, post(FA[w], P, prior, fe)))
    res_la[name] = score(rows); ROWS_LA[name] = rows
res_la["majority"] = round(max(collections.Counter(ANC.values()).values()) / len(ANC), 3); res_la["anchors"] = len(ANC)
print("Linear A", res_la)
def boot(R, a, b, n=2000):
    """paired bootstrap over words: share of resamples where balanced accuracy of a <= that of b"""
    rng = random.Random(9); m = len(R[a]); c = 0
    for _ in range(n):
        idx = [rng.randrange(m) for _ in range(m)]
        A = [R[a][i] for i in idx]; B = [R[b][i] for i in idx]
        try: c += score(A)["bal"] <= score(B)["bal"]
        except ZeroDivisionError: pass
    return round((1 + c) / (1 + n), 4)
best_lb = max("SNGCP", key=lambda c: res_lb[c]["bal"]); best_la = max("SNGCP", key=lambda c: res_la[c]["bal"])
res_lb["all_vs_best_single"] = dict(best=best_lb, p=boot(ROWS_LB, "all", best_lb)); res_la["all_vs_best_single"] = dict(best=best_la, p=boot(ROWS_LA, "all", best_la))
print(res_lb["all_vs_best_single"], res_la["all_vs_best_single"])
# temperature for calibration (argmax unchanged): fitted on Linear B out-of-fold posteriors of 'all'
def tll(T, R): return sum(math.log2(max((p[t] ** (1 / T)) / sum(v ** (1 / T) for v in p.values()), 1e-9)) for t, p in R) / len(R)
Tbest = max([1, 1.25, 1.5, 2, 2.5, 3, 4], key=lambda T: tll(T, ROWS_LB["all"]))
res_lb["temperature"] = dict(T=Tbest, log2p_all=round(tll(Tbest, ROWS_LB["all"]), 3)); res_la["temperature"] = dict(T=Tbest, log2p_all=round(tll(Tbest, ROWS_LA["all"]), 3))
print(res_lb["temperature"], res_la["temperature"])
json.dump(dict(channels=CH, linear_b_5fold=res_lb, linear_a_loo_literature_free=res_la), open(ROOT + "/data/channel_ablation.json", "w"), indent=1)

# ---------------- calibrated stacking: score_k = b_k + sum_c w_c * log P_c(k | word), fitted on Linear B -------------
import numpy as np
CHS = ["S", "N", "G", "C"]
def chan_post(F, words, Tsets, prior):
    """per word: array [channel, kind] of log posteriors from each channel alone"""
    out = {}
    for w in words:
        out[w] = np.array([[math.log(max(post(F[w], Tsets[c], prior, CH[c])[k], 1e-9)) for k in KINDS] for c in CHS])
    return out
def lb_tables(F, lab):
    vals = {f: sorted({F[w][f] for w in F}) for c in CHS for f in CH[c]}; T = {}
    for c in CHS:
        Tt, n = tables(F, lab, CH[c]); T[c] = probs(Tt, n, None, None, 0, vals, CH[c])
    n = collections.Counter(lab.values()); prior = {k: (n[k] + 1) / (len(lab) + 5) for k in KINDS}
    return T, prior
def fit_stack(X, y, balanced=True, iters=3000, lr=0.05):
    """X: [n, C, K] log posteriors; y: [n] kind index. Returns w [C], b [K]."""
    n, C, K = X.shape; w = np.ones(C) * .5; b = np.zeros(K)
    cw = np.ones(n) if not balanced else np.array([1.0 / np.sum(y == yi) for yi in y]); cw = cw / cw.sum()
    for _ in range(iters):
        S = np.einsum("nck,c->nk", X, w) + b; S -= S.max(1, keepdims=True); P = np.exp(S); P /= P.sum(1, keepdims=True)
        G = P.copy(); G[np.arange(n), y] -= 1; G *= cw[:, None]
        w -= lr * np.einsum("nk,nck->c", G, X); w = np.clip(w, 0, None); b -= lr * G.sum(0)
    return w, b
def stack_pred(X, w, b):
    S = X @ np.zeros(0) if False else np.einsum("ck,c->k", X, w) + b; S -= S.max(); P = np.exp(S); P /= P.sum(); return dict(zip(KINDS, P))
KI = {k: i for i, k in enumerate(KINDS)}
add_listnb(FB, NBB, gold)
rows = []; W_lb = []
for k in range(5):
    test = set(folds[k]); train = {w: gold[w] for w in gold if w not in test}; tw = sorted(train)
    # inner out-of-fold channel posteriors for the stacker
    inner = [tw[i::5] for i in range(5)]; Xtr, ytr = [], []
    for j in range(5):
        it = set(inner[j]); tr2 = {w: train[w] for w in train if w not in it}; add_listnb(FB, NBB, tr2)
        T, pr = lb_tables(FB, tr2); cp = chan_post(FB, it, T, pr)
        for w in sorted(it): Xtr.append(cp[w]); ytr.append(KI[train[w]])
    w_, b_ = fit_stack(np.array(Xtr), np.array(ytr)); W_lb.append(w_)
    add_listnb(FB, NBB, train); T, pr = lb_tables(FB, train); cp = chan_post(FB, test, T, pr)
    for w in sorted(test): rows.append((gold[w], stack_pred(cp[w], w_, b_)))
res_stack_lb = score(rows); print("Linear B stacked", res_stack_lb, "weights", np.round(np.mean(W_lb, 0), 2))
# Linear A: stacker fitted on all of Linear B (out-of-fold posteriors), channel tables shrunk toward Linear A anchors
add_listnb(FB, NBB, gold); Xall, yall = [], []
for j in range(5):
    it = set(folds[j]); tr2 = {w: gold[w] for w in gold if w not in it}; add_listnb(FB, NBB, tr2); T, pr = lb_tables(FB, tr2); cp = chan_post(FB, it, T, pr)
    for w in sorted(it): Xall.append(cp[w]); yall.append(KI[gold[w]])
w_all, b_all = fit_stack(np.array(Xall), np.array(yall)); add_listnb(FB, NBB, gold)
rows = []
for w, k in ANC.items():
    rest = {x: y for x, y in ANC.items() if x != w}; add_listnb(FA, NBA, rest); Ts = {}
    for c in CHS:
        fe = CH[c]; vals = {f: sorted({F[x][f] for F in (FA, FB) for x in F}) for f in fe}
        Tb, nb_ = tables(FB, gold, fe); Ta, na = tables(FA, rest, fe); Ts[c] = probs(Tb, nb_, Ta, na, 10, vals, fe)
    nn = collections.Counter(rest.values()); prior = {kk: (nn[kk] + 1) / (len(rest) + 5) for kk in KINDS}
    cp = chan_post(FA, [w], Ts, prior); rows.append((k, stack_pred(cp[w], w_all, b_all - 0)))
res_stack_la = score(rows); print("Linear A stacked", res_stack_la, "weights", np.round(w_all, 2))
J = json.load(open(ROOT + "/data/channel_ablation.json")); J["stacked"] = dict(linear_b_5fold=res_stack_lb, linear_a_loo=res_stack_la, weights_linear_b=dict(zip(CHS, np.round(w_all, 3).tolist())))
json.dump(J, open(ROOT + "/data/channel_ablation.json", "w"), indent=1)
