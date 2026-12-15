"""Z319 (key data/z319_key.json): Z318 with the same mix of classes drawn at both sites.
Writes data/z319_result.json."""
import os, sys, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean, kind_calibration as KC
from lb_gold import GOLD
K4 = KC.K4
src = open(ROOT + "/analysis/roles3_lb.py").read(); g = {"__name__": "x"}
exec(src[:src.index("lab = {w: k")], g)
lab = {w: k for k, L in sorted(g["LAB"].items()) for w in L}
for w, k in sorted(GOLD.items()):
    k = "transaction" if k == "function" else k
    if k in K4: lab.setdefault(w, k)
_, Yla, _ = KC.la_data(); mix = collections.Counter(Yla)
def site_data(site):
    st = collections.defaultdict(lambda: dict(n=0, num=0, log=0, first=0, last=0, ones=0, nums=0))
    for d in aegean.load("damos"):
        if d.id[:2] != site: continue
        toks = [t for t in d.tokens if t.kind.value != "separator"]; wi = [i for i, t in enumerate(toks) if t.kind.value == "word"]
        for i in wi:
            w = toks[i].text
            if w not in lab: continue
            s = st[w]; s["n"] += 1; nx = toks[i + 1] if i + 1 < len(toks) else None
            if nx is not None and nx.kind.value == "numeral": s["num"] += 1; s["nums"] += 1; s["ones"] += nx.text == "1"
            if nx is not None and nx.kind.value == "logogram": s["log"] += 1
            s["first"] += i == wi[0]; s["last"] += i == wi[-1]
    def feat(w):
        s = st[w]; n = max(s["n"], 1)
        return [s["num"] / n, s["log"] / n, s["first"] / n, s["last"] / n, s["ones"] / max(s["nums"], 1), min(w.count("-") + 1, 6) / 6]
    W = sorted(w for w in lab if st[w]["n"] >= 3)
    return np.array([feat(w) for w in W]), [lab[w] for w in W], W
def binof(s):
    for lo, hi in KC.BINS:
        if lo <= s < hi: return f"{lo:.1f}-{min(hi, 1):.1f}"
_av = {site: collections.Counter(site_data(site)[1]) for site in ("KN", "PY")}
mix = collections.Counter({k: min(mix[k], _av["KN"][k], _av["PY"][k]) for k in mix})
rng = np.random.default_rng(4); res = {}; cases = {}
for site in ("KN", "PY"):
    F, Y, W = site_data(site); by = collections.defaultdict(list)
    for i, k in enumerate(Y): by[k].append(i)
    rows = []
    for s in range(30):
        r = random.Random(100 + s); idx = [i for k in sorted(mix) for i in r.sample(by[k], min(mix[k], len(by[k])))]
        rows += [(binof(a), b) for a, b, _ in KC.loo_ensemble(F[idx], [Y[i] for i in idx], 100, rng)]
        print(site, "draw", s, len(rows), flush=True)
    cases[site] = rows; bins = {}
    for b in sorted({x for x, _ in rows}):
        v = [c for x, c in rows if x == b]; bins[b] = dict(cases=len(v), right=round(float(np.mean(v)), 3))
    res[site] = dict(words_per_class={k: len(v) for k, v in sorted(by.items())}, linear_a_mix=dict(sorted(mix.items())), cases=len(rows),
                     right=round(float(np.mean([c for _, c in rows])), 3), bins=bins)
tr = {}
for a, b in (("KN", "PY"), ("PY", "KN")):
    ok = {x: v["right"] for x, v in res[a]["bins"].items() if v["cases"] >= 30}
    use = [(ok[x], c) for x, c in cases[b] if x in ok]
    tr[a + "->" + b] = dict(cases=len(use), dropped=len(cases[b]) - len(use), stated=round(float(np.mean([u[0] for u in use])), 3),
                            observed=round(float(np.mean([u[1] for u in use])), 3))
    tr[a + "->" + b]["gap"] = round(abs(tr[a + "->" + b]["stated"] - tr[a + "->" + b]["observed"]), 3)
gaps = [v["gap"] for v in tr.values()]
verdict = "TRANSFERS" if max(gaps) <= 0.10 else "FAILS" if max(gaps) > 0.20 else "PARTLY"
json.dump(dict(test="Z319", sites=res, transfer=tr, verdict=verdict), open(ROOT + "/data/z319_result.json", "w"), indent=1)
print(verdict, tr); print({s: res[s]["bins"] for s in res})
