"""Z296 (data/z296_key.json): same-hand agreement on transaction terms, Haghia Triada against shuffled hands and matched Linear B. PYTHONHASHSEED=0."""
import os, sys, json, collections
ROOT = os.environ["ATLAS_ROOT"]; N = int(os.environ.get("NSH", 2000)); sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
src = open(ROOT + "/analysis/net/specialisation.py").read(); g = {"__name__": "p"}; exec(compile(src[:src.index("res = {}")], "sp", "exec"), g)
LA, LB, kappa, rng, matched, profile = g["LA"], g["LB"], g["kappa_goods"], g["rng"], g["matched"], g["profile"]; rng.seed(296)
TA = {"SA-RA₂", "KA-PA", "A-DU", "KI-RO", "KU-RO", "PO-TO-KU-RO"}; TB = {w for w, k in GOLD.items() if k == "transaction"}
terms = lambda T, S: [(t[0], t[1], frozenset(t[1] & S)) for t in T if t[1] & S]
def test(T):
    k = kappa(T, 2000); hs = [t[0] for t in T]; ge = 0; nu = []
    for _ in range(N):
        rng.shuffle(hs); v = kappa([(h, t[1], t[2]) for h, t in zip(hs, T)], 20); nu.append(v); ge += (v == v and v >= k)
    nu = sorted(x for x in nu if x == x)
    return dict(tablets=len(T), hands=len({t[0] for t in T}), profile=profile(T), kappa=round(float(k), 3), null_mean=round(float(sum(nu) / len(nu)), 3), null_95=round(float(nu[int(.95 * len(nu))]), 3), p=round((1 + ge) / (N + 1), 4))
HT = terms(LA["HT"], TA); res = dict(haghia_triada=test(HT), haghia_triada_no_totals=test(terms(LA["HT"], {"SA-RA₂", "KA-PA", "A-DU"})), linear_b_terms=sorted(TB))
res["haghia_triada"]["by_hand"] = {h: dict(collections.Counter(w for t in HT if t[0] == h for w in t[2])) for h in sorted({t[0] for t in HT})}
for s in ("KN", "PY"):
    T = terms(LB[s], TB); vals = []
    for _ in range(200):
        M = matched(T, profile(HT))
        if M: vals.append(kappa(M, 20))
    vals = sorted(v for v in vals if v == v)
    res[s] = dict(term_tablets=len(T), hands=len({t[0] for t in T}), samples=len(vals), mean=round(sum(vals) / len(vals), 3) if vals else None, p5=round(vals[int(.05 * len(vals))], 3) if vals else None, p95=round(vals[int(.95 * len(vals))], 3) if vals else None,
                  unmatched_all_hands=round(float(kappa(T, 50)), 3))
res["P1"] = dict(holds=res["haghia_triada"]["p"] < 0.05); k = res["haghia_triada"]["kappa"]
res["P2"] = dict(holds=all(res[s]["p5"] is not None and k < res[s]["p5"] for s in ("KN", "PY")))
_p = os.environ.get("OUT") or ROOT + "/data/z296_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
