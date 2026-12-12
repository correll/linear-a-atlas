"""Z184: does Z183's Sumerian within-kind signal survive at smaller corpora? Test archives subsampled to 34 (Linear A's
word-test size), 100 and 250 tablets, 20 draws each; per draw: within-kind ratio (z183.split, one vote per word as
pre-registered in Z183) and 50 shuffled-lore draws for that subsample. Also the number of scorable gold words."""
import os, sys, json, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z157 as S, z183 as W
if __name__ == "__main__":
    occ, lem = S.build(); G = S.gold(lem); O = [o for o in occ if o["archive"] != "Girsu"]; docs = sorted({o["doc"] for o in O})
    keys = sorted(S.PRES); rows = []
    for size in (34, 100, 250):
        R = []
        for seed in range(20):
            rng = random.Random(184 * 1000 + size * 10 + seed); keep = set(rng.sample(docs, size)); Os = [o for o in O if o["doc"] in keep]
            try: r = W.split(Os, G, S.PRES)
            except Exception: R.append(dict(n=0, ratio=np.nan, beats=False, kind_right=np.nan)); continue
            sh = []
            for _ in range(50):
                vals = [S.PRES[k] for k in keys]; rng.shuffle(vals)
                try: sh.append(W.split(Os, G, {k: dict(v, family=S.PRES[k]["family"]) for k, v in zip(keys, vals)})["ratio"])
                except Exception: pass
            sh = [x for x in sh if x == x]; q = float(np.quantile(sh, .95)) if sh else np.nan
            R.append(dict(n=r["n"], ratio=r["ratio"], kind_right=r["kind_right"], beats=bool(r["ratio"] == r["ratio"] and r["ratio"] >= 2 and (q != q or r["ratio"] > q))))
        row = dict(size=size, mean_gold_words=round(float(np.mean([x["n"] for x in R])), 1), mean_ratio=round(float(np.nanmean([x["ratio"] for x in R])), 2),
                   kind_right=round(float(np.nanmean([x["kind_right"] for x in R])), 3), draws_passing=sum(x["beats"] for x in R), draws=len(R))
        rows.append(row); print(row, flush=True)
    json.dump(dict(rows=rows), open(S.ROOT + "/data/z184_sux_within_kind_size.json", "w"), indent=1)
