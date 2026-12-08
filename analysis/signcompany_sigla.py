"""Replication of the sign-company test on the SigLA transcription (objects.json 'sigla_reading'):
does a sign's closest-context sign share its Linear B consonant more than frequency-stratified shuffles?"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random, sys
import numpy as np
sys.argv = ['x']
exec(open(ROOT + '/analysis/sign_value_knn.py').read().split("WA = words")[0])
O = json.load(open(ROOT + '/data/objects.json'))
W = []
for o in O:
    for w in (o.get('sigla_reading') or '').split():
        s = [x.upper() for x in w.split('-')]
        if len(s) >= 2 and all(re.match(r'^[A-Z]+[₂₃]?$', x) or x.startswith('*') for x in s): W.append(s)
signs, idx, S, cnt = profile(W, minc=12)
known = [s for s in signs if split(s) and split(s)[0] != '']
lab = {s: split(s)[0] for s in known}
nb = {s: max((t for t in known if t != s), key=lambda t: S[idx[s], idx[t]]) for s in known}
o = np.mean([lab[s] == lab[nb[s]] for s in known])
order = sorted(known, key=lambda s: cnt[s]); strata = [order[i:i+8] for i in range(0, len(order), 8)]
rng = random.Random(3); nl = []
for _ in range(10000):
    l = {}
    for st in strata:
        v = [lab[s] for s in st]; rng.shuffle(v); l.update(zip(st, v))
    nl.append(np.mean([l[s] == l[nb[s]] for s in known]))
nl = np.array(nl)
print('SigLA words', len(W), 'signs', len(known), 'same consonant', round(float(o), 3), 'null', round(float(nl.mean()), 3), 'p', ((nl >= o).sum() + 1) / 10001)
