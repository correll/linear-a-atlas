"""H17: does the Phaistos Disc, read with Davis's 14 homomorph values (Table 8.2), keep the same sign company as
Linear A? Same Mantel test as for Hieroglyphic, with Linear A samples of the Disc's size as the ceiling."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections
import numpy as np
import aegean
rng = random.Random(7)
DISC = json.load(open('/home/claude/work/disc_text.json'))
DAVIS = {"19": "DA", "31": "KU", "34": "PI", "12": "QE", "45": "RA₂", "22": "SA", "35": "TE", "25": "*86",
         "08": "I", "16": "KI", "29": "MA", "23": "NA", "36": "NI", "07": "TI"}
seqs = [[s.zfill(2) for s in g if s not in ("46", "??")] for side in ("side_a", "side_b") for g in DISC[side]]
def read(mp): return [[mp.get(x, 'pd' + x) for x in s] for s in seqs]
def words(c):
    W = []
    for d in aegean.load(c):
        for w in d.words:
            s = [x.upper().strip('[]?') for x in (w.signs or w.text.split('-'))]
            if len(s) >= 2 and all(s): W.append(s)
    return W
def prof(W, signs):
    idx = {s: i for i, s in enumerate(signs)}; n = len(signs); F = np.zeros((n, 2 * n + 3))
    for w in W:
        for i, x in enumerate(w):
            if x not in idx: continue
            r = idx[x]
            if i > 0 and w[i-1] in idx: F[r, idx[w[i-1]]] += 1
            if i < len(w) - 1 and w[i+1] in idx: F[r, n + idx[w[i+1]]] += 1
            F[r, 2 * n + (0 if i == 0 else 2 if i == len(w) - 1 else 1)] += 1
    P = np.sqrt(F / np.maximum(F.sum(1, keepdims=True), 1)); return P @ P.T
def mantel(W1, W2, signs, reps=2000):
    A = prof(W1, signs); B = prof(W2, signs); iu = np.triu_indices(len(signs), 1)
    r = np.corrcoef(A[iu], B[iu])[0, 1]; null = []
    for _ in range(reps):
        p = rng.sample(range(len(signs)), len(signs)); null.append(np.corrcoef(A[iu], B[np.ix_(p, p)][iu])[0, 1])
    null = np.array(null); return round(float(r), 3), round(float(((null >= r).sum() + 1) / (reps + 1)), 4)
WA = words('lineara'); D = read(DAVIS)
dc = collections.Counter(x for w in D for x in w)
signs = sorted(v for v in DAVIS.values() if dc[v] >= 3)
print(len(seqs), 'Disc words; mapped signs used', signs, sum(dc[s] for s in signs))
res = dict(signs=signs, disc_words=len(seqs))
res['Disc (Davis values) vs Linear A'] = mantel(D, WA, signs)
res['Linear A samples of the Disc size vs rest of Linear A'] = [mantel(*(lambda s: (s[:len(seqs)], s[len(seqs):]))(random.Random(i).sample(WA, len(WA))), signs, 500) for i in range(5)]
res['Disc with values shuffled (5 draws)'] = []
for i in range(5):
    v = list(DAVIS.values()); random.Random(50 + i).shuffle(v)
    res['Disc with values shuffled (5 draws)'].append(mantel(read(dict(zip(DAVIS, v))), WA, signs, 500))
print({k: v for k, v in res.items() if k != 'signs'})
json.dump(res, open(ROOT + '/data/disc_company.json', 'w'), indent=1)
