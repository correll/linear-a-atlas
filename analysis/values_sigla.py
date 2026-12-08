"""Replication of 'Linear B sound values work on Linear A' on the SigLA transcription: Linear A word types
(3+ signs) found letter for letter anywhere in Linear B, against shuffled sign values."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random
import numpy as np
import aegean
O = json.load(open(ROOT + '/data/objects.json'))
LA = {tuple(x.upper() for x in w.split('-')) for o in O for w in (o.get('sigla_reading') or '').split()}
LA = {s for s in LA if len(s) >= 3 and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s)}
LB = set()
for d in aegean.load('damos'):
    for w in d.words:
        s = tuple(x.upper().replace('2', '₂').replace('3', '₃') for x in w.text.split('-'))
        if len(s) >= 3: LB.add(s)
signs = sorted({x for w in LA for x in w})
cnt = lambda mp: sum(tuple(mp[x] for x in w) in LB for w in LA)
o = cnt({s: s for s in signs}); rng = random.Random(4); nl = []
for _ in range(10000):
    p = signs[:]; rng.shuffle(p); nl.append(cnt(dict(zip(signs, p))))
nl = np.array(nl); print(len(LA), o, nl.mean(), nl.max(), (np.sum(nl >= o) + 1) / 10001, sorted('-'.join(w) for w in LA if w in LB))
