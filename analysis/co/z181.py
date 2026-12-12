"""Z181: Z168/Z173/Z174 on a third script, with words instead of signs. Sumerian ED IIIb test archives (not Girsu):
for each word with a gold concept (z157.gold) among the scored words, the KIND of its best lore concept (row argmax of
the Z157 full-lore score) vs a no-lore unit rule on its goods-slot uses (commonest unit class): capacity -> crop;
weight, area, length, other -> other; count -> animal (primary; fixed in advance: livestock is the commonest counted
good in these archives by general knowledge, not by the key). Kinds from the lore families: crop = grain/food;
animal = livestock; people; other = textile/metal/material/land. Secondary: 3 classes where count -> 'counted'
(animal or people). Also at 34 tablets (Linear A word-test size), 20 draws."""
import os, sys, json, random, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z157 as S
KIND = {"grain": "crop", "food": "crop", "livestock": "animal", "people": "people", "textile": "other", "metal": "other", "material": "other", "land": "other"}
UK = {"cap_S": "crop", "cap_L": "crop", "count": "animal"}
def run(O, G):
    w, n, Sm = S.scores(O, S.PRES); by = collections.defaultdict(list)
    for o in O:
        if o["gslot"]: by[o["w"]].append(o["meas"])
    known = {x: KIND[S.FAM[G[x]]] for x in w if G.get(x) in S.PRES}
    lore = {x: KIND[S.FAM[n[int(np.argmax(Sm[i]))]]] for i, x in enumerate(w)}
    unit = {x: collections.Counter(by[x]).most_common(1)[0][0] for x in w}
    rule = {x: UK.get(unit[x], "other") for x in w}
    three = lambda k: "counted" if k in ("animal", "people") else k
    r = dict(n=len(known), lore=np.mean([lore[x] == k for x, k in known.items()]) if known else np.nan, rule=np.mean([rule[x] == k for x, k in known.items()]) if known else np.nan,
             lore3=np.mean([three(lore[x]) == three(k) for x, k in known.items()]) if known else np.nan,
             rule3=np.mean([(("counted" if unit[x] == "count" else rule[x])) == three(k) for x, k in known.items()]) if known else np.nan)
    return r, known, lore, rule
if __name__ == "__main__":
    occ, lem = S.build(); G = S.gold(lem); O = [o for o in occ if o["archive"] != "Girsu"]
    r, known, lore, rule = run(O, G); out = dict(all_test={k: (round(float(v), 3) if k != "n" else v) for k, v in r.items()},
        detail={x: dict(truth=k, concept=G[x], lore=lore[x], rule=rule[x]) for x, k in known.items()})
    print("all", out["all_test"], flush=True)
    docs = sorted({o["doc"] for o in O}); V = []
    for seed in range(20):
        keep = set(random.Random(181 + seed).sample(docs, 34)); V.append(run([o for o in O if o["doc"] in keep], G)[0])
    out["at_34"] = {k: round(float(np.nanmean([v[k] for v in V])), 3) for k in ("n", "lore", "rule", "lore3", "rule3")}; print("34", out["at_34"])
    json.dump(out, open(S.ROOT + "/data/z181_sux_kind_vs_rule.json", "w"), indent=1, ensure_ascii=False)
