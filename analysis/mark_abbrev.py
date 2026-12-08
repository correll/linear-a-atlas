"""Nodule marks vs one-sign abbreviations on Haghia Triada tablets (numbers in the 'nodulemarks' finding).
A one-sign abbreviation is a single syllabic sign directly followed by a number. Overlap of the 8 commonest
with the 11 nodule-mark signs; hypergeometric chance with ~60 syllabic signs."""
import json, collections
import aegean
from scipy.stats import hypergeom
O = {o['id']: o for o in json.load(open('data/objects.json'))}
LOGO = {'GRA', 'NI', 'VIN', 'OLIV', 'CYP', 'OLE', 'VIR', 'MUL', 'FIC'}
single = collections.Counter()
for d in aegean.load('lineara'):
    o = O.get(d.id, {})
    if o.get('site') != 'Haghia Triada' or o.get('object') != 'Tablet': continue
    toks = [t for t in d.tokens if t.kind.value != 'separator']
    for i, t in enumerate(toks):
        if t.kind.value in ('word', 'unknown', 'logogram') and '-' not in t.text and '+' not in t.text and t.text.isalpha() and t.text.isupper() and t.text not in LOGO and t.text != 'DI':
            if i + 1 < len(toks) and toks[i + 1].kind.value == 'numeral': single[t.text] += 1
marks = {k: v for k, v in json.load(open('data/nodule_marks.json'))['marks'].items() if v >= 3}  # marks on 3+ nodules
top = [s for s, _ in single.most_common(8)]
k = len([m for m in marks if m in top])
print(top, k, hypergeom.sf(k - 1, 60, len(marks), 8))
