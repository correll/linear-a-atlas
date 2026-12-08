"""Replication of vocabulary locality on the SigLA transcription: share of repeated words found at one site only,
against the same number of documents drawn at random."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random, collections
import numpy as np
O = [o for o in json.load(open(ROOT + '/data/objects.json')) if o.get('sigla_reading')]
occ = collections.defaultdict(set)
for o in O:
    for w in o['sigla_reading'].split():
        s = w.upper()
        if '-' in s and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s.split('-')): occ[s].add(o['id'])
site = {o['id']: o['site'] for o in O}; docs = list(site)
rep = {w: v for w, v in occ.items() if len(v) >= 2}
obs = np.mean([len({site[i] for i in v}) == 1 for v in rep.values()]); rng = random.Random(1)
nl = [np.mean([len({site[i] for i in rng.sample(docs, len(v))}) == 1 for v in rep.values()]) for _ in range(1000)]
print(len(rep), round(float(obs), 3), round(float(np.mean(nl)), 3))
