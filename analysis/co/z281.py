"""Z281 (data/z281_key.json, post hoc): same-hand agreement on Haghia Triada tablets with a total. PYTHONHASHSEED=0."""
import os, json, collections
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/net/specialisation.py").read(); g = {"__name__": "p"}; exec(compile(src[:src.index("res = {}")], "sp", "exec"), g)
LA, profile, kappa, rng = g["LA"], g["profile"], g["kappa_goods"], g["rng"]; rng.seed(281)
HTg = [t for t in LA["HT"] if t[2]]; K = [t for t in HTg if "KU-RO" in t[1]]
def test(T, n=10000):
    k = kappa(T, 2000); hs = [t[0] for t in T]; ge = 0
    for _ in range(n):
        rng.shuffle(hs); v = kappa([(h, t[1], t[2]) for h, t in zip(hs, T)], 20); ge += (v == v and v >= k)
    return dict(tablets=len(T), hands=len(profile(T)), kappa=round(float(k), 2), p_shuffled_hands=round((1 + ge) / (n + 1), 4))
big = collections.Counter(t[0] for t in K).most_common(1)[0][0]
res = dict(with_total=test(K), with_total_without_that_hand=test([t for t in K if t[0] != big]), hand=big,
           hand_tablets_with_total=[sorted(t[2]) for t in K if t[0] == big], hand_all_tablets_with_goods=[sorted(t[2]) for t in HTg if t[0] == big],
           without_total=dict(tablets=len(HTg) - len(K), kappa=round(float(kappa([t for t in HTg if "KU-RO" not in t[1]], 2000)), 2)))
res["hand_people_share"] = round(sum("people" in x for x in res["hand_all_tablets_with_goods"]) / len(res["hand_all_tablets_with_goods"]), 2)
_p = ROOT + "/data/z281_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]   # keep the written reading on a rebuild
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1))
