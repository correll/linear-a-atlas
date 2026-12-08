"""Do religious texts favour words that begin with I-, JA- or U-? Word families (first three signs) of 3+ sign
words on votive objects vs administrative clay, Fisher exact tests."""
import json, collections
from scipy.stats import fisher_exact
O = json.load(open('/home/claude/linear-a-atlas/data/objects.json'))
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
json.dump(out, open('/home/claude/linear-a-atlas/data/votive_initials.json', 'w'), indent=1)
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
json.dump(out, open('/home/claude/linear-a-atlas/data/votive_initials.json', 'w'), indent=1)
