"""Do scribes differ in how often they write fractions, beyond what their goods explain?
Entries (commodity sign + quantity) on Haghia Triada tablets with a known hand. Statistic: chi-square of
hand x (fraction / whole) ; null: hands shuffled among entries of the same commodity and size class (whole part <5, 5-19, 20+)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, re
import numpy as np
import aegean
rng = random.Random(21)
FR = set("¹⁄₂ ¹⁄₄ ¹⁄₈ ³⁄₄ ¹⁄₃ ²⁄₃ ¹⁄₅ ¹⁄₆ ¹⁄₁₆ ³⁄₈ ≈".split())
O = {o['id']: o for o in json.load(open(ROOT + '/data/objects.json'))}
E = []
for d in aegean.load('lineara'):
    o = O.get(d.id, {}); h = o.get('scribe')
    if not h or o.get('site') != 'Haghia Triada' or o.get('object') != 'Tablet': continue
    toks = [t for t in d.tokens if t.kind.value != 'separator']
    for i, t in enumerate(toks):
        if t.kind.value == 'logogram':
            j = i + 1; nums = []
            while j < len(toks) and toks[j].kind.value == 'numeral': nums.append(toks[j].text); j += 1
            if nums:
                whole = sum(int(n) for n in nums if n.isdigit())
                size = 'lt5' if whole < 5 else 'lt20' if whole < 20 else 'ge20'
                E.append((h, t.text.split('+')[0] + '|' + size, any(n in FR or '⁄' in n for n in nums)))
def chi(E):
    hands = sorted({e[0] for e in E}); T = np.array([[sum(1 for e in E if e[0] == h and e[2] == f) for f in (True, False)] for h in hands], float)
    ex = T.sum(1, keepdims=True) * T.sum(0) / T.sum(); return float(((T - ex) ** 2 / np.where(ex > 0, ex, 1)).sum())
# keep hands with >= 5 entries
c = collections.Counter(e[0] for e in E); E = [e for e in E if c[e[0]] >= 5]
obs = chi(E); bycom = collections.defaultdict(list)
for k, e in enumerate(E): bycom[e[1]].append(k)
null = []
for _ in range(10000):
    hs = [e[0] for e in E]
    for com, ks in bycom.items():
        v = [hs[k] for k in ks]; rng.shuffle(v)
        for k, x in zip(ks, v): hs[k] = x
    null.append(chi([(h, e[1], e[2]) for h, e in zip(hs, E)]))
null = np.array(null)
per = {h: [sum(1 for e in E if e[0] == h and e[2]), sum(1 for e in E if e[0] == h)] for h in sorted({e[0] for e in E})}
res = dict(entries=len(E), hands=len(per), chi2=round(obs, 1), null_mean=round(float(null.mean()), 1), p=round(float(((null >= obs).sum() + 1) / 10001), 4), per_hand=per)
print(json.dumps(res, indent=0))
json.dump(res, open(ROOT + '/data/scribe_fractions.json', 'w'), indent=1)
