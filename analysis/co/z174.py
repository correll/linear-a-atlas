"""Z174: confirmatory replication of Z173's post-hoc finding on Linear B archives not used before: Thebes (304 tablets)
and the Argolid (Mycenae + Tiryns, 104 tablets), all tablets. Kind accuracy over commodity signs with a known meaning,
hand lore (z162 L5) vs the no-lore rule, Linear A-like observables ('la'); primary = crop / animal / people signs only,
secondary = all kinds."""
import os, sys, json, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z162 as L, z173 as T
if __name__ == "__main__":
    occ, ctx = B.build(sites=("Thebes", "Mycenae", "Tiryns")); out = {}
    for name, sites in (("Thebes", {"Thebes"}), ("Argolid", {"Mycenae", "Tiryns"})):
        Os = [o for o in occ if o["site"] in sites]
        signs = {s for s, n in collections.Counter((o["s"], o["doc"]) for o in Os).keys() if True}
        dc = collections.defaultdict(set)
        for o in Os: dc[o["s"]].add(o["doc"])
        signs = {s for s, d in dc.items() if len(d) >= 2}
        allk = {s: T.KIND[B.PRES[B.gold_of(s)]["family"]] for s in signs if B.gold_of(s) in B.PRES}
        prim = {s: k for s, k in allk.items() if k != "other"}
        lk = T.lore_kinds(Os, L.rung_specs(5, Os), "la"); rk = T.rule_kinds(Os, "la")
        res = {}
        for lab, known in (("primary_crop_animal_people", prim), ("secondary_all_kinds", allk)):
            res[lab] = dict(n=len(known), hand_lore=round(float(np.mean([lk.get(s) == k for s, k in known.items()])), 3) if known else None,
                            no_lore_rule=round(float(np.mean([rk.get(s) == k for s, k in known.items()])), 3) if known else None)
        res["detail"] = {s: dict(truth=k, lore=lk.get(s), rule=rk.get(s)) for s, k in allk.items()}
        res["documents"] = len({o["doc"] for o in Os}); out[name] = res
        print(name, {k: v for k, v in res.items() if k != "detail"}, flush=True)
    json.dump(out, open(B.ROOT + "/data/z174_kind_replication.json", "w"), indent=1)
