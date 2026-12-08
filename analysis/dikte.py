"""Among votive texts carrying libation-formula words, is the DI-KI-TE term concentrated at Palaikastro
(site of the later sanctuary of Diktaian Zeus)? Fisher exact test, Palaikastro vs all other sites."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections
from scipy.stats import fisher_exact
O = json.load(open(ROOT + '/data/objects.json'))
keys = {'TA-I-*301-WA': 'atai', 'SA-SA-RA': 'sasarame', 'NA-KA-NA-SI': 'unakanasi', 'PI-NA-MA': 'ipinama', 'SI-RU-TE': 'sirute', 'DI-KI-T': 'dikte', 'JA-SU-MA-TU': 'jasumatu', 'TA-NA-RA-TE': 'tanarate'}
rows = []
for o in O:
    t = (o.get('words') or '') + ' ' + (o.get('reading') or '')
    h = {v for k, v in keys.items() if k in t}
    if len(h - {'dikte'}) >= 1 and o.get('group') == 'Religious / votive': rows.append(dict(id=o['id'], site=o['site'], words=sorted(h)))
pk = [r for r in rows if r['site'] == 'Palaikastro']; ot = [r for r in rows if r['site'] != 'Palaikastro']
a = sum('dikte' in r['words'] for r in pk); b = sum('dikte' in r['words'] for r in ot)
odds, p = fisher_exact([[a, len(pk) - a], [b, len(ot) - b]], alternative='greater')
res = dict(formula_texts=len(rows), palaikastro=[a, len(pk)], elsewhere=[b, len(ot)], p=p, rows=rows)
print(res['palaikastro'], res['elsewhere'], p)
json.dump(res, open(ROOT + '/data/dikte.json', 'w'), indent=1)
