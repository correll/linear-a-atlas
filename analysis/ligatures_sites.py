"""Shared notation, local names? Share of commodity ligatures (e.g. OLE+KI, GRA+PA) used at two or more sites,
against the share of words with the same number of occurrences; null: occurrences reassigned to documents at
random (keeps each site's size)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random
import numpy as np
import aegean
rng = random.Random(4)
O = {o['id']: o for o in json.load(open(ROOT + '/data/objects.json'))}
lig = collections.defaultdict(list); wrd = collections.defaultdict(list); docsite = {}
for d in aegean.load('lineara'):
    o = O.get(d.id, {}); s = o.get('site')
    if not s or o.get('group') != 'Administrative clay': continue
    docsite[d.id] = s
    for t in d.tokens:
        if t.kind.value == 'logogram' and '+' in t.text and '[' not in t.text and '?' not in t.text: lig[t.text].append(d.id)
        elif t.kind.value == 'word' and '-' in t.text and '*' not in t.text and '[' not in t.text: wrd[t.text].append(d.id)
def multi(D, k=3):
    items = {x: v for x, v in D.items() if len(set(v)) >= k}
    return items, np.mean([len({docsite[i] for i in v}) >= 2 for v in items.values()])
L, lo = multi(lig); W, wo = multi(wrd)
docs = list(docsite)
def null(items):
    return np.mean([len({docsite[i] for i in rng.sample(docs, len(set(v)))}) >= 2 for v in items.values()])
nl = np.array([null(L) for _ in range(10000)]); nw = np.array([null(W) for _ in range(10000)])
res = dict(ligatures=len(L), ligatures_multi_site=round(float(lo), 3), ligatures_random=round(float(nl.mean()), 3),
           words=len(W), words_multi_site=round(float(wo), 3), words_random=round(float(nw.mean()), 3),
           p_words_fewer=round(float(((nw <= wo).sum() + 1) / 10001), 4), p_ligatures_fewer=round(float(((nl <= lo).sum() + 1) / 10001), 4),
           multi_site_ligatures=sorted(x for x, v in L.items() if len({docsite[i] for i in v}) >= 2))
print(res)
json.dump(res, open(ROOT + '/data/ligatures_sites.json', 'w'), indent=1)
