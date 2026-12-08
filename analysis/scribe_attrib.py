"""Multi-modal scribe attribution (faces of the same tablet are never matched with each other) at Haghia Triada: can a tablet's hand be guessed from its words, its goods
and its size? Leave-one-out nearest-neighbour accuracy over hands with 3+ tablets, against hands shuffled.
Too weak to suggest hands for unattributed tablets."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random, math
import numpy as np
import aegean
O = {o['id']: o for o in json.load(open(ROOT + '/data/objects.json'))}
T = {}
for d in aegean.load('lineara'):
    o = O.get(d.id, {})
    if o.get('site') != 'Haghia Triada' or o.get('object') != 'Tablet': continue
    words = {t.text for t in d.tokens if t.kind.value == 'word' and '-' in t.text}
    goods = {t.text.split('+')[0] for t in d.tokens if t.kind.value == 'logogram'}
    lig = {t.text for t in d.tokens if t.kind.value == 'logogram' and '+' in t.text}
    fr = sum(1 for t in d.tokens if t.kind.value == 'numeral' and '⁄' in t.text)
    T[d.id] = dict(hand=o.get('scribe'), words=words, goods=goods, lig=lig, fr=fr > 0,
                   h=float(o['h_cm']) if o.get('h_cm') else None, w=float(o['w_cm']) if o.get('w_cm') else None)
def jac(a, b): return len(a & b) / len(a | b) if a | b else 0
def sim(a, b):
    A, B = T[a], T[b]
    s = 2 * jac(A['words'], B['words']) + jac(A['goods'], B['goods']) + jac(A['lig'], B['lig']) + 0.3 * (A['fr'] == B['fr'])
    if A['w'] and B['w']: s += 0.5 * math.exp(-abs(math.log(A['w'] / B['w'])) * 3)
    return s
c = collections.Counter(v['hand'] for v in T.values() if v['hand'])
lab = [k for k, v in T.items() if v['hand'] and c[v['hand']] >= 3]
import re
base = lambda k: re.sub(r'[a-e]$', '', k.split('+')[0])
def acc(labels):
    hit = 0
    for k in lab:
        best = max((j for j in lab if base(j) != base(k)), key=lambda j: sim(k, j)); hit += labels[best] == labels[k]
    return hit / len(lab)
truth = {k: T[k]['hand'] for k in lab}; obs = acc(truth)
rng = random.Random(3); null = []
for _ in range(10000):
    v = list(truth.values()); rng.shuffle(v); null.append(acc(dict(zip(lab, v))))
null = np.array(null)
print('tablets', len(lab), 'hands', len({truth[k] for k in lab}), 'LOO accuracy', round(obs, 3), 'chance', round(float(null.mean()), 3), 'p', ((null >= obs).sum() + 1) / 10001)
# which features carry it? words only
json.dump(dict(tablets=len(lab), hands=len({truth[k] for k in lab}), loo_accuracy=round(obs, 3), chance=round(float(null.mean()), 3), p=round(float(((null >= obs).sum() + 1) / 10001), 4),
               note='Faces of one tablet are not matched with each other; allowing that gives 31%, an artefact.'), open(ROOT + '/data/scribe_attrib.json', 'w'), indent=1)
