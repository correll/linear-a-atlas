"""Z175: within-kind choice - the owner's question in its sharpest form ('oil rather than wine'). For each known
commodity sign, the lore's best good (row argmax). Split: P(kind right) and P(good right | kind right), against chance
within the kind (1 / number of lore goods of that kind, averaged over the signs). Linear B: Pylos and Knossos, 250
tablets x 5 draws, hand lore (L5) and held-out oracle (z172), observables 'la' and 'full'. Linear A: Z165 set-up (Minoan
lore, size lists, no abundance), the 11 known signs."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L, z159 as Z9, z173 as T, z164 as A, z166 as LA
def lb_best(occ, specs, obs):
    if obs == "la":
        keep = B.MEAS; B.MEAS = ["measured", "count"]
        try: s, n, Sm = L.unary(Z9.la_occ(occ), {c: Z9.la_spec(v) for c, v in specs.items()})
        finally: B.MEAS = keep
    else: s, n, Sm = L.unary(occ, specs)
    return {x: n[int(np.argmax(Sm[i]))] for i, x in enumerate(s)}
def split(best, truth, kind_of, kind_size):
    kr = [s for s in truth if kind_of(best.get(s)) == kind_of(truth[s])]
    return dict(n=len(truth), kind_right=len(kr) / len(truth), good_given_kind=(np.mean([best[s] == truth[s] for s in kr]) if kr else float("nan")),
                chance_given_kind=(np.mean([1 / kind_size[kind_of(truth[s])] for s in kr]) if kr else float("nan")), exact=np.mean([best.get(s) == truth[s] for s in truth]))
if __name__ == "__main__":
    out = []
    kof = lambda g: T.KIND[B.PRES[g]["family"]] if g in B.PRES else None
    ksz = collections.Counter(T.KIND[v["family"]] for v in B.PRES.values())
    occ, ctx = B.build()
    for site in ("Pylos", "Knossos"):
        O = [o for o in occ if o["site"] == site]; docs = sorted({o["doc"] for o in O}); R = collections.defaultdict(list)
        for seed in range(5):
            rng = random.Random(11 * 250 + seed); keep = set(rng.sample(docs, 250)); Os = [o for o in O if o["doc"] in keep]; Src = [o for o in O if o["doc"] not in keep]
            dc = collections.defaultdict(set)
            for o in Os: dc[o["s"]].add(o["doc"])
            truth = {s: B.gold_of(s) for s, d in dc.items() if len(d) >= 2 and B.gold_of(s) in B.PRES}
            for lore, sp in (("hand", L.rung_specs(5, Os)), ("heldout_oracle", L.rung_specs(6, Src))):
                for obs in ("la", "full"): R[(lore, obs)].append(split(lb_best(Os, sp, obs), truth, kof, ksz))
        for (lore, obs), V in R.items():
            row = dict(script="Linear B", site=site, lore=lore, obs=obs, **{k: round(float(np.nanmean([v[k] for v in V])), 3) for k in ("n", "kind_right", "good_given_kind", "chance_given_kind", "exact")})
            out.append(row); print(row, flush=True)
    KA = {"grain": "crop", "food": "crop", "liquid": "crop", "aromatic": "crop", "livestock": "animal", "people": "people"}
    kofa = lambda g: KA.get(A.LORE[g]["family"], "other") if g in A.LORE else None
    kszA = collections.Counter(KA.get(v["family"], "other") for v in A.LORE.values())
    la = A.build(); s, n, Sm = LA.unary(la, LA.specs(3)); best = {x: n[int(np.argmax(Sm[i]))] for i, x in enumerate(s)}
    truth = {x: g for x, g in A.GOLD.items() if x in best}
    r = split(best, truth, kofa, kszA); row = dict(script="Linear A", site="all", lore="minoan_Z165", obs="la", **{k: round(float(v), 3) for k, v in r.items()}); out.append(row); print(row)
    json.dump(dict(rows=out), open(B.ROOT + "/data/z175_within_kind.json", "w"), indent=1)
