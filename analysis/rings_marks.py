"""Which mark set do ring seals use? Per seal (2+ marked nodules, corpus counts), the majority set
(KU/KA/SI/RO/TE/I vs *301/ZE); seal kind from the DBAS-HTC seal list (ids are CMS II.6 numbers)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections
from scipy.stats import fisher_exact
kind = {}
for r in open('/home/claude/dl/dbas/ht_seals.txt').read().strip().split(';'):
    p = r.split(',')
    if len(p) > 4: kind['CMS II.6 ' + p[0]] = 'ring' if 'ring' in p[3] else 'stone' if 'stone' in p[3] else 'other'
O = [o for o in json.load(open(ROOT + '/data/objects.json')) if o['object'] == 'Nodule' and o.get('seal') and o['site'] == 'Haghia Triada']
per = collections.defaultdict(collections.Counter)
for o in O:
    r = (o.get('words') or o.get('reading') or '').strip()
    g = 'code' if r in ('KU', 'KA', 'SI', 'RO', 'TE', 'I') else 'g1' if r in ('*301', 'ZE') else None
    if g: per[o['seal']][g] += 1
maj = collections.Counter((kind.get(s, '?'), 'code' if c['code'] >= c['g1'] else 'g1') for s, c in per.items() if sum(c.values()) >= 2)
print(maj, fisher_exact([[maj[('ring', 'code')], maj[('ring', 'g1')]], [maj[('stone', 'code')], maj[('stone', 'g1')]]]))
