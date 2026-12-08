"""H28: does Cretan Hieroglyphic, read with Davis's (2026, Table 9.2) CH->Linear A homomorph values, show the same
sign-company structure as Linear A? Correlation of similarity matrices over the mapped signs (Mantel, labels
permuted), with Linear A cut to the CH size as a ceiling and Linear B as a different-language comparison."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import re, json, random, collections
import numpy as np
import aegean
rng = random.Random(5)
txt = open('/home/claude/work/anchors/texts_CH_appendix.txt').read()
seqs = [m.group(1).split('-') for line in txt.splitlines() for m in re.finditer(r"(?<![\d-])((?:\d{3})(?:-\d{3})+)(?![\d-])", line)]
MAP = {"042": "A", "094": "E", "008": "I", "038": "JA", "007": "MI", "012": "MU", "052": "NE", "095": "RA", "031": "RE",
       "010": "RI", "070": "RO", "092": "RU", "019": "SA", "025": "TE", "049": "TI", "041": "WA", "005": "ZU", "017": "AU", "069": "RA₂"}
CH = [[MAP.get(x, 'ch' + x) for x in s] for s in seqs]
def words(c, keep=lambda i: True):
    W = []
    for d in aegean.load(c):
        if not keep(d.id): continue
        for w in d.words:
            s = [x.upper().strip('[]?') for x in (w.signs or w.text.split('-'))]
            if len(s) >= 2 and all(s): W.append(s)
    return W
def simmat(W, signs):
    allsig = sorted({x for w in W for x in w}); ci = {s: i for i, s in enumerate(allsig)}; idx = {s: i for i, s in enumerate(signs)}
    n = len(allsig); F = np.zeros((len(signs), 2 * n + 3))
    for w in W:
        for i, x in enumerate(w):
            if x not in idx: continue
            r = idx[x]
            if i > 0: F[r, ci[w[i-1]]] += 1
            if i < len(w) - 1: F[r, n + ci[w[i+1]]] += 1
            F[r, 2 * n + (0 if i == 0 else 2 if i == len(w) - 1 else 1)] += 1
    return F
def mantel(W1, W2, signs, reps=2000):
    # profiles must live in a shared feature space: use position + neighbours restricted to the mapped signs
    def prof(W):
        idx = {s: i for i, s in enumerate(signs)}; n = len(signs); F = np.zeros((n, 2 * n + 3))
        for w in W:
            for i, x in enumerate(w):
                if x not in idx: continue
                r = idx[x]
                if i > 0 and w[i-1] in idx: F[r, idx[w[i-1]]] += 1
                if i < len(w) - 1 and w[i+1] in idx: F[r, n + idx[w[i+1]]] += 1
                F[r, 2 * n + (0 if i == 0 else 2 if i == len(w) - 1 else 1)] += 1
        P = np.sqrt(F / np.maximum(F.sum(1, keepdims=True), 1)); return P @ P.T
    A = prof(W1); B = prof(W2); iu = np.triu_indices(len(signs), 1)
    r = np.corrcoef(A[iu], B[iu])[0, 1]; null = []
    for _ in range(reps):
        p = rng.sample(range(len(signs)), len(signs)); null.append(np.corrcoef(A[iu], B[np.ix_(p, p)][iu])[0, 1])
    null = np.array(null); return round(float(r), 3), round(float(((null >= r).sum() + 1) / (reps + 1)), 4)
chc = collections.Counter(x for w in CH for x in w)
WA = words('lineara'); WB = words('damos', lambda i: i.startswith('KN'))
lac = collections.Counter(x for w in WA for x in w)
signs = sorted(v for v in MAP.values() if chc[v] >= 5 and lac[v] >= 10)
print('signs', len(signs), signs, 'CH tokens on them', sum(chc[s] for s in signs))
res = dict(signs=signs)
res['CH vs Linear A'] = mantel(CH, WA, signs)
ntok = len(CH)
res['Linear A sample (same number of groups as CH) vs rest of Linear A'] = [mantel(*(lambda s: (s[:ntok], s[ntok:]))(random.Random(i).sample(WA, len(WA))), signs, 500) for i in range(5)]
res['CH vs Linear B Knossos'] = mantel(CH, WB, signs)
res['CH with values shuffled among the mapped signs vs Linear A (5 draws)'] = []
for i in range(5):
    vals = list(MAP.values()); random.Random(100 + i).shuffle(vals); m2 = dict(zip(MAP, vals))
    CH2 = [[m2.get(x, 'ch' + x) for x in s] for s in seqs]
    res['CH with values shuffled among the mapped signs vs Linear A (5 draws)'].append(mantel(CH2, WA, signs, 500))
print(json.dumps(res, indent=0))
json.dump(res, open(ROOT + '/data/ch_company.json', 'w'), indent=1)
