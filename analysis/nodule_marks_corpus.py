"""Haghia Triada nodule marks against the seal that impressed them, counted on the corpus (one row per nodule,
seal from Younger/CMS). Replaces the earlier count on the DBAS 'marks' field, whose numbers are not nodule
counts. Tests: (1) distinct marks per seal vs marks shuffled among nodules; (2) whether busy seals using the
KU/KA/SI/RO set use them in the same proportions (chi-square)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random
import numpy as np
from scipy.stats import chi2_contingency
O = [o for o in json.load(open(ROOT + '/data/objects.json')) if o['object'] == 'Nodule' and o.get('seal') and o['site'] == 'Haghia Triada']
rows = []
for o in O:
    r = (o.get('words') or o.get('reading') or '').strip()
    if r and ' ' not in r and '-' not in r and len(r) <= 5 and not r.startswith('\U0001076b'): rows.append((o['seal'], r))
per = collections.defaultdict(collections.Counter)
for s, m in rows: per[s][m] += 1
seals = [s for s, c in per.items() if sum(c.values()) >= 3]
R = [(s, m) for s, m in rows if s in seals]
def distinct(R):
    d = collections.defaultdict(set)
    for s, m in R: d[s].add(m)
    return sum(len(v) for v in d.values())
obs = distinct(R); rng = random.Random(1); ms = [m for _, m in R]; nl = []
for _ in range(10000):
    rng.shuffle(ms); nl.append(distinct([(s, m) for (s, _), m in zip(R, ms)]))
nl = np.array(nl)
busy = [s for s in seals if sum(per[s][m] for m in ('KU', 'KA', 'SI', 'RO')) >= 10 and max(per[s][m] for m in ('KU', 'KA', 'SI', 'RO')) < 0.9 * sum(per[s][m] for m in ('KU', 'KA', 'SI', 'RO'))]
T = np.array([[per[s][m] for m in ('KU', 'KA', 'SI', 'RO')] for s in busy]); chi, p, _, _ = chi2_contingency(T)
out = dict(nodules=len(R), seals=len(seals), marks=dict(collections.Counter(ms).most_common()),
           distinct_marks_per_seal=dict(observed=obs, expected=round(float(nl.mean()), 1), p_fewer=round(float(((nl <= obs).sum() + 1) / 10001), 5)),
           kukasiro_homogeneity=dict(seals=busy, table=T.tolist(), chi2=round(float(chi), 1), p=float(p), cramers_v=round(float(np.sqrt(chi / (T.sum() * (min(T.shape) - 1)))), 3)),
           busy_seals={s: dict(per[s].most_common()) for s in seals if sum(per[s].values()) >= 10})
print(json.dumps({k: v for k, v in out.items() if k != 'busy_seals'}, indent=0))
json.dump(out, open(ROOT + '/data/nodule_marks.json', 'w'), indent=1, ensure_ascii=False)
# replication on the DBAS-HTC nodule-level catalogue (ht_catB: range of nodules, sign, count, CMS seal)
dper = collections.defaultdict(collections.Counter)
for line in open('/home/claude/dl/dbas/ht_catB.txt'):
    _, rg, sign, cnt, cms = line.strip().split('|')
    if cms == '-': continue
    a = rg.split()[1].split('-'); n = int(a[1]) - int(a[0]) + 1 if len(a) == 2 else 1
    dper[cms][sign] += n
M = ('KU', 'KA', 'SI', 'RO')
dbusy = [s for s, c in dper.items() if sum(c[m] for m in M) >= 10 and max(c[m] for m in M) < 0.9 * sum(c[m] for m in M)]
DT = np.array([[dper[s][m] for m in M] for s in dbusy]); dchi, dp, _, _ = chi2_contingency(DT)
print('DBAS', dbusy, round(float(dchi), 1), dp)
out['kukasiro_homogeneity_dbas'] = dict(seals=dbusy, table=DT.tolist(), chi2=round(float(dchi), 1), p=float(dp))
json.dump(out, open(ROOT + '/data/nodule_marks.json', 'w'), indent=1, ensure_ascii=False)
