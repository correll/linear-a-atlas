"""Replication of 'Linear A sounds most like the names at Knossos' on the SigLA transcription:
Jensen-Shannon distance between sign distributions of SigLA Linear A words and equal-sized Knossos / Pylos samples."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random, collections
import numpy as np
import aegean
from scipy.spatial.distance import jensenshannon
O = json.load(open(ROOT + '/data/objects.json'))
LA = [[x.upper() for x in w.split('-')] for o in O for w in (o.get('sigla_reading') or '').split()]
LA = [s for s in LA if len(s) >= 2 and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s)]
def lb(p):
    W = []
    for d in aegean.load('damos'):
        if d.id.startswith(p):
            for w in d.words:
                s = [x.upper().replace('2', '₂').replace('3', '₃') for x in w.text.split('-')]
                if len(s) >= 2 and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s): W.append(s)
    return W
KN, PY = lb('KN'), lb('PY')
def dist(A, B):
    ca = collections.Counter(x for w in A for x in w); cb = collections.Counter(x for w in B for x in w); ks = sorted(set(ca) | set(cb))
    return jensenshannon([ca[k] for k in ks], [cb[k] for k in ks])
rng = random.Random(1); dk = np.array([dist(LA, rng.sample(KN, len(LA))) for _ in range(10000)]); dp = np.array([dist(LA, rng.sample(PY, len(LA))) for _ in range(10000)])
print(len(LA), round(float(dk.mean()), 3), round(float(dp.mean()), 3), (dk < dp).mean())
