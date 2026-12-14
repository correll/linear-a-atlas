"""Z254 (data/z254_key.json): formula order and tail pieces with SigLA readings where available."""
import os, json, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z239.py").read(); src = src[:src.index("rng = random.Random(239)")]
g = {"__name__": "z239part"}; exec(compile(src, "z239_part", "exec"), g)
by, role, sg, pool, grams, FORM = g["by"], g["role"], g["sg"], g["pool"], g["grams"], g["FORM"]
inv = lambda s: sum(1 for i in range(len(s)) for j in range(i + 1, len(s)) if s[i] > s[j])
OB = {x["id"]: x for x in json.load(open(ROOT + "/data/objects.json"))}
W = {d: (OB[d]["sigla_reading"].split() if OB.get(d, {}).get("sigla_reading") else [o["w"] for o in by[d]]) for d in FORM}
changed = [d for d in FORM if OB.get(d, {}).get("sigla_reading")]
rng = random.Random(254)
seqs = [s for s in ([role(w) for w in W[d] if role(w) is not None] for d in FORM) if len(s) >= 2]
obs = sum(map(inv, seqs)); null = [sum(inv(rng.sample(s, len(s))) for s in seqs) for _ in range(10000)]
tails = []
for d in FORM:
    rs = [(i, role(w)) for i, w in enumerate(W[d]) if role(w) is not None]
    if rs and max(r for _, r in rs) >= 3:
        last = max(i for i, _ in rs); tails += [(w, d) for w in W[d][last + 1:]]
pairs = lambda it: sum(1 for i, (a, da) in enumerate(it) for b, db in it[i + 1:] if da != db and grams(a) & grams(b))
ot = pairs(tails); nt = [pairs([(rng.choice(pool[min(len(sg(w)), 8)]), j) for j, (w, _) in enumerate(tails)]) for _ in range(20000)]
res = dict(texts_with_sigla=changed, P1=dict(texts=len(seqs), inversions=obs, null_mean=round(float(np.mean(null)), 2), p=float(np.mean([x <= obs for x in null]))),
           P2=dict(tail_words=tails, pairs=ot, null_mean=round(float(np.mean(nt)), 3), p=float(np.mean([x >= ot for x in nt]))))
res["P1"]["holds"] = obs == 0 and res["P1"]["p"] < 0.01; res["P2"]["holds"] = ot >= 2 and res["P2"]["p"] < 0.01
json.dump(res, open(ROOT + "/data/z254_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
