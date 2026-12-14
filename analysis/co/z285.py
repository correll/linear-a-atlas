"""Z285 (data/z285_key.json): Haghia Triada same-hand agreement on goods against shuffled hands. PYTHONHASHSEED=0."""
import os, json, collections
ROOT = os.environ["ATLAS_ROOT"]; N = int(os.environ.get("NSH", 2000))
src = open(ROOT + "/analysis/net/specialisation.py").read(); g = {"__name__": "p"}; exec(compile(src[:src.index("res = {}")], "sp", "exec"), g)
LA, kappa, rng = g["LA"], g["kappa_goods"], g["rng"]; rng.seed(285)
HT = [t for t in LA["HT"] if t[2]]
def test(T):
    k = kappa(T, 2000); hs = [t[0] for t in T]; ge = 0; nu = []
    for _ in range(N):
        rng.shuffle(hs); v = kappa([(h, t[1], t[2]) for h, t in zip(hs, T)], 20); nu.append(v); ge += (v == v and v >= k)
    nu = sorted(x for x in nu if x == x)
    return dict(tablets=len(T), hands=len({t[0] for t in T}), kappa=round(float(k), 3), null_mean=round(float(sum(nu) / len(nu)), 3), null_95=round(float(nu[int(.95 * len(nu))]), 3), p=round((1 + ge) / (N + 1), 4))
big = [h for h, _ in collections.Counter(t[0] for t in HT).most_common(7)]
res = dict(all_hands=test(HT), without={h: test([t for t in HT if t[0] != h]) for h in big})
res["P1"] = dict(holds=res["all_hands"]["p"] < 0.05); res["P2"] = dict(holds=res["without"].get("HT Scribe 9", {}).get("p", 0) > 0.05)
_p = os.environ.get("OUT") or ROOT + "/data/z285_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res))
