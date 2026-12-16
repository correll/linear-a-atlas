"""Z322 (key data/z322_key.json): the pair calibration (Z312) and the two transfer tests of the usage clue (Z318, Z319)
with titles, goods words and qualifiers among the targets. Writes data/z322_result.json."""
import os, sys, json, random, collections, math
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; os.environ["NOLEN"] = "1"; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
import aegean, kind_calibration as KC
src = open(ROOT + "/analysis/list_calibration.py").read(); g = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + "/analysis/list_calibration.py"}
exec(src[:src.index("out = {")], g)
propagate, strength, GM = g["propagate"], g["strength"], g["GM"]
import unit_lists as U
keep = lambda i: i[:2] in ("KN", "PY")
il, _ = U.scan("damos", keep)
LC = J("list_calibration_certain")["Linear B, 42 known neighbours (30 draws)"]; XE = J("x2e_fine_outside_certain")
ub = J("kind_calibration_nolen")["results"]["Linear B, subsets of Linear A's size and mix"]["bins"]
UX = J("z321_result")["bins"]
def calp(s):
    for b, x in ub.items():
        lo, hi = map(float, b.split("-"))
        if lo <= s < hi or (hi == 1.0 and s >= lo): return UX[b]["incl"]
_u = J("unit_lists_step25_handkey")["Linear B"]["in_unit_lists"]; H_UNIT = (_u["kinds"].get("person", 0) + _u["kinds"].get("title", 0)) / _u["words"]
KINDS = ["person", "place", "transaction", "religious", "other"]; K4 = KC.K4
def store(rows):
    ll = {k: 0.0 for k in KINDS}
    for kind, h in rows:
        h = min(max(h, .01), .99); kind = kind if kind in KINDS else "other"
        for k in KINDS: ll[k] += math.log(h if k == kind else (1 - h) / 4)
    m = max(ll.values()); p = {k: math.exp(v - m) for k, v in ll.items()}; z = sum(p.values()); b = max(KINDS, key=lambda k: p[k]); return b, p[b] / z
Fb, Yb, Wb = KC.lb_data(); LAB = dict(zip(Wb, Yb)); Fla, Yla, Wla = KC.la_data(); mix = collections.Counter(Yla)
from lb_gold import GOLD
_g = {"__name__": "x"}; _s = open(ROOT + "/analysis/roles3_lb.py").read(); exec(_s[:_s.index("lab = {w: k")], _g)
LAB0 = {w: k for k, L in sorted(_g["LAB"].items()) for w in L}
for w, k in sorted(GOLD.items()):
    k = "transaction" if k == "function" else k
    if k in KC.K4: LAB0.setdefault(w, k)
KX2 = {w: k for w, k in GOLD.items() if k in ("title", "goods", "qualifier") and w not in LAB0}
CLS = lambda k: "person" if k in ("person", "title") else k if k in ("place", "transaction", "religious") else "other"
KC.K4 = K4 + ["title", "goods", "qualifier"]; Fx, Yx, Wx = KC.lb_data(); KC.K4 = K4; base = {w: Fx[i] for i, w in enumerate(Wx)}; KX = dict(zip(Wx, Yx))
X = [w for w in sorted(Wx) if w not in LAB]; FX = np.array([base[w] for w in X]); NADD = round(42 * len(X) / len(Wb)); LAB.update({w: CLS(KX[w]) for w in X}); xrng = np.random.default_rng(322)
def classify(Zs, y, ZX, B, rng):
    """votes of B fits to the whole sample for words outside it"""
    n = len(y); V = np.zeros((len(ZX), 4))
    for _ in range(B):
        bi = rng.integers(0, n, n); cols = rng.random(Zs.shape[1]) < 0.7
        if cols.sum() < 3: cols[rng.choice(Zs.shape[1], 3, replace=False)] = True
        D = np.full((len(ZX), 4), np.inf)
        for c in range(4):
            q = bi[y[bi] == c]
            if len(q): D[:, c] = np.linalg.norm(ZX[:, cols] - Zs[q][:, cols].mean(0), axis=1)
        V[np.arange(len(ZX)), D.argmin(1)] += 1
    return V / B
by = collections.defaultdict(list)
for i, k in enumerate(Yb): by[k].append(i)
rng = np.random.default_rng(4); units = collections.defaultdict(list)   # arm -> (word, stated, right, usage kind, list kind)
for s in range(30):
    r = random.Random(100 + s); idx = [i for k in sorted(mix) for i in r.sample(by[k], min(mix[k], len(by[k])))]
    Z = (Fb[idx] - Fb[idx].mean(0)) / (Fb[idx].std(0) + 1e-9); y = np.array([K4.index(Yb[i]) for i in idx]); n = len(idx); use = {}
    for a in range(n):
        tr = np.array([j for j in range(n) if j != a]); votes = np.zeros(4)
        for _ in range(100):
            bi = tr[rng.integers(0, len(tr), len(tr))]; cols = rng.random(Z.shape[1]) < 0.7
            if cols.sum() < 3: cols[rng.choice(Z.shape[1], 3, replace=False)] = True
            best, bj = np.inf, -1
            for c in range(4):
                rr = bi[y[bi] == c]
                if len(rr) == 0: continue
                dd = np.linalg.norm(Z[a, cols] - Z[rr][:, cols].mean(0))
                if dd < best: best, bj = dd, c
            votes[bj] += 1
        sh = votes / 100; use[Wb[idx[a]]] = (K4[int(sh.argmax())], float(sh.max()))
    xs = sorted(random.Random(500 + s).sample(range(len(X)), NADD)); VX = classify(Z, y, (FX[xs] - Fb[idx].mean(0)) / (Fb[idx].std(0) + 1e-9), 100, xrng)
    for i, v in zip(xs, VX): use[X[i]] = (K4[int(v.argmax())], float(v.max()))
    known = dict(random.Random(s).sample(sorted(GM.items()), 42)); near = propagate("damos", keep, known)
    for w in sorted(use):
        if w in known: continue
        uk, us = use[w]; rows = [(uk, calp(us))]; v = near.get(w); ul = w in il; lk = None
        if v:
            lk, st = strength(v); lk = CLS(lk); h = LC[st]["accuracy"]
            if not ul: h = min(h, XE.get("outside | round 1 " + st, {}).get("share", h))
            rows.append((lk, h))
        if ul: rows.append(("person", H_UNIT))
        if len(rows) < 2: continue
        arm = "usage + list + unit list" if (v and ul) else "usage + list (no unit list)" if v else "usage + unit list (no list vote)"
        b, p = store(rows); rec = (w, p, b == LAB[w], uk, lk, uk == lk if lk else None, b)
        units[arm].append(rec); units["all units pooled"].append(rec)
    print("draw", s, {k: len(v) for k, v in units.items()}, flush=True)
out = {}; words = sorted(LAB); prng = np.random.default_rng(2)
def obs(P, lab=None): return float(np.mean([r[2] for r in P])) if lab is None else None
for arm in sorted(units):
    P = units[arm]; uw = sorted({r[0] for r in P}); per = {w: [(r[1], r[2]) for r in P if r[0] == w] for w in uw}
    gap = lambda ws: float(np.mean([p - c for w in ws for p, c in per[w]]))
    bs = [gap([uw[i] for i in prng.integers(0, len(uw), len(uw))]) for _ in range(2000)]
    r = dict(units=len(P), words=len(uw), stated_mean=round(float(np.mean([x[1] for x in P])), 3), observed=round(obs(P), 3), stated_minus_observed=round(gap(uw), 3), gap_ci95=[round(float(np.quantile(bs, .025)), 3), round(float(np.quantile(bs, .975)), 3)],
             agree=dict(units=sum(x[5] is True for x in P), right=round(float(np.mean([x[2] for x in P if x[5] is True])), 3) if any(x[5] is True for x in P) else None),
             conflict=dict(units=sum(x[5] is False for x in P), right=round(float(np.mean([x[2] for x in P if x[5] is False])), 3) if any(x[5] is False for x in P) else None))
    hi = [x for x in P if x[1] >= 0.8]; hw = sorted({x[0] for x in hi})
    if hi:
        ph = {w: [x[2] for x in hi if x[0] == w] for w in hw}
        bb = [np.mean(sum((ph[hw[i]] for i in prng.integers(0, len(hw), len(hw))), [])) for _ in range(2000)]
        # permutation: labels shuffled among the usage-key words; a unit is right if its best kind equals the shuffled label
        lab = [LAB[w] for w in words]; null = []
        for _ in range(10000):
            pm = dict(zip(words, prng.permutation(lab))); null.append(float(np.mean([x[6] == pm[x[0]] for x in hi])))
        o80 = float(np.mean([x[2] for x in hi])); r["perm_mean"] = round(float(np.mean(null)), 3); r["p"] = (sum(v >= o80 for v in null) + 1) / 10001
        r.update(units_80=len(hi), words_80=len(hw), stated_mean_80=round(float(np.mean([x[1] for x in hi])), 3), observed_80=round(float(np.mean([x[2] for x in hi])), 3), observed_80_ci95=[round(float(np.quantile(bb, .025)), 3), round(float(np.quantile(bb, .975)), 3)])
    r["verdict"] = "UNDERPOWERED" if r.get("words_80", 0) < 10 else "CALIBRATED" if r["observed_80"] >= 0.75 and r["p"] < 0.05 else "FAILS"
    out[arm] = r; print(arm, r, flush=True)

# part B: transfer of the usage rate between the two archives (Z318, Z319) with the added words as targets
alab = {w: LAB0[w] if w in LAB0 else KX2[w] for w in sorted(set(LAB0) | set(KX2))}
def site_data(site):
    st = collections.defaultdict(lambda: dict(n=0, num=0, log=0, first=0, last=0, ones=0, nums=0))
    for d in aegean.load("damos"):
        if d.id[:2] != site: continue
        toks = [t for t in d.tokens if t.kind.value != "separator"]; wi = [i for i, t in enumerate(toks) if t.kind.value == "word"]
        for i in wi:
            w = toks[i].text
            if w not in alab: continue
            s = st[w]; s["n"] += 1; nx = toks[i + 1] if i + 1 < len(toks) else None
            if nx is not None and nx.kind.value == "numeral": s["num"] += 1; s["nums"] += 1; s["ones"] += nx.text == "1"
            if nx is not None and nx.kind.value == "logogram": s["log"] += 1
            s["first"] += i == wi[0]; s["last"] += i == wi[-1]
    def feat(w):
        s = st[w]; n = max(s["n"], 1)
        return [s["num"] / n, s["log"] / n, s["first"] / n, s["last"] / n, s["ones"] / max(s["nums"], 1), min(w.count("-") + 1, 6) / 6]
    W = sorted(w for w in alab if st[w]["n"] >= 3)
    return np.array([feat(w) for w in W]), [alab[w] for w in W], W
def binof(s):
    for lo, hi in KC.BINS:
        if lo <= s < hi: return f"{lo:.1f}-{min(hi, 1):.1f}"

def transfer(mix):
    rng = np.random.default_rng(4); xr = np.random.default_rng(322); res = {}; cases = {}
    for site in ("KN", "PY"):
        F, Y, W = SD[site]; by = collections.defaultdict(list)
        for i, k in enumerate(Y): by[k].append(i)
        four = [i for i, k in enumerate(Y) if k in K4]; xi = [i for i, k in enumerate(Y) if k not in K4]; rows = []
        for s in range(30):
            r = random.Random(100 + s); idx = [i for k in sorted(mix) for i in r.sample(by[k], min(mix[k], len(by[k])))]; ys = [Y[i] for i in idx]
            rows += [(binof(a), b) for a, b, _ in KC.loo_ensemble(F[idx], ys, 100, rng)]
            ch = sorted(random.Random(500 + s).sample(xi, min(len(xi), round(len(idx) * len(xi) / len(four))))); mu, sg = F[idx].mean(0), F[idx].std(0) + 1e-9
            for i, v in zip(ch, classify((F[idx] - mu) / sg, np.array([K4.index(k) for k in ys]), (F[ch] - mu) / sg, 100, xr)): rows.append((binof(float(v.max())), int(K4[int(v.argmax())] == CLS(Y[i]))))
        cases[site] = rows; bins = {}
        for b in sorted({x for x, _ in rows}):
            v = [c for x, c in rows if x == b]; bins[b] = dict(cases=len(v), right=round(float(np.mean(v)), 3))
        res[site] = dict(words_four_classes=len(four), words_added=len(xi), mix=dict(sorted(mix.items())), cases=len(rows), right=round(float(np.mean([c for _, c in rows])), 3), bins=bins)
    tr = {}
    for a, b in (("KN", "PY"), ("PY", "KN")):
        ok = {x: v["right"] for x, v in res[a]["bins"].items() if v["cases"] >= 30}; q = [(ok[x], c) for x, c in cases[b] if x in ok]
        st, ob = float(np.mean([u[0] for u in q])), float(np.mean([u[1] for u in q])); tr[a + "->" + b] = dict(cases=len(q), dropped=len(cases[b]) - len(q), stated=round(st, 3), observed=round(ob, 3), gap=round(abs(round(st, 3) - round(ob, 3)), 3))
    m = max(v["gap"] for v in tr.values()); return dict(sites=res, transfer=tr, verdict="TRANSFERS" if m <= .10 else "FAILS" if m > .20 else "PARTLY")
SD = {s: site_data(s) for s in ("KN", "PY")}; m1 = collections.Counter(Yla); av = {s: collections.Counter(SD[s][1]) for s in SD}
B1 = transfer(m1); B2 = transfer(collections.Counter({k: min(m1[k], av["KN"][k], av["PY"][k]) for k in m1})); print(B1["verdict"], B1["transfer"]); print(B2["verdict"], B2["transfer"]); print({s: B2["sites"][s]["bins"] for s in SD})
json.dump(dict(test="Z322", unit_rate=round(H_UNIT, 3), added_per_sample=NADD, arms=out, linear_a_mix=B1, same_mix=B2), open(ROOT + "/data/z322_result.json", "w"), indent=1)
# The rates read here are those measured with certain known words (data/*_certain.json), because this test draws certain known words (Z352).
