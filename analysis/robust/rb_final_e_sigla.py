import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections, random, sys
import numpy as np
src = open(ROOT + "/analysis/suffix_lb.py").read(); exec(src[:src.index("def run(")])
SY = re.compile(r"^([A-Z]*?)([AEIOU])[₂₃]?$"); N = 10000
O = json.load(open(ROOT + "/data/objects.json"))
V = set()
for o in O:
    for w in (o.get("sigla_reading") or "").split():
        s = tuple(x.upper() for x in w.split("-"))
        if len(s) >= 2 and all(SY.match(x) for x in s): V.add(s)
def byv(c):
    out = collections.Counter()
    for s, n in c.items():
        m = SY.match(s)
        if m: out[m.group(2)] += n
    return out
obs = byv(pairs(V)); S = collections.defaultdict(list)
for _ in range(N):
    s = byv(pairs(pseudo(V)))
    for v in "AEIOU": S[v].append(s[v])
S = {v: np.array(S[v], float) for v in "AEIOU"}; E = {v: S[v].mean() for v in "AEIOU"}
rest = ("A", "I", "U")
d = obs["E"] / E["E"] - sum(obs[v] for v in rest) / sum(E[v] for v in rest)
dn = S["E"] / E["E"] - sum(S[v] for v in rest) / sum(E[v] for v in rest)
print(len(V), {v: (obs[v], round(E[v], 2)) for v in "AEIOU"}, "diff", round(d, 2), "p", ((dn >= d).sum() + 1) / (N + 1))
