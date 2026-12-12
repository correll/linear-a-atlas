"""Z177: with Linear A-like observables (measured vs counted collapses L1 = L2), which detail carries the within-kind
choice: sizes or sex marks? Hand lore versions: L1 (measured/counted), L1 + sex, L3 (L1 + sizes), L4 (+ sizes + sex).
Within-kind rate / chance (z175.split). Pylos and Knossos, 250 tablets x 5 draws."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L, z173 as T, z175 as W
def l1_sex(Os):
    sp = L.rung_specs(1, Os)
    for c in sp: sp[c]["sexed"] = B.PRES[c]["sexed"]
    return sp
if __name__ == "__main__":
    kof = lambda g: T.KIND[B.PRES[g]["family"]] if g in B.PRES else None
    ksz = collections.Counter(T.KIND[v["family"]] for v in B.PRES.values())
    occ, ctx = B.build(); out = []
    for site in ("Pylos", "Knossos"):
        O = [o for o in occ if o["site"] == site]; docs = sorted({o["doc"] for o in O}); R = collections.defaultdict(list)
        for seed in range(5):
            rng = random.Random(11 * 250 + seed); keep = set(rng.sample(docs, 250)); Os = [o for o in O if o["doc"] in keep]
            dc = collections.defaultdict(set)
            for o in Os: dc[o["s"]].add(o["doc"])
            truth = {s: B.gold_of(s) for s, d in dc.items() if len(d) >= 2 and B.gold_of(s) in B.PRES}
            for name, sp in (("L1", L.rung_specs(1, Os)), ("L1_sex", l1_sex(Os)), ("L3_sizes", L.rung_specs(3, Os)), ("L4_sizes_sex", L.rung_specs(4, Os))):
                R[name].append(W.split(W.lb_best(Os, sp, "la"), truth, kof, ksz))
        for name, V in R.items():
            row = dict(site=site, lore=name, **{k: round(float(np.nanmean([v[k] for v in V])), 3) for k in ("kind_right", "good_given_kind", "chance_given_kind", "exact")})
            row["ratio"] = round(row["good_given_kind"] / row["chance_given_kind"], 2); out.append(row); print(row, flush=True)
    json.dump(dict(rows=out), open(B.ROOT + "/data/z177_within_kind_sizes_sex.json", "w"), indent=1)
