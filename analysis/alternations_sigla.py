"""Replication of the D~R alternation count (alternations.py) on the SigLA transcription."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random, collections
import numpy as np
src = open(ROOT + '/analysis/alternations.py').read()
exec(src.split("out = {}")[0])
O = json.load(open(ROOT + '/data/objects.json'))
W = set()
for o in O:
    for w in (o.get('sigla_reading') or '').split():
        s = [x.upper() for x in w.split('-')]
        if len(s) >= 2 and all(split(x) for x in s): W.add(tuple(split(x) for x in s))
cons = sorted({c for w in W for c, _ in w}); obs = alternations(W).get(('D', 'R'), 0)
sims = np.array([alternations(relabel(W, cons)).get(('D', 'R'), 0) for _ in range(10000)])
print('SigLA words', len(W), 'D~R', obs, 'expected', round(float(sims.mean()), 2), 'p', ((sims >= obs).sum() + 1) / 10001)
