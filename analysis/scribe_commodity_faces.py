"""Re-check of 'Scribes lean towards particular goods' with the faces of one tablet merged into one document
(faces share hand and often goods, so counting them separately inflates the association).
MI between hand and commodity over (tablet, commodity) pairs; goods sets shuffled among tablets of the same site. Repeated with each hand left out (Z340). Writes data/scribe_commodity_faces.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random, math, re
import numpy as np
O = [o for o in sorted(json.load(open(ROOT + '/data/objects.json')), key=lambda o: o['id']) if o.get('object') == 'Tablet' and o.get('scribe') and o.get('commodities')]
base = lambda k: re.sub(r'[a-e]$', '', k.split('+')[0])
def build(merge):
    D = {}
    for o in O:
        k = base(o['id']) if merge else o['id']
        d = D.setdefault(k, dict(hand=o['scribe'], site=o['site'], goods=set()))
        d['goods'] |= set(o['commodities'])
    c = collections.Counter(d['hand'] for d in D.values())
    return [d for d in D.values() if c[d['hand']] >= 2]
def mi(docs):
    P = [(d['hand'], g) for d in docs for g in d['goods']]; n = len(P)
    a = collections.Counter(x for x, _ in P); b = collections.Counter(y for _, y in P); j = collections.Counter(P)
    return sum(v / n * math.log(v * n / (a[x] * b[y])) for (x, y), v in j.items())
DRAWS = 100000   # Z340, amendment 1
def test(docs, rng):
    obs = mi(docs); bysite = collections.defaultdict(list)
    for i, d in enumerate(docs): bysite[d['site']].append(i)
    nl = []
    for _ in range(DRAWS):
        g = [d['goods'] for d in docs]
        for s, idx in bysite.items():
            v = [g[i] for i in idx]; rng.shuffle(v)
            for i, x in zip(idx, v): g[i] = x
        nl.append(mi([dict(hand=d['hand'], goods=x) for d, x in zip(docs, g)]))
    nl = np.array(nl); return dict(documents=len(docs), hands=len({d['hand'] for d in docs}), mi=round(obs, 3), null=round(float(nl.mean()), 3), p=round(float(((nl >= obs - 1e-12).sum() + 1) / (DRAWS + 1)), 4))
if __name__ == "__main__":
    rng = random.Random(5); out = {}
    for merge in (False, True):
        key = 'faces merged' if merge else 'faces separate'; out[key] = test(build(merge), rng); print(key, out[key])
    docs = build(True); out['one hand left out (Z340)'] = L = {}   # key data/z340_key.json
    for h in sorted({d['hand'] for d in docs}): L[h] = test([d for d in docs if d['hand'] != h], random.Random("Z340 " + h)); print(h, L[h], flush=True)
    w = [h for h in L if L[h]['p'] >= .05]; out['verdict'] = "DOES NOT HANG ON ONE HAND" if not w else "HANGS ON " + ", ".join(w)
    print(out['verdict']); out['draws'] = DRAWS; json.dump(out, open(ROOT + '/data/scribe_commodity_faces.json', 'w'), indent=1)
