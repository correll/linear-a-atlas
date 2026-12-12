"""Z210: robustness of Z209's ranking to perturbed lore files and perturbed counted size mixes. Key: data/z210_key.json."""
import os, sys, json, random, copy
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z164 as A, z159 as Z9, z209 as Y
def lore_from(spec_dict):
    keep, Y.LORE = Y.LORE, spec_dict
    try: return Y.lore_tables()
    finally: Y.LORE = keep
if __name__ == "__main__":
    la = A.build(); lb = Z9.la_occ(B.build(("Knossos", "Pylos"))[0]); C = Y.counts(lb); Lo = Y.lore_tables(); rng = random.Random(210)
    real = {"L": Y.evaluate(la, Lo, k=1)["logscore"], "SX": Y.evaluate(la, Y.sx(Lo, C), k=1)["logscore"]}
    PL, PS = [], []
    for _ in range(300):
        sp = copy.deepcopy(A.LORE)
        for c, s in sp.items():
            if rng.random() < 0.5:
                sz = list(s["sizes"]); other = [x for x in B.SIZES if x not in sz]
                if (rng.random() < 0.5 and len(sz) > 1) or not other: sz.remove(rng.choice(sz))
                else: sz.append(rng.choice(other))
                s["sizes"] = sz
        PL.append(Y.evaluate(la, lore_from(sp), k=1)["logscore"])
        Cp = copy.deepcopy(C)
        for c, x in Cp.items():
            if rng.random() < 0.5 and x["cs"].sum() > 0:
                nz = [i for i in range(len(B.SIZES)) if x["cs"][i] > 0]; i = rng.choice(nz); j = rng.choice([k for k in range(len(B.SIZES)) if k != i])
                x["cs"][j] += x["cs"][i]; x["cs"][i] = 0
        PS.append(Y.evaluate(la, Y.sx(Lo, Cp), k=1)["logscore"])
    PL, PS = np.array(PL), np.array(PS)
    out = dict(real=real, lore_perturbed=dict(q=[round(float(np.quantile(PL, q)), 3) for q in (.05, .25, .5, .75, .95)], share_above_real_SX=round(float((PL > real["SX"]).mean()), 3)),
               sx_perturbed=dict(q=[round(float(np.quantile(PS, q)), 3) for q in (.05, .25, .5, .75, .95)], share_above_real_L=round(float((PS > real["L"]).mean()), 3)))
    ok = out["lore_perturbed"]["share_above_real_SX"] >= 0.8 and np.median(PL) > np.median(PS)
    out["verdict"] = "LORE LEAD ROBUST" if ok else "NOT ROBUST"; print(json.dumps(out))
    json.dump(out, open(B.ROOT + "/data/z210_ranking_robustness.json", "w"), indent=1)
