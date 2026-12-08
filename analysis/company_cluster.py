"""Global check for the sign-company finding: cluster all syllabic signs by company (average linkage, as many
clusters as label classes) and compare with Linear B consonant / vowel labels (adjusted Rand index), against
frequency-stratified label shuffles. Linear A, Linear B (Knossos, Linear A size) and Cypriot."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import random, numpy as np
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import adjusted_rand_score as ARI
exec(open(ROOT + '/analysis/sign_value_knn.py').read().split("WA = words")[0])
def test(W, name, part=0, reps=1000):
    signs, idx, S, cnt = profile(W, minc=10)
    known = [s for s in signs if split(s) and split(s)[0] != '']
    D = 1 - S[np.ix_([idx[s] for s in known], [idx[s] for s in known])]
    lab = [split(s)[part] for s in known]
    cl = AgglomerativeClustering(n_clusters=len(set(lab)), metric='precomputed', linkage='average').fit_predict(D)
    o = ARI(lab, cl); order = sorted(range(len(known)), key=lambda i: cnt[known[i]]); strata = [order[i:i+8] for i in range(0, len(order), 8)]
    rng = random.Random(1); nl = []
    for _ in range(reps):
        l = lab[:]
        for st in strata:
            v = [lab[i] for i in st]; rng.shuffle(v)
            for i, x in zip(st, v): l[i] = x
        nl.append(ARI(l, cl))
    nl = np.array(nl); print(name, 'consonant' if part == 0 else 'vowel', len(known), round(o, 3), 'null', round(nl.mean(), 3), 'p', ((nl >= o).sum() + 1) / (reps + 1))
WA = words('lineara'); WB = random.Random(1).sample(words('damos', lambda i: i.startswith('KN')), len(WA)); WC = words('cypriot')
for p in (0, 1):
    test(WA, 'Linear A', p); test(WB, 'Linear B', p); test(WC, 'Cypriot', p)
