"""Z276 (data/z276_key.json): lore_names.py matches vs Markov-chain synthetic Linear A. PYTHONHASHSEED=0."""
import os, sys, json, re, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean, lore_names as L
lore = {}
for layer, lst in (("cult", L.CULT), ("myth", L.MYTH)):
    for x in lst: lore.setdefault(tuple(x.partition(":")[0].split("-")), layer)
W = set()
for d in aegean.load("lineara"):
    for w in d.words:
        s = tuple(L.norm(x) for x in w.signs)
        if len(s) >= 2 and all(re.fullmatch(r"[a-z]+\d?", x) for x in s): W.add(s)
W = sorted(W)
def count(words):
    a = st = 0; hits = []
    for w in words:
        ms = [(n, L.match(w, n)) for n in lore]; ms = [(n, m) for n, m in ms if m]
        if ms:
            a += 1; hits.append("-".join(w))
            if any((m == "same" and len(w) >= 3) or (m != "same" and len(n) >= 3) for n, m in ms): st += 1
    return a, st, hits
st0 = collections.Counter(s[0] for s in W); tr = collections.defaultdict(collections.Counter)
for s in W:
    for x, y in zip(s, s[1:]): tr[x][y] += 1
lens = [len(s) for s in W]
def draw(c, rng): k = sorted(c); return rng.choices(k, weights=[c[x] for x in k])[0]
def synth(rng):
    out = set()
    while len(out) < len(W):
        n = rng.choice(lens); s = [draw(st0, rng)]
        while len(s) < n and tr[s[-1]]: s.append(draw(tr[s[-1]], rng))
        if len(s) == n: out.add(tuple(s))
    return out
a, s, hits = count(W); rng = random.Random(276); S = [count(synth(rng))[:2] for _ in range(1000)]
res = dict(names=len(lore), types=len(W), all=dict(real=a, synth=round(float(np.mean([x for x, _ in S])), 2), p=round((1 + sum(x >= a for x, _ in S)) / 1001, 4)),
           strict=dict(real=s, synth=round(float(np.mean([y for _, y in S])), 2), p=round((1 + sum(y >= s for _, y in S)) / 1001, 4)), matches=hits)
res["P1"] = dict(holds=res["all"]["p"] < 0.01); res["P2"] = dict(holds=res["strict"]["p"] < 0.01)
json.dump(res, open(ROOT + "/data/z276_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
