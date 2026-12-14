"""Z264 (data/z264_key.json): Z263 counts against Markov-chain synthetic Linear A corpora."""
import os, sys, json, random, collections, re
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z263.py").read(); src = src[:src.index("plain = sorted(")]
g = {"__name__": "z263part"}; exec(compile(src, "z263_part", "exec"), g)
LA, count, PLAIN, norm = g["LA"], g["count"], g["PLAIN"], g["norm"]
import aegean
ALLW = set()
for d in aegean.load("lineara"):
    for w in d.words:
        s = tuple(norm(x) for x in (w.signs or w.text.split("-")))
        if len(s) >= 2 and all(PLAIN.match(x) for x in s): ALLW.add(s)
start = collections.Counter(s[0] for s in ALLW); tr = collections.defaultdict(collections.Counter)
for s in ALLW:
    for a, b in zip(s, s[1:]): tr[a][b] += 1
lens = [len(s) for s in LA]
def draw(c, rng): k = list(c); return rng.choices(k, weights=[c[x] for x in k])[0]
def synth(rng):
    out = set()
    while len(out) < len(LA):
        n = rng.choice(lens); s = [draw(start, rng)]
        while len(s) < n and tr[s[-1]]: s.append(draw(tr[s[-1]], rng))
        if len(s) == n: out.add(tuple(s))
    return sorted(out)
def stats(W):
    ke, ks = count(W, "KN"); pe, ps = count(W, "PY"); return dict(KN_END=ke, KN_START=ks, PY_END=pe, PY_START=ps, T=(ke - ks) - (pe - ps))
real = stats(LA); rng = random.Random(264); S = [stats(synth(rng)) for _ in range(100)]
res = {"real": real}
for k in real:
    v = [s[k] for s in S]; res[k] = dict(real=real[k], synth_mean=round(float(np.mean(v)), 2), synth_p95=float(np.percentile(v, 95)), p=(1 + sum(x >= real[k] for x in v)) / (1 + len(v)))
res["P1"] = dict(holds=res["KN_END"]["p"] < 0.01); res["P2"] = dict(holds=res["KN_START"]["p"] > 0.05); res["P3"] = dict(holds=res["PY_END"]["p"] > 0.05); res["P4"] = dict(holds=res["T"]["p"] < 0.01)
json.dump(res, open(ROOT + "/data/z264_result.json", "w"), indent=1); print(json.dumps(res, indent=1))
