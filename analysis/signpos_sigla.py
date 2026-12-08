"""Replication of 'Word beginnings behave like Linear B; word endings do not' on the SigLA transcription:
Spearman correlation of each shared sign's word-initial and word-final rates, SigLA Linear A vs Knossos Linear B."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections
import aegean
from scipy.stats import spearmanr
O = json.load(open(ROOT + '/data/objects.json'))
LA = [[x.upper() for x in w.split('-')] for o in O for w in (o.get('sigla_reading') or '').split()]
LA = [s for s in LA if len(s) >= 2 and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s)]
LB = []
for d in aegean.load('damos'):
    if d.id.startswith('KN'):
        for w in d.words:
            s = [x.upper().replace('2', '₂').replace('3', '₃') for x in w.text.split('-')]
            if len(s) >= 2 and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s): LB.append(s)
def prof(W): return collections.Counter(x for w in W for x in w), collections.Counter(w[0] for w in W), collections.Counter(w[-1] for w in W)
aA, fA, lA = prof(LA); aB, fB, lB = prof(LB)
S = [s for s in aA if aA[s] >= 10 and aB[s] >= 10]
print(len(S), spearmanr([fA[s] / aA[s] for s in S], [fB[s] / aB[s] for s in S]), spearmanr([lA[s] / aA[s] for s in S], [lB[s] / aB[s] for s in S]))
