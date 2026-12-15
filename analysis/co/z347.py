"""Z347 (key data/z347_key.json): hands and goods with tablets that list several kinds of goods treated fairly. Run in a
scratch copy. Writes data/z347_result.json. 'dry' prints only the sizes."""
import os, sys, json, random, collections, io, contextlib
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis/net")
with contextlib.redirect_stdout(io.StringIO()): import goods_by_hand as G
g = G.g; N = 10000; NS = 100000; r3 = lambda x: round(float(x), 4); pairs = lambda T: sum(v * (v - 1) // 2 for v in collections.Counter(t[0] for t in T).values())
def prep(T):   # equal lists score 1
    C = sorted({c for t in T for c in t[2]}); P = np.array([[(c in t[2]) / len(t[2]) ** .5 for c in C] for t in T]); iu = np.triu_indices(len(T), 1)
    return (P @ P.T)[iu], np.unique([t[0] for t in T], return_inverse=True)[1], iu
agree = lambda T: G.kap(*prep(T)); good = lambda T: sorted((t for t in T if t[2]), key=G.key)
KEEP = dict(sets=lambda t: True, single=lambda t: len(t[2]) == 1, mixed=lambda t: len(t[2]) > 1); HT, LB = good(g["LA"]["HT"]), {s: good(g["LB"][s]) for s in ("PY", "KN")}
assert all(len(t[2]) > 1 or prep([t, t])[0][0] == 1 for t in HT); out = dict(test="Z347", samples=N, classes_per_tablet={s: r3(np.mean([len(t[2]) for t in T])) for s, T in dict(HT=HT, **LB).items()}, comparisons={})
for name, keep in KEEP.items():
    H = [t for t in HT if keep(t)]; prof = g["profile"](H); e = dict(haghia_triada=dict(tablets=len(H), hands=len(prof), same_hand_pairs=pairs(H)), archives={}, verdict={})
    if "dry" not in sys.argv:
        k = agree(H); M, h, iu = prep(H); rg = np.random.default_rng(347); z = np.array([G.kap(M, rg.permutation(h), iu) for _ in range(NS)]); e["haghia_triada"].update(agreement=r3(k), shuffled_p=round(float((1 + (z >= k - 1e-12).sum()) / (1 + NS)), 4))
    for s, T in LB.items():
        L = [t for t in T if keep(t)]; c = collections.Counter(t[0] for t in L); a = dict(tablets=len(L), scribes=len(c), scribes_with_two=sum(v > 1 for v in c.values())); e["archives"][s] = a
        if "dry" in sys.argv: continue
        g["rng"] = random.Random(f"Z347 {name} {s}"); f = g["matched_relaxed" if name == "mixed" else "matched"]; v = np.array([agree(f(L, prof)) for _ in range(N)])
        a.update(mean=r3(v.mean()), p5=r3(np.percentile(v, 5)), p95=r3(np.percentile(v, 95)), at_or_below_haghia_triada=int((v <= k).sum())); e["verdict"][s] = "CONTRAST REMAINS" if k < np.percentile(v, 5) else "NOT SHOWN"
    out["comparisons"][name] = e; print(name, json.dumps(e), flush=True)
if "dry" not in sys.argv: json.dump(out, open(ROOT + "/data/z347_result.json", "w"), indent=1); print(out["classes_per_tablet"])
