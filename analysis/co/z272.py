"""Z272 (data/z272_key.json): -o matches at Knossos by final series. Run with PYTHONHASHSEED=0."""
import os, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z265.py").read(); src = src[:src.index("real = count(LA)")]
g = {"__name__": "p"}; exec(compile(src, "z265p", "exec"), g)
LA, forms, voc, cv = sorted(g["LA"]), g["forms"], g["voc"], g["cv"]
ALLW = sorted(g["ALLW"]); st = collections.Counter(s[0] for s in ALLW); tr = collections.defaultdict(collections.Counter)
for s in ALLW:
    for a, b in zip(s, s[1:]): tr[a][b] += 1
lens = [len(s) for s in LA]
def draw(c, rng): k = sorted(c); return rng.choices(k, weights=[c[x] for x in k])[0]
def synth(rng):
    out = set()
    while len(out) < len(LA):
        n = rng.choice(lens); s = [draw(st, rng)]
        while len(s) < n and tr[s[-1]]: s.append(draw(tr[s[-1]], rng))
        if len(s) == n: out.add(tuple(s))
    return out
def stat(words):
    hit = collections.Counter(); elig = collections.Counter(); names = collections.defaultdict(list)
    for s in words:
        F = forms(s)["last vowel -> o"]
        if not F: continue
        c = cv(s[-1])[0] or "V"; keys = [c] + ([s[-1]] if c == "R" else []) + (["RA+RI"] if s[-1] in ("RA", "RI") else [])
        for k in keys: elig[k] += 1
        if F[0] in voc["KN"]:
            for k in keys: hit[k] += 1; names[k].append("-".join(s))
    return hit, elig, names
hit, elig, names = stat(LA); rng = random.Random(272); S = [stat(synth(rng))[:2] for _ in range(500)]
res = {}
for k in sorted(elig):
    v = [h[k] for h, _ in S]
    res[k] = dict(real=hit[k], eligible=elig[k], synth=round(float(np.mean(v)), 2), synth_eligible=round(float(np.mean([e[k] for _, e in S])), 1), p=round((1 + sum(x >= hit[k] for x in v)) / 501, 4), words=names[k])
out = dict(by_final=res, P1=dict(holds=res["RA+RI"]["p"] < 0.05), P2=dict(holds=not any(v["p"] < 0.01 for k, v in res.items() if not k.startswith("R"))))
json.dump(out, open(ROOT + "/data/z272_result.json", "w"), indent=1, ensure_ascii=False)
for k, v in res.items(): print(k, v)
print(out["P1"], out["P2"])
