"""Z253 (data/z253_key.json): Z239 isolation with SigLA readings of the ink cups."""
import os, json, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z239.py").read(); src = src[:src.index("rng = random.Random(239)")]
g = {"__name__": "z239part"}; exec(compile(src, "z239_part", "exec"), g)
by, sg, pool, ix, grams = g["by"], g["sg"], g["pool"], g["ix"], g["grams"]
OB = {x["id"]: x for x in json.load(open(ROOT + "/data/objects.json"))}
W = {"KNZf31": [o["w"] for o in by["KNZf31"]], "KNZc6": OB["KNZc6"]["sigla_reading"].split(), "KNZc7": OB["KNZc7"]["sigla_reading"].split()}
SELF = {o["w"] for d in ("KNZf31", "KNZc6", "KNZc7") for o in by[d]}   # code fix: the other reading of the same texts is not an echo
def ech(w, excl): return sorted({v for gm in grams(w) for v in ix[gm] if v != w and v not in excl and v not in SELF and "*?" not in gm})
rng = random.Random(253); res = {}
for k, docs in {"all3": ["KNZf31", "KNZc6", "KNZc7"], "cups": ["KNZc6", "KNZc7"]}.items():
    ws = [w for d in docs for w in W[d]]; ex = set(ws); hits = {w: ech(w, ex) for w in ws}; obs = sum(bool(v) for v in hits.values())
    null = []
    for _ in range(10000):
        s = [rng.choice(pool[min(len(sg(w)), 8)]) for w in ws]; null.append(sum(bool([v for gm in grams(w) for v in ix[gm] if v != w and v not in s]) for w in s))
    res[k] = dict(words=len(ws), echoing=obs, echoes={w: v for w, v in hits.items() if v}, null_mean=round(float(np.mean(null)), 2), p_fewer=float(np.mean([x <= obs for x in null])))
res["P1"] = dict(holds=res["all3"]["p_fewer"] < 0.05); res["P2"] = dict(holds=res["cups"]["p_fewer"] < 0.10)
json.dump(res, open(ROOT + "/data/z253_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
