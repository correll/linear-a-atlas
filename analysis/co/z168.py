"""Z168: is the kind-level signal left by Z167 more than a trivial format rule? For each Linear A sign with a secure
Linear B meaning (z164.GOLD), predict its KIND (crop = grain/food/liquid/aromatic families; animal = livestock;
people) (a) from the lore: kind of the best-scoring good for that sign (Z165 score, shrinkage k = 20), on the Z165 lore
and on 300 perturbed size lists (z167 scheme); (b) by a rule needing no lore: share of uses with a sex mark >= 0.3 ->
animal, else share measured (fraction) >= 0.15 -> crop, else people. Kind accuracy over the known signs."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z164 as A, z165 as K, z166 as L
KIND = {"grain": "crop", "food": "crop", "liquid": "crop", "aromatic": "crop", "livestock": "animal", "people": "people"}
def lore_kinds(occ, sp):
    s, n, Sm = L.unary(occ, sp); S = K.shrink(s, Sm, occ, 20)
    return {x: KIND.get(A.LORE[n[int(np.argmax(S[i]))]]["family"], "other") for i, x in enumerate(s)}
def rule_kinds(occ):
    by = collections.defaultdict(list)
    for o in occ: by[o["s"]].append(o)
    out = {}
    for s, Lx in by.items():
        sx = np.mean([o["sexed"] for o in Lx]); me = np.mean([o["meas"] == "measured" for o in Lx])
        out[s] = "animal" if sx >= 0.3 else "crop" if me >= 0.15 else "people"
    return out
def acc(pred, known): return float(np.mean([pred.get(s) == k for s, k in known.items()]))
if __name__ == "__main__":
    la = A.build(); signs = {o["s"] for o in la}
    known = {s: KIND[A.LORE[g]["family"]] for s, g in A.GOLD.items() if s in signs}
    lk = lore_kinds(la, L.specs(3)); rk = rule_kinds(la)
    rng = random.Random(168); pert = []
    for t in range(300):
        sp = L.specs(3)
        for c, s in sp.items():
            if rng.random() < 0.5:
                sz = list(s["sizes"]); other = [x for x in B.SIZES if x not in sz]
                if (rng.random() < 0.5 and len(sz) > 1) or not other: sz.remove(rng.choice(sz))
                else: sz.append(rng.choice(other))
                s["sizes"] = sz
        pert.append(acc(lore_kinds(la, sp), known))
    pert = np.array(pert)
    # agreement on all signs (unknown meaning included): does the lore say anything the rule does not?
    agree_all = float(np.mean([lk[s] == rk[s] for s in signs]))
    out = dict(known={s: dict(truth=k, lore=lk[s], rule=rk[s]) for s, k in known.items()}, n_known=len(known),
               lore_acc=acc(lk, known), rule_acc=acc(rk, known),
               perturbed=dict(mean=round(float(pert.mean()), 3), q05=float(np.quantile(pert, .05)), q50=float(np.median(pert)),
                              share_ge_rule=round(float((pert >= acc(rk, known)).mean()), 3), share_gt_rule=round(float((pert > acc(rk, known)).mean()), 3)),
               lore_rule_agreement_all_signs=round(agree_all, 3), n_signs=len(signs),
               lore_kind_counts=dict(collections.Counter(lk.values())), rule_kind_counts=dict(collections.Counter(rk.values())))
    print(json.dumps(out, ensure_ascii=False)); json.dump(out, open(B.ROOT + "/data/z168_kind_vs_rule.json", "w"), indent=1, ensure_ascii=False)
