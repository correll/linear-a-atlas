"""Do KU-RO totals fail only on damaged texts? Splits the commodity-aware audit (columns.py) by whether the
document has any lacuna, unclear sign or broken mark."""
import json, collections, sys
sys.path.insert(0, '.')
import aegean
from columns import entries_of, check
from scipy.stats import fisher_exact
rows = []
for d in aegean.load("lineara"):
    toks = [(t.kind.value, t.text) for t in d.tokens]
    res = [r for r in check(entries_of(toks)) if len(r[3]) >= 2]
    if not res: continue
    dmg = any(('[' in t.text or ']' in t.text or '𐝫' in t.text or getattr(t.status, 'value', 'clear') not in ('clear', 'certain', 'legible')) for t in d.tokens)
    for w, lab, tv, vals, ok in res:
        rows.append(dict(doc=d.id, damaged=dmg, total=str(tv), label=lab, n=len(vals), ok=ok, statuses=sorted({getattr(t.status, 'value', '?') for t in d.tokens})))
c = collections.Counter((r['damaged'], r['ok']) for r in rows)
t = [[c[(False, True)], c[(False, False)]], [c[(True, True)], c[(True, False)]]]
print('clean ok/fail', t[0], 'damaged ok/fail', t[1], fisher_exact(t, alternative='greater'))
for r in rows: print(r['doc'], 'DAMAGED' if r['damaged'] else 'clean', r['ok'], r['total'], r['label'], r['statuses'])
json.dump(dict(clean=t[0], damaged=t[1], p=fisher_exact(t, alternative='greater').pvalue, rows=rows), open('../data/kuro_damage.json', 'w'), indent=1)
