"""Z312 (key data/z312_key.json): calibration on Linear B of the evidence store's combinations usage + list, usage +
unit list, and all three, with the store's own rule and rates. Writes data/z312_result.json."""
import os, sys, json, random, collections, math
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; os.environ["NOLEN"] = "1"; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
J = lambda f: json.load(open(ROOT + "/data/" + f + ".json"))
import kind_calibration as KC
src = open(ROOT + "/analysis/list_calibration.py").read(); g = {"__name__": "x", "ROOT": ROOT, "__file__": ROOT + "/analysis/list_calibration.py"}
exec(src[:src.index("out = {")], g)
propagate, strength, GM = g["propagate"], g["strength"], g["GM"]
import unit_lists as U
keep = lambda i: i[:2] in ("KN", "PY")
il, _ = U.scan("damos", keep)
LC = J("list_calibration_certain")["Linear B, 42 known neighbours (30 draws)"]; XE = J("x2e_fine_outside_certain")
ub = J("kind_calibration_nolen")["results"]["Linear B, subsets of Linear A's size and mix"]["bins"]
def calp(s):
    for b, x in ub.items():
        lo, hi = map(float, b.split("-"))
        if lo <= s < hi or (hi == 1.0 and s >= lo): return x["accuracy"]
_u = J("unit_lists_step25_handkey")["Linear B"]["in_unit_lists"]; H_UNIT = (_u["kinds"].get("person", 0) + _u["kinds"].get("title", 0)) / _u["words"]
KINDS = ["person", "place", "transaction", "religious", "other"]; K4 = KC.K4
def store(rows):
    ll = {k: 0.0 for k in KINDS}
    for kind, h in rows:
        h = min(max(h, .01), .99); kind = kind if kind in KINDS else "other"
        for k in KINDS: ll[k] += math.log(h if k == kind else (1 - h) / 4)
    m = max(ll.values()); p = {k: math.exp(v - m) for k, v in ll.items()}; z = sum(p.values()); b = max(KINDS, key=lambda k: p[k]); return b, p[b] / z
Fb, Yb, Wb = KC.lb_data(); LAB = dict(zip(Wb, Yb)); Fla, Yla, Wla = KC.la_data(); mix = collections.Counter(Yla)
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
    known = dict(random.Random(s).sample(sorted(GM.items()), 42)); near = propagate("damos", keep, known)
    for w in sorted(use):
        if w in known: continue
        uk, us = use[w]; rows = [(uk, calp(us))]; v = near.get(w); ul = w in il; lk = None
        if v:
            lk, st = strength(v); h = LC[st]["accuracy"]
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
out["units_file"] = "data/z312_units.json"
json.dump({a: [[x[0], round(x[1], 4), bool(x[2]), x[3], x[4], x[6]] for x in v] for a, v in units.items()}, open(ROOT + "/data/z312_units.json", "w"))
json.dump(dict(test="Z312", unit_rate=round(H_UNIT, 3), arms=out), open(ROOT + "/data/z312_result.json", "w"), indent=1)
# The rates read here are those measured with certain known words (data/*_certain.json), because this test draws certain known words (Z352).
