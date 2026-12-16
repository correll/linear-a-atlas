"""Z367 (key data/z367_key.json): each clue enters as P(observation | true class) with an explicit class prior, against the ledger's form
(hit rates over a flat prior), in the cut corpora of Z331. Both forms take their numbers from one half of the key words and are tested on
the other. Writes data/z367_result.json. 'dry': sizes only."""
import os, sys, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv[1:]; s2 = open(ROOT + "/analysis/co/z332.py").read(); sys.argv = ["z332"] + (["dry"] if DRY else []); G = {"__name__": "x"}
exec(compile(s2[:s2.index("A5, A4 = logs(None")], "z332", "exec"), G)
CC, KW, WI, K5, ix5, ix4, measure, logs, shown, ok_ = (G[k] for k in ("CC", "KW", "WI", "K5", "ix5", "ix4", "measure", "logs", "shown", "ok_")); UR = G["G"]["UR"]; SPLITS = 2 if DRY else 40; M = 4; FACT = ("usage", "list", "unit list", "people count", "entry slot")
def obs(C):
    """what each factor shows for a word: the vote with its strength, or 'none'; the entry slot is not defined for a word with a list or unit-list clue"""
    F = {f for f, _k, _y in C}; o = {f: "none" for f in FACT}
    if F & {"list", "unit list"}: del o["entry slot"]
    for f, k, key in C: o[f] = (k, UR.range_of(key)) if f == "usage" else (k, key + (" | in" if "unit list" in F else " | out")) if f == "list" else "yes" if f in ("unit list", "people count") else key
    return o
OB = [obs(c[3]) for c in CC]; cnt = np.bincount(WI)
def table(words):
    """P(observation | class) per factor, pulled towards the share over all classes by M pseudo-words; every word weighs one, spread over its cases"""
    N = {f: collections.defaultdict(lambda: np.zeros(5)) for f in FACT}; pr = np.zeros(5)
    for i, (_s, w, _n, _C) in enumerate(CC):
        if w in words:
            v = 1 / cnt[WI[i]]; pr[ix5[i]] += v
            for f, o in OB[i].items(): N[f][o][ix5[i]] += v
    T = {}
    for f in FACT:
        c = sum(N[f].values()); K = len(N[f]) + 1   # one place for an observation not seen on these words
        for o, x in N[f].items(): T[f, o] = np.log((x + M * (x.sum() + 1 / K) / (c.sum() + 1)) / (c + M))
        T[f, None] = np.log(M * (1 / K) / (c.sum() + 1) / (c + M))
    return T, np.log((pr + 1) / (pr.sum() + 5))
def new(T, prior, idx):
    L = np.array([prior + sum(T.get((f, o), T[f, None]) for f, o in OB[i].items()) for i in idx]); L -= L.max(1, keepdims=True); L -= np.log(np.exp(L).sum(1, keepdims=True)); return L, np.stack([np.logaddexp(L[:, 0], L[:, 1]), L[:, 2], L[:, 3], L[:, 4]], 1)
if DRY: print("cases", len(CC), "words", len(KW), {k: len({WI[i] for i in range(len(CC)) if ix5[i] == j}) for j, k in enumerate(K5)}); T = table(set(KW[::2])); new(*T, range(5)); logs(measure(set(KW[::2])), range(5)); print("dry run complete"); sys.exit()
ARMS = ("ledger form", "explicit prior", "flat prior"); S5 = {a: np.zeros(len(KW)) for a in ARMS}; S4 = {a: np.zeros(len(KW)) for a in ARMS}; NN = np.zeros(len(KW)); at = {a: [] for a in ARMS}; mid = {a: [] for a in ARMS}; rng = random.Random(367)
for sp in range(SPLITS):
    o = rng.sample(KW, len(KW)); half = [set(o[::2]), set(o[1::2])]; hit = {a: [] for a in ARMS}
    for j in (0, 1):
        te = np.array([i for i, c in enumerate(CC) if c[1] not in half[j]]); P, Q = logs(measure(half[j]), te); te = te[~np.isnan(P[0, te, 0])]; T, pr = table(half[j]); r = np.arange(len(te)); NN += np.bincount(WI[te], minlength=len(KW))
        for a in ARMS:
            p, q = (P[0, te], Q[0, te]) if a == "ledger form" else new(T, pr if a == "explicit prior" else np.full(5, np.log(.2)), te)
            S5[a] += np.bincount(WI[te], -p[r, ix5[te]], len(KW)); S4[a] += np.bincount(WI[te], -q[r, ix4[te]], len(KW)); st, b, nm = shown(p, q); hit[a].append((st, ok_(b, nm, te).astype(float), WI[te], nm))
    for a in ARMS:
        st, y, w, nm = (np.concatenate(x) for x in zip(*hit[a])); h = st >= .8; at[a].append((h.sum(), len(set(w[h])), st[h].mean() if h.any() else np.nan, y[h].mean() if h.any() else np.nan, (h & ~nm).sum())); m = (st >= .5) & ~h; mid[a].append((m.sum(), st[m].mean(), y[m].mean()))
g = np.random.default_rng(367); J = g.integers(0, len(KW), (10000, len(KW))); n = NN[J].sum(1); ci = lambda x: [round(float(v), 4) for v in np.quantile(x[J].sum(1) / n, (.025, .975))]
out = dict(test="Z367", splits=SPLITS, cases=len(CC), words=len(KW), pseudo_words=M, arms={})
for a in ARMS:
    A, B = np.array(at[a], float), np.array(mid[a], float); d5, d4 = S5[a] - S5["ledger form"], S4[a] - S4["ledger form"]
    out["arms"][a] = dict(log_loss_five=round(float(S5[a].sum() / NN.sum()), 4), log_loss_pooled=round(float(S4[a].sum() / NN.sum()), 4), cases_80=float(np.median(A[:, 0])), words_80=float(np.median(A[:, 1])), cases_80_single_class=float(np.median(A[:, 4])), stated_80=round(float(np.nanmean(A[:, 2])), 3), right_80=round(float(np.nanmean(A[:, 3])), 3), right_80_range_over_splits=[round(float(v), 3) for v in np.nanquantile(A[:, 3], (.025, .975))], stated_50_80=round(float(np.nanmean(B[:, 1])), 3), right_50_80=round(float(np.nanmean(B[:, 2])), 3))
    if a != "ledger form": out["arms"][a].update(minus_ledger_five=round(float(d5.sum() / NN.sum()), 4), minus_ledger_five_95=ci(d5), minus_ledger_pooled=round(float(d4.sum() / NN.sum()), 4), minus_ledger_pooled_95=ci(d4))
for a in ARMS[1:]:
    x = out["arms"][a]; better = x["minus_ledger_five_95"][1] < 0; line = x["words_80"] >= 10 and x["right_80"] >= .8 and x["stated_80"] - x["right_80"] <= .05; x["verdict"] = "PASSES" if better and line else "BETTER, LABELS BELOW THE LINE" if better else "FAILS"
L, X, F = (out["arms"][a] for a in ARMS); out["verdict"] = X["verdict"]; out["predictions"] = dict(P1=X["minus_ledger_five_95"][1] < 0, P2=F["minus_ledger_five_95"][1] >= 0, P3=X["words_80"] < L["words_80"])
json.dump(out, open(ROOT + "/data/z367_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
