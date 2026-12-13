"""Z247 (data/z247_key.json): 3-sign sharing among words of each open slot of the formula, against same-length random words."""
import os, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z239.py").read(); src = src[:src.index("rng = random.Random(239)")]
g = {"__name__": "z239part"}; exec(compile(src, "z239_part", "exec"), g)
sg, pool, grams = g["sg"], g["pool"], g["grams"]
S = json.load(open(ROOT + "/data/z246_structure.json"))
slot = collections.defaultdict(dict)
for r in S:
    for x in r["words"]:
        k = "PRE" if x["slot"].startswith("before") else "MID" if x["slot"].startswith("in slot") else x["slot"] if x["slot"] in ("PLACE", "TAIL") else None
        if k: slot[k].setdefault(x["word"], r["doc"])
def pairs(items):
    it = list(items); return sum(1 for i, (a, da) in enumerate(it) for b, db in it[i + 1:] if da != db and grams(a) & grams(b))
rng = random.Random(247); res = {}
for k, d in slot.items():
    it = list(d.items()); o = pairs(it)
    null = [pairs([(rng.choice(pool[min(len(sg(w)), 8)]), j) for j, (w, _) in enumerate(it)]) for _ in range(20000)]
    sh = [(a, b) for i, (a, da) in enumerate(it) for b, db in it[i + 1:] if da != db and grams(a) & grams(b)]
    res[k] = dict(words=len(it), pairs=o, null_mean=round(float(np.mean(null)), 3), p=float(np.mean([x >= o for x in null])), shared=sh)
res["P1"] = dict(holds=res["PRE"]["p"] > 0.05); res["P2"] = dict(holds=res["MID"]["p"] > 0.05)
json.dump(res, open(ROOT + "/data/z247_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
