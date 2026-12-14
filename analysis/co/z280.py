"""Z280 (data/z280_key.json): Haghia Triada vs the Mycenae houses at a common hand profile. PYTHONHASHSEED=0."""
import os, json, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/net/specialisation.py").read(); g = {"__name__": "p"}; exec(compile(src[:src.index("res = {}")], "sp", "exec"), g)
LA, LB, profile, relaxed, kappa, rng, tablets, _fs = g["LA"], g["LB"], g["profile"], g["matched_relaxed"], g["kappa_goods"], g["rng"], g["tablets"], g["_fs"]
rng.seed(280)
HT = [t for t in LA["HT"] if t[2]]; MY = [t for t in LB["MY"] if t[2]]
prof = [min(a, b) for a, b in zip(profile(HT), profile(MY))]
N = 2000; h = []; m = []
for _ in range(N):
    a = kappa(relaxed(HT, prof), 20); b = kappa(relaxed(MY, prof), 20)
    if a == a and b == b: h.append(a); m.append(b)
h = np.array(h); m = np.array(m)
S = lambda v: dict(mean=round(float(v.mean()), 3), p5=round(float(np.percentile(v, 5)), 3), p95=round(float(np.percentile(v, 95)), 3))
k_my = kappa(MY, 200); hs = [t[0] for t in MY]; ge = 0
for _ in range(1000):
    rng.shuffle(hs); ge += kappa([(x, t[1], t[2]) for x, t in zip(hs, MY)], 10) >= k_my
res = dict(common_profile=prof, tablets=sum(prof), draws=len(h), HT=S(h), MY=S(m), share_HT_at_or_above_MY=round(float(np.mean(h >= m)), 4),
           MY_whole=dict(tablets=len(MY), hands=len(profile(MY)), kappa=round(float(k_my), 3), p_shuffled_hands=round((1 + ge) / 1001, 4)))
OM = [t for t in tablets("damos", lambda d: d.id.startswith("MY") and "Oil Merchant" in (d.meta.findspot or ""), lambda d: d.meta.scribe.replace("?", "").strip() or None) if t[2]]
c = collections.Counter(t[0] for t in OM); OM = [t for t in OM if c[t[0]] >= 2]
res["oil_merchant"] = dict(tablets=len(OM), hands=len({t[0] for t in OM}), profile=profile(OM), classes=collections.Counter(x for t in OM for x in t[2]).most_common(),
                           kappa=round(float(kappa(OM, 200)), 3) if len(OM) >= 10 and len({t[0] for t in OM}) >= 3 else None)
res["P1"] = dict(holds=bool(res["share_HT_at_or_above_MY"] < 0.05))
res["P2"] = dict(testable=res["oil_merchant"]["kappa"] is not None, holds=bool(res["oil_merchant"]["kappa"] is not None and res["oil_merchant"]["kappa"] > res["HT"]["p95"]))
_p = ROOT + "/data/z280_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]   # keep the written reading on a rebuild
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1))
