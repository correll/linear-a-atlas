"""Method check on a third syllabary: Cypriot (Greek). Leave-one-out closest-context sign: same consonant /
same vowel rates against frequency-stratified shuffles; Linear A and Linear B cut to the Cypriot size."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, re, collections
import numpy as np
import aegean
def split(s):
    m = re.match(r"^([A-Z]*?)([AEIOU])(\d?)$", s.replace('₂', '2').replace('₃', '3')); return (m.group(1) + m.group(3), m.group(2)) if m else None
def words(c, keep=lambda i: True):
    W = []
    for d in aegean.load(c):
        if not keep(d.id): continue
        for w in d.words:
            s = [x.upper().strip('[]?') for x in (w.signs or w.text.split('-'))]
            if len(s) >= 2 and all(s) and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s): W.append(s)
    return W
def test(W, rng, minc=8, reps=2000):
    cnt = collections.Counter(x for w in W for x in w); signs = [s for s, c in cnt.items() if c >= minc]
    idx = {s: i for i, s in enumerate(signs)}; n = len(signs); F = np.zeros((n, 2 * n + 3))
    for w in W:
        for i, x in enumerate(w):
            if x not in idx: continue
            r = idx[x]
            if i > 0 and w[i-1] in idx: F[r, idx[w[i-1]]] += 1
            if i < len(w) - 1 and w[i+1] in idx: F[r, n + idx[w[i+1]]] += 1
            F[r, 2 * n + (0 if i == 0 else 2 if i == len(w) - 1 else 1)] += 1
    P = np.sqrt(F / F.sum(1, keepdims=True)); S = P @ P.T
    known = [s for s in signs if split(s) and split(s)[0] != '']
    nb = {s: max((t for t in known if t != s), key=lambda t: S[idx[s], idx[t]]) for s in known}
    order = sorted(known, key=lambda s: cnt[s]); strata = [order[i:i+8] for i in range(0, len(order), 8)]
    out = {}
    for part in (0, 1):
        lab = {s: split(s)[part] for s in known}; o = np.mean([lab[s] == lab[nb[s]] for s in known]); nl = []
        for _ in range(reps):
            l = {}
            for st in strata:
                v = [lab[s] for s in st]; rng.shuffle(v); l.update(zip(st, v))
            nl.append(np.mean([l[s] == l[nb[s]] for s in known]))
        nl = np.array(nl); out['consonant' if part == 0 else 'vowel'] = dict(observed=round(float(o), 3), null=round(float(nl.mean()), 3), p=round(float(((nl >= o).sum() + 1) / (reps + 1)), 4))
    out['signs'] = len(known); return out
rng = random.Random(3)
WC = words('cypriot'); WA = words('lineara'); WB = words('damos', lambda i: i.startswith('KN'))
res = {'Cypriot (Greek), %d words' % len(WC): test(WC, rng)}
for name, W in (('Linear A', WA), ('Linear B Knossos', WB)):
    runs = [test(random.Random(i).sample(W, len(WC)), rng, reps=500) for i in range(5)]
    res[name + ', 5 samples of %d words' % len(WC)] = {k: {m: round(float(np.mean([r[k][m] for r in runs])), 3) for m in ('observed', 'null', 'p')} for k in ('consonant', 'vowel')}
for k, v in res.items(): print(k, v)
json.dump(res, open(ROOT + '/data/company_cypriot.json', 'w'), indent=1)
