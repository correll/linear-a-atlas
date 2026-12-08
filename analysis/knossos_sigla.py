"""Replication of 'Linear A names in Knossos Linear B' on the SigLA transcription: Linear A word types
(3+ signs) found letter for letter in Knossos / Pylos Linear B, against shuffled sign values."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random
import numpy as np
import aegean
O = json.load(open(ROOT + '/data/objects.json'))
LA = set()
for o in O:
    for w in (o.get('sigla_reading') or '').split():
        s = tuple(x.upper() for x in w.split('-'))
        if len(s) >= 3 and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s): LA.add(s)
V = {'KN': set(), 'PY': set()}
for d in aegean.load('damos'):
    if d.id[:2] in V:
        for w in d.words:
            s = tuple(x.upper().replace('2', '₂').replace('3', '₃') for x in w.text.split('-'))
            if len(s) >= 3: V[d.id[:2]].add(s)
signs = sorted({x for w in LA for x in w})
count = lambda mp: {k: sum(tuple(mp[x] for x in w) in v for w in LA) for k, v in V.items()}
obs = count({s: s for s in signs}); rng = random.Random(1); nk = []
for _ in range(10000):
    p = signs[:]; rng.shuffle(p); nk.append(count(dict(zip(signs, p)))['KN'])
print(len(LA), obs, np.mean(nk), (np.sum(np.array(nk) >= obs['KN']) + 1) / 10001, ['-'.join(w) for w in LA if w in V['KN']])
