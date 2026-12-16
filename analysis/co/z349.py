"""Z349 (key data/z349_key.json): do findspots keep to their goods? The question on departments without any attribution of
hands. Run in a scratch copy. Writes data/z349_result.json. 'dry' prints only the sizes."""
import os, sys, re, json, random, collections, io, contextlib
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/net"); sys.path.insert(0, ROOT + "/analysis/co"); DRY = "dry" in sys.argv; sys.argv = ["z349", "dry"]
with contextlib.redirect_stdout(io.StringIO()): import goods_by_hand as G, z347 as F
g = G.g; N = 10000; NS = 100000; r3 = lambda x: round(float(x), 4)
def pylos(d):   # one room only; fragments joined from two places are left out
    s = (d.meta.findspot or "").split(",")[-1].split(" — ")[0].strip(); return s if re.fullmatch(r"Room \d+", s) else None
def knossos(d): s = (d.meta.findspot or "").split(",")[-1].split(":")[0].strip(); return s if re.fullmatch(r"[A-Z]\d*", s) else None
take = lambda c, keep, f: sorted((t for t in g["tablets"](c, keep, f) if t[2]), key=G.key); size = lambda T: collections.Counter(t[0] for t in T)
HT = take("lineara", lambda d: d.id.startswith("HT") and g["tab_kind"](d), lambda d: (d.meta.findspot or "").strip() or None); HT = [t for t in HT if size(HT)[t[0]] >= 2]; prof = g["profile"](HT)
LB = {"PY": take("damos", lambda d: d.id.startswith("PY"), pylos), "KN": take("damos", lambda d: d.id.startswith("KN"), knossos)}; out = dict(test="Z349", samples=N, haghia_triada=dict(tablets=len(HT), findspots=dict(size(HT).most_common())), archives={}, verdict={})
if DRY: print("HT", prof, size(HT)); [print(s, len(T), size(T).most_common(12)) for s, T in LB.items()]; sys.exit()
def shuffled(T, prep):
    M, h, iu = prep(T); k = G.kap(M, h, iu); rg = np.random.default_rng(349); z = np.array([G.kap(M, rg.permutation(h), iu) for _ in range(NS)]); return r3(k), round(float((1 + (z >= k - 1e-12).sum()) / (1 + NS)), 5)
W = dict(sets=(F.agree, F.prep), one_class=(G.agree, G.prep))
for n, (a, p) in W.items(): k, q = shuffled(HT, p); out["haghia_triada"][n] = dict(agreement=k, shuffled_p=q)
for s, T in LB.items():
    e = out["archives"][s] = dict(tablets=len(T), findspots=len(size(T)))
    for n, (a, p) in W.items():
        g["rng"] = random.Random(f"Z349 {s} {n}"); v = np.array([a(g["matched" if s == "KN" else "matched_relaxed"](T, prof)) for _ in range(N)]); k = out["haghia_triada"][n]["agreement"]
        e[n] = dict(mean=r3(v.mean()), p5=r3(np.percentile(v, 5)), p95=r3(np.percentile(v, 95)), at_or_below_haghia_triada=int((v <= k).sum()))
    out["verdict"][s] = "CONTRAST SHOWN" if out["haghia_triada"]["sets"]["agreement"] < e["sets"]["p5"] else "NOT SHOWN"
json.dump(out, open(ROOT + "/data/z349_result.json", "w"), indent=1); print(json.dumps(out))
