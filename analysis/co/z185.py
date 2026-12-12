"""Z185: which Sumerian lore detail carries Z181/Z183 (kind right, within-kind ratio)? Arms on the test archives:
full; no abundance (key removed); flat sizes (all size buckets); flat measure (uniform over units); abundance only
(flat measure and sizes). Each arm: kind_right, within-kind ratio, and its own shuffled-lore 95th percentile (200)."""
import os, sys, json, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z157 as S, z183 as W
def arm(name):
    out = {}
    for c, v in S.PRES.items():
        v = dict(v)
        if name in ("no_abundance",): v.pop("abundance", None)
        if name in ("flat_sizes", "abundance_only"): v["sizes"] = list(S.SIZES)
        if name in ("flat_measure", "abundance_only"): v["measured"] = {m: 1 / len(S.MEAS) for m in S.MEAS}
        out[c] = v
    return out
if __name__ == "__main__":
    occ, lem = S.build(); G = S.gold(lem); O = [o for o in occ if o["archive"] != "Girsu"]; rows = []; rng = random.Random(185)
    for name in ("full", "no_abundance", "flat_sizes", "flat_measure", "abundance_only"):
        sp = arm(name); r = W.split(O, G, sp); keys = sorted(sp); sh = []
        for _ in range(200):
            vals = [sp[k] for k in keys]; rng.shuffle(vals)
            try: sh.append(W.split(O, G, {k: dict(v, family=sp[k]["family"]) for k, v in zip(keys, vals)})["ratio"])
            except Exception: pass
        sh = [x for x in sh if x == x]
        row = dict(arm=name, kind_right=round(float(r["kind_right"]), 3), ratio=round(float(r["ratio"]), 2), shuffled_q95=round(float(np.quantile(sh, .95)), 2),
                   p=round((sum(x >= r["ratio"] for x in sh) + 1) / (len(sh) + 1), 3), right=sorted({t for x, t, b in r["per"] if t == b}))
        rows.append(row); print(row, flush=True)
    json.dump(dict(rows=rows), open(S.ROOT + "/data/z185_sux_ablation.json", "w"), indent=1, ensure_ascii=False)
