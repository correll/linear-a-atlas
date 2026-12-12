"""Z178 (plan Y1 + Y2): lore-free separability ceiling. Can the crop / liquid signs be told apart from each other by
what Linear A records about each use (measured with a fraction vs counted; size of the whole-number part, incl. none)?
Naive Bayes over the 10 (measure x size) cells, add-one smoothing, uniform prior, leave-one-document-out; balanced
accuracy over signs (chance 1/k). Null: sign labels permuted among uses (1,000). Linear A: GRA NI OLIV OLE VIN CYP
(z164.build). Linear B: the signs of wheat barley figs olives oil wine (z158, Linear A-like observables), 250 tablets
x 5 draws per site, and all tablets."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z159 as Z9, z164 as A
CELLS = [(m, s) for m in ("measured", "count") for s in ("none", "1", "2-9", "10-99", "100+")]
def feats(o): return (o["meas"], o["size"] or "none")
def bal_acc(U, labs):
    docs = sorted({u["doc"] for u in U}); signs = sorted(set(labs)); hits = collections.defaultdict(list)
    cnt = collections.defaultdict(collections.Counter); tot = collections.Counter()
    for u, l in zip(U, labs): cnt[l][feats(u)] += 1; tot[l] += 1
    bydoc = collections.defaultdict(list)
    for u, l in zip(U, labs): bydoc[u["doc"]].append((feats(u), l))
    for d, items in bydoc.items():
        loc = collections.defaultdict(collections.Counter); lt = collections.Counter()
        for f, l in items: loc[l][f] += 1; lt[l] += 1
        for f, l in items:
            sc = {s: np.log((cnt[s][f] - loc[s][f] + 1) / (tot[s] - lt[s] + len(CELLS))) for s in signs}
            hits[l].append(max(sc, key=sc.get) == l)
    return float(np.mean([np.mean(v) for v in hits.values()])), len(signs)
def test(U, rng, nperm=1000):
    labs = [u["s"] for u in U]; obs, k = bal_acc(U, labs); null = []
    for _ in range(nperm):
        p = labs[:]; rng.shuffle(p); null.append(bal_acc(U, p)[0])
    return dict(bal_acc=round(obs, 3), chance=round(1 / k, 3), k=k, n_uses=len(U), null_q95=round(float(np.quantile(null, .95)), 3), p=(sum(x >= obs for x in null) + 1) / (nperm + 1))
if __name__ == "__main__":
    out = {}; rng = random.Random(178)
    la = [o for o in A.build() if o["s"] in ("GRA", "NI", "OLIV", "OLE", "VIN", "CYP")]
    out["Linear A"] = test(la, rng); print("Linear A", out["Linear A"], flush=True)
    occ, ctx = B.build(); crops = {"wheat", "barley", "figs", "olives", "oil", "wine"}
    for site in ("Pylos", "Knossos"):
        O = [o for o in Z9.la_occ([o for o in occ if o["site"] == site]) if B.gold_of(o["s"]) in crops]
        O = [dict(o, s=B.gold_of(o["s"])) for o in O]   # one label per good (several signs may write one good)
        out[f"{site}_all"] = test(O, rng, 300); print(site, "all", out[f"{site}_all"], flush=True)
        docs = sorted({o["doc"] for o in occ if o["site"] == site}); V = []
        for seed in range(5):
            r2 = random.Random(11 * 250 + seed); keep = set(r2.sample(docs, 250)); V.append(test([o for o in O if o["doc"] in keep], rng, 300))
        out[f"{site}_250"] = {k: round(float(np.mean([v[k] for v in V])), 3) for k in ("bal_acc", "chance", "null_q95", "p", "n_uses")}
        out[f"{site}_250"]["draws_passing"] = sum(v["bal_acc"] > v["null_q95"] and v["bal_acc"] >= 0.30 for v in V); print(site, "250", out[f"{site}_250"], flush=True)
    json.dump(out, open(B.ROOT + "/data/z178_crop_separability.json", "w"), indent=1)
