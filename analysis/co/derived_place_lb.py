"""P1 class check for place-derived forms. Linear A builds pairs X / X-JA and X / X-TI / X-TE beyond chance
(co/affix_ti_ja.py); the published reading is -JA adjectival (ethnic) and -TI/-TE 'from' (Salgarella 2025).
On Linear B (Knossos + Pylos, hand key + series key), the same pair rule: for each ending (-ja, -jo, -de, -te,
-ti), word pairs X / X-ending both attested; how often is the base X (or the derived word) a place in the key,
against the share of places among all keyed words of the same corpus (10,000 draws of the same number of keyed
words). Tells whether 'X has an X-JA / X-TI partner' is evidence that X is a place. Writes data/derived_place_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, sys, random, collections
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean
from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
K = {**SERIES_GOLD, **GOLD}
V = set()
for d in aegean.load("damos"):
    if d.id[:2] in ("KN", "PY"):
        V |= {t.text for t in d.tokens if t.kind.value == "word" and re.fullmatch(r"[a-z0-9*]+(-[a-z0-9*]+)+", t.text)}
keyed = [w for w in V if w in K]; base_rate = sum(K[w] == "place" for w in keyed) / len(keyed)
rng = random.Random(1); out = dict(keyed_words=len(keyed), place_share_all=round(base_rate, 3), endings={})
for end in ("ja", "jo", "de", "te", "ti"):
    P = [(w.rsplit("-", 1)[0], w) for w in V if w.endswith("-" + end) and w.count("-") >= 2 and w.rsplit("-", 1)[0] in V]
    res = {}
    for side, idx in (("base", 0), ("derived", 1)):
        W = sorted({p[idx] for p in P if p[idx] in K})
        if not W: res[side] = dict(keyed=0); continue
        obs = sum(K[w] == "place" for w in W) / len(W)
        null = [sum(K[w] == "place" for w in rng.sample(keyed, len(W))) / len(W) for _ in range(10000)]
        res[side] = dict(keyed=len(W), place_share=round(obs, 3), chance=round(sum(null) / len(null), 3), p=round(sum(x >= obs - 1e-12 for x in null) / len(null), 4),
                         examples=[f"{p[0]} / {p[1]}" for p in P if p[idx] in K and K[p[idx]] == "place"][:6])
    out["endings"]["-" + end] = dict(pairs=len(P), **res)
    print(end, len(P), res["base"].get("place_share"), res["base"].get("chance"), res["base"].get("p"), "| derived", res["derived"].get("place_share"), res["derived"].get("p"))
json.dump(out, open(ROOT + "/data/derived_place_lb.json", "w"), indent=1, ensure_ascii=False)
