"""Per-sign support for the Linear B value in Linear A, from three independent lines:
(1) company: how close the sign sits to its Linear B consonant series (mean rank of same-consonant signs among
    its matches, main corpus and SigLA; 0 = closest, 0.5 = chance);
(2) position: how far its word-initial rate in Linear A is from Linear B's (difference of ranks among shared signs);
(3) anchors: how many Linear A words found letter for letter in Linear B contain it.
Descriptive: a sign with good company, matching position and anchor words is the safest value to read with."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections
import numpy as np
import aegean
exec(open(ROOT + '/analysis/sign_value_knn.py').read().split("WA = words")[0])
O = json.load(open(ROOT + '/data/objects.json'))
WS = [[x.upper() for x in w.split('-')] for o in O for w in (o.get('sigla_reading') or '').split()]
WS = [s for s in WS if len(s) >= 2 and all(re.match(r'^[A-Z]+[₂₃]?$', x) or x.startswith('*') for x in s)]
WA = words('lineara')
def cohesion(W):
    signs, idx, S, cnt = profile(W, minc=12)
    known = [s for s in signs if split(s) and split(s)[0] != '']
    out = {}
    for s in known:
        others = sorted((t for t in known if t != s), key=lambda t: -S[idx[s], idx[t]])
        sib = [t for t in others if split(t)[0] == split(s)[0]]
        if sib: out[s] = float(np.mean([others.index(t) / (len(others) - 1) for t in sib]))
    return out
cA, cS = cohesion(WA), cohesion(WS)
# position: initial rate ranks
LB = []
for d in aegean.load('damos'):
    if d.id.startswith('KN'):
        for w in d.words:
            s = [x.upper().replace('2', '₂').replace('3', '₃') for x in w.text.split('-')]
            if len(s) >= 2: LB.append(s)
def irate(W):
    a = collections.Counter(x for w in W for x in w); f = collections.Counter(w[0] for w in W)
    return {s: f[s] / a[s] for s in a if a[s] >= 10}
ra, rb = irate(WA), irate(LB); shared = sorted(set(ra) & set(rb))
rank = lambda d: {s: i / (len(shared) - 1) for i, s in enumerate(sorted(shared, key=lambda s: d[s]))}
pa, pb = rank(ra), rank(rb)
pos = {s: abs(pa[s] - pb[s]) for s in shared}
anchors = ['A-TI-KA', 'DA-I-PI-TA', 'I-TA-JA', 'KI-DA-RO', 'MA-TE-RE', 'PA-I-TO', 'PA-RA-NE', 'SE-TO-I-JA', 'SU-KI-RI-TA', 'A-RO-TE', 'DA-MA-TE', 'I-JA-TE']
anc = collections.Counter(x for w in anchors for x in w.split('-'))
rows = []
for s in sorted(set(cA) | set(cS)):
    rows.append(dict(sign=s, company_main=round(cA[s], 2) if s in cA else None, company_sigla=round(cS[s], 2) if s in cS else None,
                     initial_rank_gap=round(pos[s], 2) if s in pos else None, anchor_words=anc.get(s, 0)))
def score(r):
    parts = [v for v in (r['company_main'], r['company_sigla']) if v is not None]
    c = np.mean(parts) if parts else 0.5; p = r['initial_rank_gap'] if r['initial_rank_gap'] is not None else 0.5
    return c + p - 0.1 * min(r['anchor_words'], 3)
for r in rows: r['combined'] = round(float(score(r)), 2)
rows.sort(key=lambda r: r['combined'])
json.dump(dict(note=__doc__.split('\n\n')[0] if False else 'Lower combined = better supported. company: 0 closest, 0.5 chance; initial_rank_gap: 0 same, 1 opposite; anchor_words: count in Linear A words also found in Linear B.', rows=rows), open(ROOT + '/data/value_support.json', 'w'), ensure_ascii=False, indent=1)
print('best', [(r['sign'], r['combined']) for r in rows[:12]]); print('worst', [(r['sign'], r['combined']) for r in rows[-12:]])
