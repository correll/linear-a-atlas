"""Z297 (data/z297_key.json): do recurring words stay with one hand? Haghia Triada against shuffled hands and matched Linear B. PYTHONHASHSEED=0."""
import os, sys, json, itertools, collections
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD
src = open(ROOT + "/analysis/net/specialisation.py").read(); g = {"__name__": "p"}; exec(compile(src[:src.index("res = {}")], "sp", "exec"), g)
LA, LB, rng, matched, profile = g["LA"], g["LB"], g["rng"], g["matched"], g["profile"]; rng.seed(297)
TA = {"SA-RA₂", "KA-PA", "A-DU", "KI-RO", "KU-RO", "PO-TO-KU-RO"}; TB = {w for w, k in GOLD.items() if k == "transaction"}
def prep(T, drop):
    inv = collections.defaultdict(list)
    for i, t in enumerate(T):
        for w in t[1] - drop: inv[w].append(i)
    return [p for w, v in sorted(inv.items()) if len(v) >= 2 for p in itertools.combinations(v, 2)], sum(len(v) >= 2 for v in inv.values())
def share(pairs, hs): return sum(hs[i] == hs[j] for i, j in pairs) / len(pairs) if pairs else float("nan")
def test(T, drop, n):
    pairs, nw = prep(T, drop); hs = [t[0] for t in T]; obs = share(pairs, hs); nu = []
    for _ in range(n):
        h2 = hs[:]; rng.shuffle(h2); nu.append(share(pairs, h2))
    return dict(tablets=len(T), hands=len(set(hs)), recurring_words=nw, pairs=len(pairs), same_hand=round(obs, 4), shuffled_mean=round(sum(nu) / n, 4), shuffled_95=round(sorted(nu)[int(.95 * n)], 4),
                excess=round(obs - sum(nu) / n, 4), p=round((sum(x >= obs for x in nu) + 1) / (n + 1), 4)) if pairs else None
HT = LA["HT"]; res = dict(haghia_triada=test(HT, TA, 2000))
for s in ("KN", "PY"):
    ex = []; sh = []
    for _ in range(200):
        M = matched(LB[s], profile(HT))
        if not M: continue
        r = test(M, TB, 200)
        if r: ex.append(r["excess"]); sh.append(r["same_hand"])
    ex.sort(); res[s] = dict(samples=len(ex), excess_mean=round(sum(ex) / len(ex), 4), excess_p5=round(ex[int(.05 * len(ex))], 4), excess_p95=round(ex[int(.95 * len(ex))], 4), same_hand_mean=round(sum(sh) / len(sh), 4)) if ex else None
e = res["haghia_triada"]["excess"]; res["P1"] = dict(holds=res["haghia_triada"]["p"] < 0.05)
res["P2"] = dict(holds=any(res[s] and res[s]["excess_p5"] <= e <= res[s]["excess_p95"] for s in ("KN", "PY")), position={s: ("below" if e < res[s]["excess_p5"] else "above" if e > res[s]["excess_p95"] else "inside") for s in ("KN", "PY") if res[s]})
_p = os.environ.get("OUT") or ROOT + "/data/z297_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
