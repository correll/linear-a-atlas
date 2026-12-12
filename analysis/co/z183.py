"""Z183: Z175's within-kind split on Sumerian words (test archives, Z157 lore, row argmax). P(kind right),
P(good right | kind right) vs chance within the kind (1 / number of lore goods of that kind); shuffled-lore control
(lore descriptions permuted among goods, families kept; 500) for the within-kind ratio."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z157 as S, z181 as Z
def split(O, G, spec):
    w, n, Sm = S.scores(O, spec); best = {x: n[int(np.argmax(Sm[i]))] for i, x in enumerate(w)}
    truth = {x: G[x] for x in w if G.get(x) in S.PRES}; kof = lambda g: Z.KIND[S.FAM[g]]
    ksz = collections.Counter(kof(g) for g in S.PRES)
    kr = [x for x in truth if kof(best[x]) == kof(truth[x])]
    g = np.mean([best[x] == truth[x] for x in kr]) if kr else np.nan; ch = np.mean([1 / ksz[kof(truth[x])] for x in kr]) if kr else np.nan
    return dict(n=len(truth), kind_right=len(kr) / len(truth), good_given_kind=g, chance=ch, ratio=g / ch if kr else np.nan,
                per=[(x, truth[x], best[x]) for x in kr])
if __name__ == "__main__":
    occ, lem = S.build(); G = S.gold(lem); O = [o for o in occ if o["archive"] != "Girsu"]
    r = split(O, G, S.PRES); rng = random.Random(183); keys = sorted(S.PRES); sh = []
    for _ in range(500):
        vals = [S.PRES[k] for k in keys]; rng.shuffle(vals); spec = {k: dict(v, family=S.PRES[k]["family"]) for k, v in zip(keys, vals)}
        sh.append(split(O, G, spec)["ratio"])
    sh = np.array([x for x in sh if x == x])
    out = {k: (round(float(v), 3) if isinstance(v, (float, np.floating)) else v) for k, v in r.items()}
    out["shuffled_ratio"] = dict(mean=round(float(sh.mean()), 2), q95=round(float(np.quantile(sh, .95)), 2), p=(int((sh >= r["ratio"]).sum()) + 1) / (len(sh) + 1))
    print(json.dumps({k: v for k, v in out.items() if k != "per"}, ensure_ascii=False)); print(out["per"])
    json.dump(out, open(S.ROOT + "/data/z183_sux_within_kind.json", "w"), indent=1, ensure_ascii=False)
