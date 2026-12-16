"""Z369 (key data/z369_key.json): does it help to know whether a word opens its entry or follows another word? (A) as a sixth factor in the
form of Z367; (B) as a condition on the ledger's labels at 0.8. 200 further cuts of Linear B. Writes data/z369_result.json. 'dry': sizes only."""
import os, sys, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv[1:]; s = open(ROOT + "/analysis/co/z367.py").read(); sys.argv = ["z367"] + (["dry"] if DRY else []); S1_ = open(ROOT + "/analysis/co/z331.py").read()
assert S1_.count("3310 + s") == 2; S1_ = S1_.replace("3310 + s", "36900 + s"); a = "    for w in pres:\n        if w in KN_.drawn(anc): continue\n"; assert S1_.count(a) == 1
S1_ = S1_.replace(a, "    OPEN.append(opening([DOC[i] for i in take]))\n" + a)
def opening(docs):
    """word -> 'always', 'sometimes' or 'never': does it open its entry, i.e. stand first or after something that is not a word?"""
    N = collections.defaultdict(lambda: [0, 0])
    for d in docs:
        T = [t for t in d.tokens if t.kind.value != "separator"]
        for j, t in enumerate(T):
            if t.kind.value == "word" and "-" in t.text: N[t.text][0] += j == 0 or T[j - 1].kind.value != "word"; N[t.text][1] += 1
    return {w: "always" if o == n else "never" if not o else "sometimes" for w, (o, n) in N.items()}
OPEN = []; b = 's2 = open(ROOT + "/analysis/co/z332.py").read()'; c = 's1 = open(ROOT + "/analysis/co/z331.py").read()'; e = 'G = {"__name__": "x"}; exec(compile(s1['; z2 = open(ROOT + "/analysis/co/z332.py").read(); assert s.count(b) == 1 and z2.count(c) == 1
S2_ = z2.replace(c, "s1 = S1_"); f = 'G = {"__name__": "x"}'; assert s.count(f) == 1 and S2_.count(f) == 1; S2_ = S2_.replace(f, 'G = {"__name__": "x", "OPEN": OPEN, "opening": opening}')
s = s.replace(b, "s2 = S2_").replace(f, 'G = {"__name__": "x", "S1_": S1_, "OPEN": OPEN, "opening": opening}'); V = {"__name__": "x", "S2_": S2_, "S1_": S1_, "OPEN": OPEN, "opening": opening}
exec(compile(s[:s.index('if DRY: print("cases"')], "z367", "exec"), V)
CC, KW, WI, K5, ix5, ix4, OB, new, measure, logs, shown, ok_ = (V[k] for k in ("CC", "KW", "WI", "K5", "ix5", "ix4", "OB", "new", "measure", "logs", "shown", "ok_")); SPLITS = 2 if DRY else 40
ST = [OPEN[c_[0]][c_[1]] for c_ in CC]; never = np.array([x == "never" for x in ST])
import corpus_corrections as CO
LAo = opening(CO.load_lineara()); L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]; at = {w: x["label"] for w, x in L.items() if x["label_p"] >= .8}
print("Linear B cases", collections.Counter(ST), "words", len(KW), "| Linear A types", collections.Counter(LAo.values()), "| at 80%", collections.Counter((k if k in ("person", "name") else "other label", LAo.get(w, "?")) for w, k in at.items()))
def five(): V["FACT"] = FACT5; [o.pop("opening", None) for o in OB]
def six(): V["FACT"] = FACT5 + ("opening",); [o.__setitem__("opening", x) for o, x in zip(OB, ST)]
FACT5 = V["FACT"]
if DRY: six(); V["new"](*V["table"](set(KW[::2])), range(5)); print("dry run complete"); sys.exit()
FL = np.full(5, np.log(.2)); ARMS = [(n, p) for n in ("five factors", "with opening") for p in ("explicit prior", "flat prior")]; S = {a: np.zeros((2, len(KW))) for a in ARMS}; NN = np.zeros(len(KW)); acc = collections.defaultdict(list); rng = random.Random(369)
for sp in range(SPLITS):
    o = rng.sample(KW, len(KW)); half = [set(o[::2]), set(o[1::2])]
    for j in (0, 1):
        te = np.array([i for i, c_ in enumerate(CC) if c_[1] not in half[j]]); P, Q = logs(measure(half[j]), te); te = te[~np.isnan(P[0, te, 0])]; r = np.arange(len(te)); NN += np.bincount(WI[te], minlength=len(KW)); X = {("ledger form", "-"): (P[0, te], Q[0, te])}
        for n, setf in (("five factors", five), ("with opening", six)):
            setf(); T, pr = V["table"](half[j]); X[n, "explicit prior"] = V["new"](T, pr, te); X[n, "flat prior"] = V["new"](T, FL, te)
        for a, (p, q) in X.items():
            if a in S: S[a][0] += np.bincount(WI[te], -p[r, ix5[te]], len(KW)); S[a][1] += np.bincount(WI[te], -q[r, ix4[te]], len(KW))
            st, b_, nm = shown(p, q); h = st >= .8; acc[a].append((np.full(h.sum(), sp), st[h], ok_(b_, nm, te)[h].astype(float), WI[te][h], never[te][h]))
P, Q = logs(None, range(len(CC))); g0 = np.where(~np.isnan(P[0, :, 0]))[0]; st, b_, nm = shown(P[0, g0], Q[0, g0]); h = st >= .8; acc["ledger form", "stored rates"] = [(np.zeros(h.sum()), st[h], ok_(b_, nm, g0)[h].astype(float), WI[g0][h], never[g0][h])]
g = np.random.default_rng(369); J = g.integers(0, len(KW), (10000, len(KW))); ci = lambda v: [round(float(x), 4) for x in np.nanquantile(v, (.025, .975))]
out = dict(test="Z369", splits=SPLITS, cases=len(CC), words=len(KW), linear_b_cases=dict(collections.Counter(ST)), linear_a_types=dict(collections.Counter(LAo.values())), linear_a_at_80={k: sorted(w for w in at if LAo.get(w) == k) if k != "always" else sum(LAo.get(w) == k for w in at) for k in ("always", "sometimes", "never")}, A={}, B={}, at_80={})
for p in ("explicit prior", "flat prior"):
    for lev, n in enumerate(("five classes", "pooled classes")): d = S["with opening", p][lev] - S["five factors", p][lev]; out["A"][f"{p}, {n}"] = dict(five_factors=round(float(S["five factors", p][lev].sum() / NN.sum()), 4), with_opening=round(float(S["with opening", p][lev].sum() / NN.sum()), 4), difference=round(float(d.sum() / NN.sum()), 4), ci95=ci(d[J].sum(1) / NN[J].sum(1)))
for a, v in acc.items():
    sp_, st, y, w, nv = (np.concatenate(x) for x in zip(*v)); B = lambda m: (np.bincount(w[m], y[m], len(KW)), np.bincount(w[m], minlength=len(KW)).astype(float)); rate = lambda m: None if not m.any() else dict(cases_per_split=round(float(m.sum() / (sp_.max() + 1)), 1), words=len(set(w[m])), stated=round(float(st[m].mean()), 3), right=round(float(y[m].mean()), 3), ci95=ci(B(m)[0][J].sum(1) / np.maximum(B(m)[1][J].sum(1), 1e-9)))
    Y1, N1 = B(~nv); Y0, N0 = B(nv)
    with np.errstate(invalid="ignore", divide="ignore"): d = Y1[J].sum(1) / N1[J].sum(1) - Y0[J].sum(1) / N0[J].sum(1)
    out["at_80"][" | ".join(a)] = dict(all=rate(np.ones(len(y), bool)), opens=rate(~nv), never_opens=rate(nv), difference=round(float(Y1.sum() / N1.sum() - Y0.sum() / N0.sum()), 3) if nv.any() else None, difference_95=ci(d))
x = out["A"]["explicit prior, five classes"]; out["verdict_A"] = "PASSES" if x["ci95"][1] < 0 else "FAILS"
v = {a: out["at_80"][a] for a in ("ledger form | stored rates", "ledger form | -")}; sep = all(z["difference_95"][0] > 0 for z in v.values()); line = all(z["opens"]["right"] >= .8 for z in v.values()); out["verdict_B"] = "PASSES" if sep and line else "SEPARATES, LINE NOT REACHED" if sep else "FAILS"
out["predictions"] = dict(P1=out["verdict_A"] == "PASSES", P2=sep, P3=not line)
json.dump(out, open(ROOT + "/data/z369_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(out, indent=1, ensure_ascii=False))
