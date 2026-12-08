"""Export sign-company similarity matrices (Linear A, and Linear B Knossos text cut to Linear A's size) ordered
by Linear B consonant series, for the heatmap on the Stats page."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random, collections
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
def mat(W, signs):
    idx = {s: i for i, s in enumerate(signs)}; F = np.zeros((len(signs), 2 * len(signs) + 3))
    for w in W:
        for i, x in enumerate(w):
            if x not in idx: continue
            r = idx[x]
            if i > 0 and w[i-1] in idx: F[r, idx[w[i-1]]] += 1
            if i < len(w) - 1 and w[i+1] in idx: F[r, len(signs) + idx[w[i+1]]] += 1
            F[r, 2 * len(signs) + (0 if i == 0 else 2 if i == len(w) - 1 else 1)] += 1
    P = np.sqrt(F / np.maximum(F.sum(1, keepdims=True), 1)); return P @ P.T
WA = words('lineara'); WB = random.Random(0).sample(words('damos', lambda i: i.startswith('KN')), len(WA))
out = {}
for name, W in (('Linear A', WA), ('Linear B (Knossos, same number of words)', WB)):
    cnt = collections.Counter(x for w in W for x in w)
    signs = [s for s, c in cnt.items() if c >= 12 and split(s) and split(s)[0] != '']
    order = ['D', 'J', 'K', 'M', 'N', 'P', 'Q', 'R', 'S', 'T', 'W', 'Z']
    signs = sorted(signs, key=lambda s: (order.index(split(s)[0].rstrip('23')) if split(s)[0].rstrip('23') in order else 99, split(s)[0], 'AEIOU'.index(split(s)[1])))
    S = mat(W, signs)
    # double-centre (remove each sign's overall similarity to everything), then scale
    np.fill_diagonal(S, np.nan)
    Z = S - np.nanmean(S, 1, keepdims=True) - np.nanmean(S, 0, keepdims=True) + np.nanmean(S)
    Z = np.nan_to_num(Z / np.nanstd(Z))
    out[name] = dict(signs=signs, series=[split(s)[0] for s in signs], z=[[round(float(v), 2) for v in row] for row in Z])
json.dump(out, open(ROOT + '/data/company_matrix.json', 'w'), ensure_ascii=False)
print({k: len(v['signs']) for k, v in out.items()})
