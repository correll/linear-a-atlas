"""Z182: controls for Z181 (Sumerian words, kind level). (a) Shuffled lore: the lore descriptions (measure mix, sizes,
abundance) permuted among the goods, families kept with the names; 500 permutations; kind accuracy of the row argmax.
(b) The rule's other choice for counted words: count -> people. (c) Best fixed answer for counted words chosen with the
key (upper bound of any unit rule: count -> the commonest true kind among counted test words)."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z157 as S, z181 as Z
if __name__ == "__main__":
    occ, lem = S.build(); G = S.gold(lem); O = [o for o in occ if o["archive"] != "Girsu"]
    r, known, lore, rule = Z.run(O, G); rng = random.Random(182); keys = sorted(S.PRES); sh = []
    for _ in range(500):
        vals = [S.PRES[k] for k in keys]; rng.shuffle(vals)
        spec = {k: dict(v, family=S.PRES[k]["family"]) for k, v in zip(keys, vals)}
        w, n, Sm = S.scores(O, spec)
        sh.append(np.mean([Z.KIND[S.FAM[n[int(np.argmax(Sm[w.index(x)]))]]] == k for x, k in known.items()]))
    by = collections.defaultdict(list)
    for o in O:
        if o["gslot"]: by[o["w"]].append(o["meas"])
    unit = {x: collections.Counter(by[x]).most_common(1)[0][0] for x in known}
    rule_people = np.mean([({"cap_S": "crop", "cap_L": "crop", "count": "people"}.get(unit[x], "other")) == k for x, k in known.items()])
    cnt_true = collections.Counter(k for x, k in known.items() if unit[x] == "count"); best = cnt_true.most_common(1)[0][0]
    rule_best = np.mean([({"cap_S": "crop", "cap_L": "crop", "count": best}.get(unit[x], "other")) == k for x, k in known.items()])
    out = dict(lore=round(float(r["lore"]), 3), rule_count_animal=round(float(r["rule"]), 3), rule_count_people=round(float(rule_people), 3),
               rule_best_fixed=dict(answer=best, acc=round(float(rule_best), 3), counted_truth=dict(cnt_true)),
               shuffled=dict(mean=round(float(np.mean(sh)), 3), q95=round(float(np.quantile(sh, .95)), 3), p=(sum(x >= r["lore"] for x in sh) + 1) / 501))
    print(json.dumps(out)); json.dump(out, open(S.ROOT + "/data/z182_sux_kind_controls.json", "w"), indent=1)
