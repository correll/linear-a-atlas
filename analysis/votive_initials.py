"""Do religious texts favour words that begin with I-, JA- or U-? Word families (first three signs) of 3+ sign
words on votive objects vs administrative clay, Fisher exact tests."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections
import numpy as np
from scipy.stats import fisher_exact
O = json.load(open(ROOT + '/data/objects.json'))
V = collections.defaultdict(set)
for o in O:
    for w in (o.get('words') or '').split():
        s = w.split('-')
        if '-' in w and '*' not in w and len(s) >= 3: V[o.get('group')].add(tuple(s[:3]))
R, A = V['Religious / votive'], V['Administrative clay']
out = dict(votive_families=len(R), admin_families=len(A), rows=[])
for init in ('I', 'JA', 'U', 'A'):
    a = sum(f[0] == init for f in R); c = sum(f[0] == init for f in A)
    out['rows'].append(dict(initial=init, votive=a, admin=c, p=fisher_exact([[a, len(R) - a], [c, len(A) - c]], alternative='greater')[1]))
a = sum(f[0] in ('I', 'JA', 'U') for f in R); c = sum(f[0] in ('I', 'JA', 'U') for f in A)
out['I_JA_U'] = dict(votive=a, admin=c, p=fisher_exact([[a, len(R) - a], [c, len(A) - c]], alternative='greater')[1])
print(out)
json.dump(out, open(ROOT + '/data/votive_initials.json', 'w'), indent=1)
# Linear B control: religious series vs other tablets at Knossos and Pylos
import re, aegean
RB, AB = set(), set()
for d in aegean.load('damos'):
    p = d.id.split()
    if p[0] not in ('KN', 'PY') or len(p) < 2: continue
    m = re.match(r'[A-Za-z]+', p[1]); ser = m.group(0) if m else ''
    rel = (p[0] == 'KN' and ser in ('Fp', 'Fs', 'Gg')) or (p[0] == 'PY' and ser in ('Fr', 'Tn', 'Un'))
    for w in d.words:
        s = w.text.upper().split('-')
        if len(s) >= 3 and '[' not in w.text and ']' not in w.text: (RB if rel else AB).add(tuple(s[:3]))
a = sum(f[0] in ('I', 'JA', 'U') for f in RB); c = sum(f[0] in ('I', 'JA', 'U') for f in AB)
out['linear_b_control'] = dict(religious=[a, len(RB)], other=[c, len(AB)], p=fisher_exact([[a, len(RB) - a], [c, len(AB) - c]], alternative='greater')[1])
print(out['linear_b_control'])
json.dump(out, open(ROOT + '/data/votive_initials.json', 'w'), indent=1)
# contrast: last signs (families by last three signs), offering objects vs administrative clay
VE = collections.defaultdict(set)
for o in O:
    for w in (o.get('words') or '').split():
        s = w.split('-')
        if '-' in w and '*' not in w and len(s) >= 3: VE[o.get('group')].add(tuple(s[-3:]))
RE_, AE = VE['Religious / votive'], VE['Administrative clay']
cR = collections.Counter(f[-1] for f in RE_); cA = collections.Counter(f[-1] for f in AE)
ends = sorted(((fisher_exact([[cR[s], len(RE_) - cR[s]], [cA[s], len(AE) - cA[s]]])[1], s, cR[s], cA[s]) for s in set(cR) | set(cA) if cR[s] + cA[s] >= 5))
out['endings_contrast'] = [dict(sign=s, votive=a, admin=c, p=p) for p, s, a, c in ends[:8]]
print(out['endings_contrast'][:3])
json.dump(out, open(ROOT + '/data/votive_initials.json', 'w'), indent=1)
# all object groups
out['by_group'] = {g: [sum(f[0] in ('I', 'JA', 'U') for f in S), len(S)] for g, S in V.items()}
print(out['by_group'])
json.dump(out, open(ROOT + '/data/votive_initials.json', 'w'), indent=1)
# word length by genre, with the Linear B religious series as control
from scipy.stats import mannwhitneyu
RW = {w for o in O if o.get('group') == 'Religious / votive' for w in (o.get('words') or '').split() if '-' in w and '*' not in w}
AW = {w for o in O if o.get('group') == 'Administrative clay' for w in (o.get('words') or '').split() if '-' in w and '*' not in w}
RBW, ABW = set(), set()
for d in aegean.load('damos'):
    p = d.id.split()
    if p[0] not in ('KN', 'PY') or len(p) < 2: continue
    m = re.match(r'[A-Za-z]+', p[1]); ser = m.group(0) if m else ''
    rel = (p[0] == 'KN' and ser in ('Fp', 'Fs', 'Gg')) or (p[0] == 'PY' and ser in ('Fr', 'Tn', 'Un'))
    for w in d.words:
        if '-' in w.text and '[' not in w.text and ']' not in w.text: (RBW if rel else ABW).add(w.text)
ln = lambda S: [len(w.split('-')) for w in S]
out['length'] = dict(linear_a=[float(np.mean(ln(RW))), float(np.mean(ln(AW))), float(mannwhitneyu(ln(RW), ln(AW)).pvalue)],
                     linear_b=[float(np.mean(ln(RBW))), float(np.mean(ln(ABW))), float(mannwhitneyu(ln(RBW), ln(ABW)).pvalue)])
print(out['length'])
json.dump(out, open(ROOT + '/data/votive_initials.json', 'w'), indent=1)
