"""Linear A words of 3+ signs found in Linear B: Knossos vs Pylos vs Thebes, against shuffled sign values."""
import aegean, collections, random, json
import numpy as np
rng = random.Random(5)
LA = set()
for d in aegean.load('lineara'):
    for w in d.words:
        if len(w.signs) >= 3 and not any(s.startswith('*') or '+' in s for s in w.signs): LA.add(tuple(w.signs))
voc = {k: set() for k in ('KN', 'PY', 'TH', 'MY')}
for d in aegean.load('damos'):
    p = d.id.split()[0]
    if p in voc:
        for w in d.words: voc[p].add(w.text.upper())
syll = sorted({s for w in LA for s in w})
def ov(m):
    c = collections.Counter()
    for w in LA:
        t = '-'.join(m[s] for s in w)
        for k, v in voc.items():
            if t in v: c[k] += 1
    return c
obs = ov({s: s for s in syll})
null = []
for _ in range(10000):
    p = syll[:]; rng.shuffle(p); null.append(ov(dict(zip(syll, p))))
res = {}
for k in voc:
    a = np.array([n[k] for n in null])
    res[k] = dict(vocab=len(voc[k]), observed=obs[k], shuffled_mean=round(float(a.mean()), 2), p=round(float(((a >= obs[k]).sum() + 1) / (len(a) + 1)), 4))
d_obs = obs['KN'] - obs['PY'] * len(voc['KN']) / len(voc['PY'])
d_null = np.array([n['KN'] - n['PY'] * len(voc['KN']) / len(voc['PY']) for n in null])
res['kn_excess_over_py'] = dict(observed=round(d_obs, 2), shuffled_mean=round(float(d_null.mean()), 2), p=round(float(((d_null >= d_obs).sum() + 1) / (len(d_null) + 1)), 4))
res['words'] = {k: sorted('-'.join(w) for w in LA if '-'.join(w) in voc[k]) for k in voc}
print(json.dumps(res, indent=0))
json.dump(res, open('anchors/kn_py3.json', 'w'), indent=1)
