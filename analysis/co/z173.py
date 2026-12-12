"""Z173: Z168's strongest-alternative control on Linear B. Kind of each commodity sign with a known meaning
(crop = grain/food/liquid families; animal = livestock; people; other = textile/metal/equipment), predicted (a) by the
hand lore (z162 rung L5; kind of the sign's best-scoring good), (b) by the held-out oracle lore (z172), (c) by a rule
with no lore. Rule 'la' (Z168, Linear A observables): sex share >= 0.3 -> animal, else measured share >= 0.15 -> crop,
else people. Rule 'full' (Linear B observables): sex share >= 0.3 -> animal; else commonest unit dry / liquid /
vol_small -> crop, weight -> other, count -> people. Pylos and Knossos, 250 tablets x 5 draws."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L, z159 as Z9
KIND = {"grain": "crop", "food": "crop", "liquid": "crop", "livestock": "animal", "people": "people", "textile": "other", "metal": "other", "equipment": "other"}
def lore_kinds(occ, specs, obs):
    if obs == "la":
        keep = B.MEAS; B.MEAS = ["measured", "count"]
        try: s, n, Sm = L.unary(Z9.la_occ(occ), {c: Z9.la_spec(v) for c, v in specs.items()})
        finally: B.MEAS = keep
    else: s, n, Sm = L.unary(occ, specs)
    return {x: KIND[B.PRES[n[int(np.argmax(Sm[i]))]]["family"]] for i, x in enumerate(s)}
def rule_kinds(occ, obs):
    by = collections.defaultdict(list)
    for o in occ: by[o["s"]].append(o)
    out = {}
    for s, Lx in by.items():
        sx = np.mean([o["sexed"] for o in Lx])
        if sx >= 0.3: out[s] = "animal"; continue
        if obs == "la": out[s] = "crop" if np.mean([o["meas"] != "count" for o in Lx]) >= 0.15 else "people"
        else:
            u = collections.Counter(o["meas"] for o in Lx).most_common(1)[0][0]
            out[s] = "crop" if u in ("dry", "liquid", "vol_small") else "other" if u == "weight" else "people"
    return out
if __name__ == "__main__":
    occ, ctx = B.build(); rows = []
    for site in ("Pylos", "Knossos"):
        O = [o for o in occ if o["site"] == site]; docs = sorted({o["doc"] for o in O}); R = collections.defaultdict(list)
        for seed in range(5):
            rng = random.Random(11 * 250 + seed); keep = set(rng.sample(docs, 250))
            Os = [o for o in O if o["doc"] in keep]; Src = [o for o in O if o["doc"] not in keep]
            signs = {o["s"] for o in Os if len({p["doc"] for p in Os if p["s"] == o["s"]}) >= 2}
            known = {s: KIND[B.PRES[B.gold_of(s)]["family"]] for s in signs if B.gold_of(s) in B.PRES}
            for obs in ("la", "full"):
                for name, pred in (("hand_lore", lore_kinds(Os, L.rung_specs(5, Os), obs)), ("heldout_oracle", lore_kinds(Os, L.rung_specs(6, Src), obs)), ("no_lore_rule", rule_kinds(Os, obs))):
                    R[(obs, name)].append(float(np.mean([pred.get(s) == k for s, k in known.items()])))
            R[("n_known", "")].append(len(known))
        for (obs, name), v in R.items():
            row = dict(site=site, obs=obs, method=name, kind_acc=round(float(np.mean(v)), 3)); rows.append(row); print(row, flush=True)
    json.dump(dict(rows=rows), open(B.ROOT + "/data/z173_lb_kind_vs_rule.json", "w"), indent=1)
