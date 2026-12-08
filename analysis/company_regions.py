"""One language? Sign-company similarity matrices built separately from Haghia Triada words and from all other
Linear A words; correlation of the two matrices (over signs common to both) vs Linear B Knossos vs Pylos, with
equal-size word samples. Null: correlation after permuting sign labels in one matrix (Mantel)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import random, collections, json
import numpy as np
import aegean
rng = random.Random(11)
O = {o['id']: o['site'] for o in json.load(open(ROOT + '/data/objects.json'))}
def words(c, keep):
    W = []
    for d in aegean.load(c):
        if not keep(d.id): continue
        for w in d.words:
            s = [x.upper().strip('[]?') for x in (w.signs or w.text.split('-'))]
            if len(s) >= 2 and all(s): W.append(s)
    return W
def simmat(W, signs):
    idx = {s: i for i, s in enumerate(signs)}; F = np.zeros((len(signs), 2 * len(signs) + 3))
    for w in W:
        for i, x in enumerate(w):
            if x not in idx: continue
            r = idx[x]
            if i > 0 and w[i-1] in idx: F[r, idx[w[i-1]]] += 1
            if i < len(w) - 1 and w[i+1] in idx: F[r, len(signs) + idx[w[i+1]]] += 1
            F[r, 2 * len(signs) + (0 if i == 0 else 2 if i == len(w) - 1 else 1)] += 1
    P = np.sqrt(F / np.maximum(F.sum(1, keepdims=True), 1)); return P @ P.T
def compare(W1, W2, name, mincount=8, n=None):
    n = n or min(len(W1), len(W2)); W1 = rng.sample(W1, n); W2 = rng.sample(W2, n)
    c1 = collections.Counter(x for w in W1 for x in w); c2 = collections.Counter(x for w in W2 for x in w)
    signs = sorted(s for s in set(c1) & set(c2) if c1[s] >= mincount and c2[s] >= mincount)
    A = simmat(W1, signs); B = simmat(W2, signs); iu = np.triu_indices(len(signs), 1)
    r = np.corrcoef(A[iu], B[iu])[0, 1]; null = []
    for _ in range(10000):
        p = rng.sample(range(len(signs)), len(signs)); Bp = B[np.ix_(p, p)]; null.append(np.corrcoef(A[iu], Bp[iu])[0, 1])
    null = np.array(null)
    out = dict(comparison=name, words_each=n, signs=len(signs), r=round(float(r), 3), null_mean=round(float(null.mean()), 3), p=round(float(((null >= r).sum() + 1) / 10001), 4))
    print(out); return out
HT = words('lineara', lambda i: O.get(i, '') == 'Haghia Triada'); RE = words('lineara', lambda i: O.get(i, '') not in ('Haghia Triada', ''))
KN = words('damos', lambda i: i.startswith('KN')); PY = words('damos', lambda i: i.startswith('PY'))
print(len(HT), len(RE), len(KN), len(PY))
res = [compare(HT, RE, 'Linear A: Haghia Triada vs rest of Crete')]
kp = [compare(KN, PY, 'Linear B: Knossos vs Pylos, %d words each' % len(RE), n=len(RE)) for _ in range(5)]
res.append(dict(comparison=kp[0]['comparison'] + ' (5 draws)', words_each=len(RE), r=round(float(np.mean([x['r'] for x in kp])), 3), r_range=[min(x['r'] for x in kp), max(x['r'] for x in kp)], signs=kp[0]['signs']))
la = [compare(HT + RE, KN + PY, 'Linear A vs Linear B, %d words each' % len(RE), n=len(RE)) for _ in range(5)]
res.append(dict(comparison=la[0]['comparison'] + ' (5 draws)', words_each=len(RE), r=round(float(np.mean([x['r'] for x in la])), 3), r_range=[min(x['r'] for x in la), max(x['r'] for x in la)], signs=la[0]['signs']))
print(res)
json.dump(res, open(ROOT + '/data/company_regions.json', 'w'), indent=1)
