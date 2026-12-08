"""How well does a sign's company predict its consonant? k-nearest-neighbour vote over context profiles,
leave-one-out on signs with Linear B values (accuracy vs frequency-stratified shuffles), then the same
predictor applied to signs without an agreed value. Linear B run as a calibration."""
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
            if len(s) >= 2 and all(s): W.append(s)
    return W
def profile(W, minc=10):
    cnt = collections.Counter(x for w in W for x in w); signs = [s for s, c in cnt.items() if c >= minc]
    idx = {s: i for i, s in enumerate(signs)}; n = len(signs); F = np.zeros((n, 2 * n + 3))
    for w in W:
        for i, x in enumerate(w):
            if x not in idx: continue
            r = idx[x]
            if i > 0 and w[i-1] in idx: F[r, idx[w[i-1]]] += 1
            if i < len(w) - 1 and w[i+1] in idx: F[r, n + idx[w[i+1]]] += 1
            F[r, 2 * n + (0 if i == 0 else 2 if i == len(w) - 1 else 1)] += 1
    P = np.sqrt(F / F.sum(1, keepdims=True)); return signs, idx, P @ P.T, cnt
def vote(s, known, S, idx, lab, k):
    nb = sorted((t for t in known if t != s), key=lambda t: -S[idx[s], idx[t]])[:k]
    sc = collections.Counter()
    for r, t in enumerate(nb): sc[lab[t]] += S[idx[s], idx[t]]
    return sc.most_common(1)[0][0], [(t, round(float(S[idx[s], idx[t]]), 3)) for t in nb]
def evaluate(W, name, ks=(1, 3, 5), reps=10000, seed=0):
    rng = random.Random(seed)
    signs, idx, S, cnt = profile(W)
    known = [s for s in signs if split(s) and split(s)[0] != '']
    lab = {s: split(s)[0] for s in known}
    order = sorted(known, key=lambda s: cnt[s]); strata = [order[i:i+8] for i in range(0, len(order), 8)]
    out = {}
    for k in ks:
        acc = np.mean([vote(s, known, S, idx, lab, k)[0] == lab[s] for s in known]); nl = []
        for _ in range(reps):
            l = {}
            for st in strata:
                v = [lab[s] for s in st]; rng.shuffle(v); l.update(zip(st, v))
            nl.append(np.mean([vote(s, known, S, idx, l, k)[0] == l[s] for s in known]))
        nl = np.array(nl)
        out[f'k={k}'] = dict(accuracy=round(float(acc), 3), chance=round(float(nl.mean()), 3), p=round(float(((nl >= acc).sum() + 1) / (reps + 1)), 5))
    print(name, len(known), out)
    return dict(corpus=name, signs=len(known), loo=out), (signs, idx, S, cnt, known, lab)
WA = words('lineara'); WB = random.Random(1).sample(words('damos', lambda i: i.startswith('KN')), len(WA))
ra, (signs, idx, S, cnt, known, lab) = evaluate(WA, 'Linear A')
rb, _ = evaluate(WB, 'Linear B Knossos (same size)')
undeciphered = [s for s in signs if not split(s) or s in ('PU₂', 'PA₃', 'TA₂', 'RA₂', 'RA₃', 'QA', 'QE', 'ZA', 'ZU')]
pred = {}
for u in undeciphered:
    kn = [t for t in known if t != u]
    c, nb = vote(u, kn, S, idx, lab, 3)
    pred[u] = dict(count=cnt[u], predicted_consonant=c or 'vowel', neighbours=nb, linear_b_value=u if split(u) else None)
    print(u, cnt[u], c, nb)
json.dump(dict(linear_a=ra, linear_b=rb, predictions=pred), open(ROOT + '/data/sign_value_knn.json', 'w'), indent=1, ensure_ascii=False)
