"""Conservative version of the fraction-by-hand test: hands shuffled between whole tablets (faces merged),
so that entries of one tablet stay together."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, re
import numpy as np
import aegean
FR = set("¹⁄₂ ¹⁄₄ ¹⁄₈ ³⁄₄ ¹⁄₃ ²⁄₃ ¹⁄₅ ¹⁄₆ ¹⁄₁₆ ³⁄₈ ≈".split())
O = {o['id']: o for o in json.load(open(ROOT + '/data/objects.json'))}
base = lambda k: re.sub(r'[a-e]$', '', k.split('+')[0])
T = collections.defaultdict(list); hand = {}
for d in aegean.load('lineara'):
    o = O.get(d.id, {}); h = o.get('scribe')
    if not h or o.get('site') != 'Haghia Triada' or o.get('object') != 'Tablet': continue
    b = base(d.id); hand[b] = h
    toks = [t for t in d.tokens if t.kind.value != 'separator']
    for i, t in enumerate(toks):
        if t.kind.value == 'logogram':
            j = i + 1; nums = []
            while j < len(toks) and toks[j].kind.value == 'numeral': nums.append(toks[j].text); j += 1
            if nums: T[b].append(any(n in FR or '⁄' in n for n in nums))
c = collections.Counter()
for b, v in T.items(): c[hand[b]] += len(v)
keep = [b for b in T if c[hand[b]] >= 5]
def chi(hmap):
    hs = sorted({hmap[b] for b in keep})
    tab = np.array([[sum(x for b in keep if hmap[b] == h for x in T[b]), sum(1 - x for b in keep if hmap[b] == h for x in T[b])] for h in hs], float)
    ex = tab.sum(1, keepdims=True) * tab.sum(0) / tab.sum(); return float(((tab - ex) ** 2 / np.where(ex > 0, ex, 1)).sum())
obs = chi(hand); rng = random.Random(1); hl = [hand[b] for b in keep]; nl = []
for _ in range(10000):
    rng.shuffle(hl); nl.append(chi(dict(zip(keep, hl))))
nl = np.array(nl); print('tablets', len(keep), 'chi', round(obs, 1), 'null', round(float(nl.mean()), 1), 'p', ((nl >= obs).sum() + 1) / 10001)
