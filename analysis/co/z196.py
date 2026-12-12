"""Z196: controls for Z195's Pylos gain. Full tree (W, A, R, C) with ONE layer's lore shuffled at a time, 200 draws each:
C shuffled = the 'linked' relation (same family or lore 'together' pair) relabelled by a random permutation of the goods;
R shuffled = tablets' rooms permuted among all Pylos tablets. Statistic: exact (Z162 scoring)."""
import os, sys, json, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z158 as B, z195 as T, z193 as Z
if __name__ == "__main__":
    occ, _ = B.build(("Pylos",)); rooms = Z.doc_rooms(); rng = random.Random(196)
    real = T.run(occ, {"W", "A", "R", "C"}, rooms)["exact"]; out = dict(real=real); orig = T.linked
    goods = sorted(B.FAM)
    nullC = []
    for _ in range(200):
        p = goods[:]; rng.shuffle(p); pi = dict(zip(goods, p))
        T.linked = lambda g, h, pi=pi: orig(pi[g], pi[h]); nullC.append(T.run(occ, {"W", "A", "R", "C"}, rooms)["exact"])
    T.linked = orig
    keys = list(rooms); vals = list(rooms.values()); nullR = []
    for _ in range(200):
        rng.shuffle(vals); nullR.append(T.run(occ, {"W", "A", "R", "C"}, dict(zip(keys, vals)))["exact"])
    for k, n in (("C_shuffled", nullC), ("R_shuffled", nullR)):
        out[k] = dict(mean=round(float(np.mean(n)), 3), q95=round(float(np.quantile(n, .95)), 3), p=(sum(x >= real for x in n) + 1) / (len(n) + 1))
    print(json.dumps(out)); json.dump(out, open(B.ROOT + "/data/z196_tree_controls.json", "w"), indent=1)
