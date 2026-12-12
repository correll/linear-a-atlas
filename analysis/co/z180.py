"""Z180: threshold sensitivity of the no-lore kind rule (Z168 / Z179). Fraction threshold f in {0.05, 0.10, 0.15, 0.20,
0.30}, sex threshold x in {0.2, 0.3, 0.5}. For each pair: Linear A known-sign kind accuracy (11 signs); Linear B
crop/animal/people kind accuracy at Pylos and Knossos (250 tablets x 5, Linear A-like observables, as Z173 post hoc);
share of the 26 unknown Linear A signs (Z179) whose kind differs from the (0.15, 0.3) list."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z164 as A, z173 as T
KA = {"grain": "crop", "food": "crop", "liquid": "crop", "aromatic": "crop", "livestock": "animal", "people": "people"}
def rule(occ, f, x, meas_is=lambda o: o["meas"] == "measured"):
    by = collections.defaultdict(list)
    for o in occ: by[o["s"]].append(o)
    return {s: "animal" if np.mean([o["sexed"] for o in L]) >= x else "crop" if np.mean([meas_is(o) for o in L]) >= f else "people" for s, L in by.items()}
if __name__ == "__main__":
    la = A.build(); z179 = json.load(open(B.ROOT + "/data/z179_la_sign_kinds.json"))
    unk = [r["sign"] for r in z179["signs"] if r["status"] == "unknown"]; base = {r["sign"]: r["kind"] for r in z179["signs"]}
    knownA = {s: KA[A.LORE[g]["family"]] for s, g in A.GOLD.items() if any(o["s"] == s for o in la)}
    occ, ctx = B.build(); cells = {}
    for site in ("Pylos", "Knossos"):
        O = [o for o in occ if o["site"] == site]; docs = sorted({o["doc"] for o in O}); cells[site] = []
        for seed in range(5):
            rng = random.Random(11 * 250 + seed); keep = set(rng.sample(docs, 250)); Os = [o for o in O if o["doc"] in keep]
            dc = collections.defaultdict(set)
            for o in Os: dc[o["s"]].add(o["doc"])
            kn = {s: T.KIND[B.PRES[B.gold_of(s)]["family"]] for s, d in dc.items() if len(d) >= 2 and B.gold_of(s) in B.PRES}
            cells[site].append((Os, {s: k for s, k in kn.items() if k != "other"}))
    rows = []
    for f in (0.05, 0.10, 0.15, 0.20, 0.30):
        for x in (0.2, 0.3, 0.5):
            ra = rule(la, f, x); row = dict(f=f, x=x, linear_a_known=round(float(np.mean([ra[s] == k for s, k in knownA.items()])), 3),
                                            unknown_changed=round(float(np.mean([ra[s] != base[s] for s in unk])), 3))
            for site, C in cells.items():
                row[site] = round(float(np.mean([np.mean([rule(Os, f, x, lambda o: o["meas"] != "count")[s] == k for s, k in kn.items()]) for Os, kn in C])), 3)
            rows.append(row); print(row, flush=True)
    json.dump(dict(rows=rows), open(B.ROOT + "/data/z180_rule_thresholds.json", "w"), indent=1)
