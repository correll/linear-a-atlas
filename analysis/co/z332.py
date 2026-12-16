"""Z332 (key data/z332_key.json): one exponent t that tempers the product of the clues in the ledger, fitted on some key
words of Linear B and tested on others, in the cut corpora of Z331. Form 'all': every measured clue counts t times.
Form 'further': the strongest clue of a word counts once, every further clue t times. Argument 'dry' prints no answers;
otherwise writes data/z332_result.json. Reads the repository (ATLAS_ROOT)."""
import os, sys, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv[1:]; SPLITS = 2 if DRY else 40
s1 = open(ROOT + "/analysis/co/z331.py").read(); sys.argv = ["z331"] + (["dry"] if DRY else [])
G = {"__name__": "x"}; exec(compile(s1[:s1.index("def run(arm")], "z331", "exec"), G)
cases, T5, NAME, cls, STO, mk, best1, ledger, GOLD = (G[k] for k in ("cases", "T5", "NAME", "cls", "STO", "mk", "best1", "ledger", "GOLD"))
K5 = ["person", "place", "transaction", "religious", "other"]; C4 = ["name", "transaction", "religious", "other"]; TT = [round(.2 + .05 * i, 2) for i in range(27)]
CC = [c for c in cases if c[3]]; KW = sorted({c[1] for c in CC}); ix5 = np.array([K5.index(T5[c[1]]) for c in CC]); ix4 = np.array([C4.index(cls(T5[c[1]])) for c in CC]); WI = np.array([KW.index(c[1]) for c in CC])
def measure(words):
    """rates on the given key words, as in Z331 (two pseudo-words)"""
    R = collections.defaultdict(lambda: collections.defaultdict(list))
    for s, w, nn, C in CC:
        if w not in words: continue
        F = {f for f, _k, _y in C}
        for f, k, key in C:
            kk = key + (" | in" if "unit list" in F else " | out") if f == "list" else key
            R[(f, kk)][w].append(float(T5[w] == k if k != "name" else T5[w] in NAME))
            if k in NAME: R[("class " + f, kk)][w].append(float(T5[w] in NAME))
    f_ = None if G["UR"].TABLE else G["US"](R); q = {k: float((np.mean([x for v in d.values() for x in v]) * len(d) + 1) / (len(d) + 2)) for k, d in R.items()}; return q if G["UR"].TABLE else G["UR"].Rates(q, f_)
def logs(q, use):
    """log probabilities of the five classes and the four pooled classes, all clues and strongest clue, for the cases in use"""
    P = np.full((2, len(CC), 5), np.nan); Q = np.full((2, len(CC), 4), np.nan); memo = {}
    for i in use:
        s, w, nn, C = CC[i]; k_ = (tuple(C), min(nn, 3))
        if k_ not in memo:
            if q is None: R = mk(w, C, STO); const = {}
            else:
                un = any(f == "unit list" for f, _k, _y in C); R = mk(w, [(f, k, key + (" | in" if un else " | out")) if f == "list" else (f, k, key) for f, k, key in C], q)
                const = dict(SE=dict(coarse_rates=dict(list={k[1]: v for k, v in q.items() if k[0] == "class list"}, unit_list=q.get(("class unit list", "with list"), .5))), SL={}, _XO={}, _XE={"unit list, no list vote | person, title or place": dict(share=q.get(("class unit list", "alone"), .5))}, _XC={"unit only": 1}, _PCRATE=round(q.get(("people count", ""), .5), 3))
            if not R: memo[k_] = None
            else:
                v = []
                for rows in (R, best1(R)): L, F = ledger(rows, G["collections"].Counter({w: nn}), **const); v.append((np.log([max(F[w][0][k], 1e-12) for k in K5]), np.log([max(F[w][1][k], 1e-12) for k in C4])))
                memo[k_] = v
        v = memo[k_]
        if v is not None:
            for j in (0, 1): P[j, i], Q[j, i] = v[j]
    return P, Q
nz = lambda X: X - np.log(np.exp(X - X.max(1, keepdims=True)).sum(1, keepdims=True)) - X.max(1, keepdims=True)
def temper(X, t, form): return nz(t * X[0]) if form == "all" else nz(X[1] + t * (X[0] - X[1]))
def shown(p, q):
    """the ledger's label rule: (stated probability, right?, is the label 'name')"""
    p, q = np.exp(p), np.exp(q); b = p.argmax(1); pb = p.max(1); n = q[:, 0]; name = ~(pb >= .8) & (n >= .5) & (n >= pb); return np.where(name, n, pb), b, name
def ok_(b, name, u): return np.where(name, ix4[u] == 0, b == ix5[u])
def loss(P, Q, t, form, u):
    p, q = temper(P[:, u], t, form), temper(Q[:, u], t, form); r = np.arange(len(u)); return -(p[r, ix5[u]] + q[r, ix4[u]])
def fit(P, Q, u, form):
    st, _b, _n = shown(P[0, u], Q[0, u]); v = u[st >= .5]; L = [loss(P, Q, t, form, v).mean() for t in TT]; return TT[int(np.argmin(L))]
def summ(P, Q, t, form, u):
    st, b, nm = shown(temper(P[:, u], t, form), temper(Q[:, u], t, form)); o = ok_(b, nm, u); h = st >= .8
    return dict(n=int(h.sum()), words=len(set(WI[u][h])), stated=float(st[h].mean()) if h.any() else np.nan, right=float(o[h].mean()) if h.any() else np.nan, loss=float(loss(P, Q, t, form, u)[st >= 0].mean()))
A5, A4 = logs(None, range(len(CC))); good = np.where(~np.isnan(A5[0, :, 0]))[0]; res = {}
for arm in ("rates from other words", "stored rates"):
    rec = collections.defaultdict(list); rng = random.Random(332)
    for sp in range(SPLITS):
        o = rng.sample(KW, len(KW)); part = [set(o[i::3]) for i in range(3)]; pid = np.array([next(j for j in range(3) if c[1] in part[j]) for c in CC]); acc = collections.defaultdict(list)
        for j in range(3):
            fi, te = np.where(pid == (j + 1) % 3)[0], np.where(pid == (j + 2) % 3)[0]
            if arm == "stored rates": P, Q = A5, A4
            else: P, Q = logs(measure(part[j]), np.concatenate([fi, te]))
            fi = fi[~np.isnan(P[0, fi, 0])]; te = te[~np.isnan(P[0, te, 0])]; st0 = shown(P[0, te], Q[0, te])[0]; te5 = te[st0 >= .5]
            for form in ("all", "further", "untempered"):
                t = 1.0 if form == "untempered" else fit(P, Q, fi, form); f = "all" if form == "untempered" else form
                st, b, nm = shown(temper(P[:, te], t, f), temper(Q[:, te], t, f)); h = st >= .8; acc[form].append((t, st[h], ok_(b, nm, te)[h], WI[te][h], loss(P, Q, t, f, te5)))
        for form, v in acc.items():
            st, o_, wi, lo = (np.concatenate([x[i] for x in v]) for i in (1, 2, 3, 4)); rec[form].append((np.mean([x[0] for x in v]), len(st), len(set(wi)), st.mean() if len(st) else np.nan, o_.mean() if len(o_) else np.nan, lo.mean()))
    res[arm] = {}
    for form, v in rec.items():
        v = np.array(v, float); d = v[:, 5] - np.array(rec["untempered"], float)[:, 5]; R = dict(exponent_mean=round(float(v[:, 0].mean()), 3), exponent_range=[round(float(x), 3) for x in np.quantile(v[:, 0], (.025, .975))], cases_80=float(np.median(v[:, 1])), words_80=float(np.median(v[:, 2])), stated_80=round(float(np.nanmean(v[:, 3])), 3), right_80=round(float(np.nanmean(v[:, 4])), 3), right_80_range_over_splits=[round(float(x), 3) for x in np.nanquantile(v[:, 4], (.025, .975))],
                 log_loss_minus_untempered=round(float(d.mean()), 4), splits_with_lower_loss=round(float((d < 0).mean()), 3))
        if form != "untempered": R["verdict"] = "UNDERPOWERED" if R["words_80"] < 10 else "HOLDS" if R["right_80"] >= .8 and R["stated_80"] - R["right_80"] <= .05 and d.mean() < 0 else "FAILS"
        res[arm][form] = R
# the exponent the ledger would take: fitted on all key words, rates from the other half
h = [set(random.Random(331).sample(KW, len(KW))[i::2]) for i in (0, 1)]; B5, B4 = np.full_like(A5, np.nan), np.full_like(A4, np.nan)
for i in (0, 1):
    u = [j for j, c in enumerate(CC) if c[1] in h[i]]; P, Q = logs(measure(h[1 - i]), u); B5[:, u], B4[:, u] = P[:, u], Q[:, u]
gb = np.where(~np.isnan(B5[0, :, 0]))[0]; final = {form: {"rates from other words": fit(B5, B4, gb, form), "stored rates": fit(A5, A4, good, form)} for form in ("all", "further")}
M = res["rates from other words"]; S = res["stored rates"]; pick = next((f for f in ("all", "further") if M[f]["verdict"] == "HOLDS" and S[f]["verdict"] == "HOLDS"), None)
out = dict(test="Z332", splits=SPLITS, arms=res, exponent_on_all_key_words=final, adopted_form=pick, adopted_exponent=min(final[pick].values()) if pick else None)
if DRY: print("dry run complete, nothing written", len(CC), len(KW)); sys.exit()
json.dump(out, open(ROOT + "/data/z332_result.json", "w"), indent=1); print(json.dumps(out, indent=1))
