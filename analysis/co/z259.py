"""Z259 (data/z259_key.json): crib gate on Markov-chain synthetic Linear A corpora."""
import os, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z258.py").read(); src = src[:src.index("rng = random.Random(258)")]
g = {"__name__": "z258part"}; exec(compile(src, "z258_part", "exec"), g)
import aegean
REAL = set(g["LA"]); norm, OKB = g["norm"], g["OKB"]
ALLW = set()
for d in aegean.load("lineara"):
    for w in d.words:
        s = tuple(norm(x) for x in (w.signs or w.text.split("-")))
        if len(s) >= 2 and all(s) and all(OKB.match(x) for x in s): ALLW.add(s)
start = collections.Counter(s[0] for s in ALLW); tr = collections.defaultdict(collections.Counter)
for s in ALLW:
    for a, b in zip(s, s[1:]): tr[a][b] += 1
lens = [len(s) for s in REAL]
def draw(c, rng): k = list(c); return rng.choices(k, weights=[c[x] for x in k])[0]
def synth(rng):
    out = set()
    while len(out) < len(REAL):
        n = rng.choice(lens); s = [draw(start, rng)]
        while len(s) < n:
            if not tr[s[-1]]: break
            s.append(draw(tr[s[-1]], rng))
        if len(s) == n: out.add(tuple(s))
    return out
def score(LA, rules):
    g["LA"] = LA; cnt = collections.Counter(x for s in LA for x in s)
    g["TG"] = {X: g["targets"](X) for X in cnt}; g["plain"] = sorted(x for x in cnt if g["PLAIN"].match(x))
    rows, c, e = g["gate"](g["IDX"]["KN"], rules); return c, e, len(rows)
real_all = score(REAL, g["RULES"]); real_ex = score(REAL, ("EXACT",))
rng = random.Random(259); S_all, S_ex = [], []
for _ in range(20):
    L = synth(rng); S_all.append(score(L, g["RULES"])); S_ex.append(score(L, ("EXACT",)))
ca = [x[0] for x in S_all]; ce = [x[0] for x in S_ex]
res = dict(real_all_rules=dict(consonant=real_all[0], exact=real_all[1], signs=real_all[2]), real_exact_rule=dict(consonant=real_ex[0], exact=real_ex[1], signs=real_ex[2]),
           synthetic_all_rules=dict(consonant=ca, mean=float(np.mean(ca)), p95=float(np.percentile(ca, 95)), signs=[x[2] for x in S_all], exact_mean=float(np.mean([x[1] for x in S_all]))),
           synthetic_exact_rule=dict(consonant=ce, mean=float(np.mean(ce)), p95=float(np.percentile(ce, 95))))
res["P1"] = dict(holds=real_all[0] > res["synthetic_all_rules"]["p95"]); res["P2"] = dict(holds=res["synthetic_all_rules"]["mean"] > 5.17)
json.dump(res, open(ROOT + "/data/z259_result.json", "w"), indent=1); print(json.dumps(res, indent=1))
