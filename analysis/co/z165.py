"""Z165: small-sample shrinkage (a sign seen n times gets its mean evidence scaled by n / (n + k)), chosen on Linear B,
then applied ONCE to the Linear A known-sign test of Z164. k grid {0, 2, 5, 10, 20}; selection on Linear B: lore ladder L5
(data/lore/mycenaean, z162) with Linear A-like observables (z159 'la'), 250 tablets, 5 draws, both sites, criterion = mean
of greedy exact hit and M1. Then Z164 primary arm with the chosen k."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L, z159 as Z9, z164 as A
def shrink(signs, Sm, occ, k):
    n = collections.Counter(o["s"] for o in occ); f = np.array([n[s] / (n[s] + k) if k else 1.0 for s in signs]); return Sm * f[:, None]
def lb_cell(Os, k):
    keep = B.MEAS; B.MEAS = ["measured", "count"]
    try:
        oc = Z9.la_occ(Os); s, n, Sm = L.unary(oc, {c: Z9.la_spec(v) for c, v in L.rung_specs(5, Os).items()})
    finally: B.MEAS = keep
    return L.scores(s, n, shrink(s, Sm, oc, k))
if __name__ == "__main__":
    occ, ctx = B.build(); sel = {}
    for k in (0, 2, 5, 10, 20):
        V = []
        for site in ("Pylos", "Knossos"):
            O = [o for o in occ if o["site"] == site]; docs = sorted({o["doc"] for o in O})
            for seed in range(5):
                rng = random.Random(11 * 250 + seed); keep = set(rng.sample(docs, 250)); V.append(lb_cell([o for o in O if o["doc"] in keep], k))
        sel[k] = dict(exact=float(np.mean([v[0] for v in V])), greedy=float(np.mean([v[1] for v in V])), m1=float(np.mean([v[2] for v in V])))
        sel[k]["criterion"] = (sel[k]["greedy"] + sel[k]["m1"]) / 2; print(k, sel[k], flush=True)
    kbest = max(sel, key=lambda k: sel[k]["criterion"])
    la = A.build(); s, n, Sm = A.unary(la, A.LORE, False); r = A.scores(s, n, shrink(s, Sm, la, kbest))
    rng = random.Random(165); sh = []
    for _ in range(500):
        keys = sorted(A.LORE); specs = [A.LORE[x] for x in keys]; rng.shuffle(specs); s2, n2, S2 = A.unary(la, dict(zip(keys, specs)), False); sh.append(A.scores(s2, n2, shrink(s2, S2, la, kbest)))
    r["shuffled"] = {m: {"mean": round(float(np.mean([x[m] for x in sh])), 3), "q95": round(float(np.quantile([x[m] for x in sh], .95)), 3)} for m in ("exact", "greedy", "m1")}
    out = dict(selection_on_linear_b=sel, k=kbest, linear_a=r); print(json.dumps(r, ensure_ascii=False))
    json.dump(out, open(B.ROOT + "/data/z165_shrinkage.json", "w"), indent=1, ensure_ascii=False)
