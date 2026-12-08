"""Does Linear A's sign-context structure fit a smaller vowel system? Score vowel agreement of each sign's
closest-context sign under different mergers of the Linear B vowels, against frequency-stratified shuffles.
Same on Linear B (cut to Linear A size) as a control."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, re, collections
import numpy as np
import aegean
def split(s):
    m = re.match(r"^([A-Z]*?)([AEIOU])(\d?)$", s.replace('₂', '2').replace('₃', '3')); return (m.group(1) + m.group(3), m.group(2)) if m else None
def words(c):
    W = []
    for d in aegean.load(c):
        for w in d.words:
            s = [x.upper().strip('[]?') for x in (w.signs or w.text.split('-'))]
            if len(s) >= 2 and all(s): W.append(s)
    return W
def neighbours(W):
    cnt = collections.Counter(x for w in W for x in w); signs = [s for s, c in cnt.items() if c >= 12]
    idx = {s: i for i, s in enumerate(signs)}; F = np.zeros((len(signs), 2 * len(signs) + 3))
    for w in W:
        for i, x in enumerate(w):
            if x not in idx: continue
            r = idx[x]
            if i > 0 and w[i-1] in idx: F[r, idx[w[i-1]]] += 1
            if i < len(w) - 1 and w[i+1] in idx: F[r, len(signs) + idx[w[i+1]]] += 1
            F[r, 2 * len(signs) + (0 if i == 0 else 2 if i == len(w) - 1 else 1)] += 1
    P = np.sqrt(F / F.sum(1, keepdims=True)); S = P @ P.T
    known = [s for s in signs if split(s) and split(s)[0] != '']
    nb = {s: max((t for t in known if t != s), key=lambda t: S[idx[s], idx[t]]) for s in known}
    return known, nb, cnt
SCHEMES = {'a e i o u': {}, 'e=i': {'E': 'I'}, 'o=u': {'O': 'U'}, 'e=i, o=u (a i u)': {'E': 'I', 'O': 'U'}, 'e=a': {'E': 'A'}, 'o=a': {'O': 'A'}}
def test(known, nb, cnt, scheme, rng):
    lab = {s: scheme.get(split(s)[1], split(s)[1]) for s in known}
    obs = np.mean([lab[s] == lab[nb[s]] for s in known])
    order = sorted(known, key=lambda s: cnt[s]); strata = [order[i:i+8] for i in range(0, len(order), 8)]
    null = []
    for _ in range(3000):
        l = {}
        for st in strata:
            v = [lab[s] for s in st]; rng.shuffle(v); l.update(zip(st, v))
        null.append(np.mean([l[s] == l[nb[s]] for s in known]))
    null = np.array(null)
    return dict(observed=round(float(obs), 3), null=round(float(null.mean()), 3), excess=round(float(obs - null.mean()), 3), z=round(float((obs - null.mean()) / null.std()), 2), p=round(float(((null >= obs).sum() + 1) / 3001), 4))
rng = random.Random(8)
WA = words('lineara'); WB = words('damos')
out = {}
kA = neighbours(WA)
out['Linear A'] = {k: test(*kA, v, rng) for k, v in SCHEMES.items()}
sub = [neighbours(random.Random(i).sample(WB, len(WA))) for i in range(5)]
out['Linear B (5 subsamples, mean)'] = {k: {m: round(float(np.mean([test(*s, v, rng)[m] for s in sub])), 3) for m in ('observed', 'null', 'excess', 'z', 'p')} for k, v in SCHEMES.items()}
for c, r in out.items():
    print(c)
    for k, v in r.items(): print('   ', k, v)
json.dump(out, open(ROOT + '/data/vowel_merge.json', 'w'), indent=1)
