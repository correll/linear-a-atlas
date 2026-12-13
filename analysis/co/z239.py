"""Z239 (data/z239_key.json): isolation of the gold pin / ink cup vocabulary against same-length random words."""
import os, sys, json, collections, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z235.py").read(); src = src[:src.index("# P1 order")]
g = {"__name__": "z235part"}; exec(compile(src, "z235_part", "exec"), g)
src2 = open(ROOT + "/analysis/co/z235.py").read(); src2 = src2[src2.index("def role(w):"):src2.index("texts = []")]; exec(src2, g)
by, D, FORM, role = g["by"], g["D"], g["FORM"], g["role"]
sg = lambda w: w.split("-"); grams = lambda w: {tuple(sg(w)[i:i + 3]) for i in range(len(sg(w)) - 2)}
V = {o["w"] for o in D["occ"]}; ix = collections.defaultdict(set)
for w in V:
    for gm in grams(w): ix[gm].add(w)
def echoes(w, excl): return any(v != w and v not in excl for gm in grams(w) for v in ix[gm])
GROUPS = {"pin": ["KNZf31"], "cups": ["KNZc6", "KNZc7"]}
GROUPS["all3"] = GROUPS["pin"] + GROUPS["cups"]
ins = set(GROUPS["all3"]); pool = collections.defaultdict(list)
for w in V - {o["w"] for d in ins for o in by[d]}: pool[min(len(sg(w)), 8)].append(w)
rng = random.Random(239); res = {}
def run(words, excl):
    obs = sum(echoes(w, excl) for w in words); null = []
    for _ in range(10000):
        s = [rng.choice(pool[min(len(sg(w)), 8)]) for w in words]; null.append(sum(echoes(w, set(s)) for w in s))
    return dict(words=len(words), echoing=obs, null_mean=round(float(np.mean(null)), 2), p_fewer=float(np.mean([x <= obs for x in null])))
for k, docs in GROUPS.items():
    ws = [o["w"] for d in docs for o in by[d]]; res[k] = run(ws, set(ws))
var = [(d, o["w"]) for d in FORM for o in by[d] if role(o["w"]) is None and len(by[d]) >= 5]
res["P3_formula_variable_words"] = run([w for _, w in var], set())
res["P1"] = dict(holds=res["all3"]["p_fewer"] < 0.05); res["P2"] = dict(holds=res["pin"]["p_fewer"] < 0.05 and res["cups"]["p_fewer"] < 0.05)
json.dump(res, open(ROOT + "/data/z239_result.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1))
