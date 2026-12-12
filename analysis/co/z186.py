"""Z186: confirm Z185's post-hoc finding (hand-written size lists hurt the Sumerian within-kind choice) on Girsu
(1,682 tablets; the development archive of Z157, where pool size and lambda were tuned but size lists never examined).
Arms full vs flat sizes: kind_right, within-kind ratio, per-concept ratio, own shuffled control (200)."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z157 as S, z183 as W, z185 as A, z181 as Z
def per_concept(r, spec):
    kof = lambda g: Z.KIND[S.FAM[g]]; ksz = collections.Counter(kof(g) for g in spec)
    per = collections.defaultdict(list)
    for x, t, b in r["per"]: per[t].append(b == t)
    return float(np.mean([np.mean(v) for v in per.values()])) / float(np.mean([1 / ksz[kof(c)] for c in per])) if per else np.nan
if __name__ == "__main__":
    occ, lem = S.build(); G = S.gold(lem); O = [o for o in occ if o["archive"] == "Girsu"]; rows = []; rng = random.Random(186)
    for name in ("full", "flat_sizes"):
        sp = A.arm(name); r = W.split(O, G, sp); keys = sorted(sp); sh = []
        for _ in range(200):
            vals = [sp[k] for k in keys]; rng.shuffle(vals)
            try: sh.append(W.split(O, G, {k: dict(v, family=sp[k]["family"]) for k, v in zip(keys, vals)})["ratio"])
            except Exception: pass
        sh = [x for x in sh if x == x]
        rows.append(dict(arm=name, n=r["n"], kind_right=round(float(r["kind_right"]), 3), ratio=round(float(r["ratio"]), 2), per_concept_ratio=round(per_concept(r, sp), 2),
                         shuffled_q95=round(float(np.quantile(sh, .95)), 2), p=round(float((sum(x >= r["ratio"] for x in sh) + 1) / (len(sh) + 1)), 3),
                         right=sorted({t for x, t, b in r["per"] if t == b})))
        print(rows[-1], flush=True)
    json.dump(dict(rows=rows), open(S.ROOT + "/data/z186_girsu_sizes.json", "w"), indent=1, ensure_ascii=False)
