"""Can a sign's company predict its sound? Each syllabic sign gets a context profile (which signs precede and follow
it inside words, and its position in the word). Leave-one-out on signs with Linear B values: does the most similar
sign share the vowel or the consonant more than chance? If yes, apply to undeciphered signs (*301, *118, ...)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, collections, random, math
import numpy as np
import aegean
def split(s):
    m = re.match(r"^([A-Z]*?)([AEIOU])(\d?)$", s.replace('₂', '2').replace('₃', '3'))
    return (m.group(1) + m.group(3), m.group(2)) if m else None
W = []
for d in aegean.load('lineara'):
    for w in d.words:
        s = [x.upper().strip('[]?') for x in (w.signs or w.text.split('-'))]
        if len(s) >= 2 and all(s): W.append(s)
cnt = collections.Counter(x for w in W for x in w)
signs = [s for s, c in cnt.items() if c >= 12]
idx = {s: i for i, s in enumerate(signs)}
ctx = sorted(set(signs)); ci = {s: i for i, s in enumerate(ctx)}
F = np.zeros((len(signs), 2 * len(ctx) + 3))
for w in W:
    for i, x in enumerate(w):
        if x not in idx: continue
        r = idx[x]
        if i > 0 and w[i-1] in ci: F[r, ci[w[i-1]]] += 1
        if i < len(w) - 1 and w[i+1] in ci: F[r, len(ctx) + ci[w[i+1]]] += 1
        F[r, 2 * len(ctx) + (0 if i == 0 else 2 if i == len(w) - 1 else 1)] += 1
P = F / F.sum(1, keepdims=True)
P = np.sqrt(P)  # Hellinger
S = P @ P.T
known = [s for s in signs if split(s)]
unknown = [s for s in signs if not split(s)]
def loo(sv, labels):
    hitv = hitc = 0; n = 0
    for s in known:
        others = [t for t in known if t != s]
        best = max(others, key=lambda t: S[idx[s], idx[t]])
        a, b = labels[s], labels[best]
        hitv += a[1] == b[1]; hitc += a[0] == b[0]; n += 1
    return hitv / n, hitc / n
lab = {s: split(s) for s in known}
ov, oc = loo(S, lab)
rng = random.Random(2); nv = []; nc = []
vals = list(lab.values())
for _ in range(2000):
    sh = vals[:]; rng.shuffle(sh); l2 = dict(zip(known, sh)); a, b = loo(S, l2); nv.append(a); nc.append(b)
nv = np.array(nv); nc = np.array(nc)
res = dict(signs=len(signs), known=len(known), vowel_match=round(ov, 3), vowel_null=round(float(nv.mean()), 3), p_vowel=round(float(((nv >= ov).sum() + 1) / 2001), 4),
           consonant_match=round(oc, 3), consonant_null=round(float(nc.mean()), 3), p_consonant=round(float(((nc >= oc).sum() + 1) / 2001), 4))
print(res)
pred = {}
for u in unknown:
    nb = sorted(known, key=lambda t: -S[idx[u], idx[t]])[:5]
    pred[u] = dict(count=cnt[u], nearest=[(t, round(float(S[idx[u], idx[t]]), 3)) for t in nb],
                   vowel_vote=collections.Counter(lab[t][1] for t in nb).most_common(2))
    print(u, cnt[u], pred[u]['nearest'], pred[u]['vowel_vote'])
res['unknown'] = pred
json.dump(res, open(ROOT + '/data/sign_neighbors.json', 'w'), indent=1, ensure_ascii=False)
