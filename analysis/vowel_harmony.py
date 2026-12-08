"""Vowel agreement between neighbouring syllables: share of adjacent sign pairs inside words with the same
(Linear B) vowel, against the same words with signs reshuffled within position classes (first/middle/last)
across the corpus. Linear A vs Linear B (Knossos, Pylos) and Cypriot, word types, equal-size samples."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, re, collections
import numpy as np
import aegean
def split(s):
    m = re.match(r"^([A-Z]*?)([AEIOU])(\d?)$", s.replace('₂', '2').replace('₃', '3')); return (m.group(1) + m.group(3), m.group(2)) if m else None
def words(c, keep=lambda i: True):
    W = set()
    for d in aegean.load(c):
        if not keep(d.id): continue
        for w in d.words:
            raw = list(w.signs or w.text.split('-'))
            if any(ch in w.text + ''.join(raw) for ch in '[]?'): continue
            s = tuple(x.upper() for x in raw)
            if len(s) >= 2 and all(split(x) for x in s): W.add(s)
    return sorted(W)
def agree(W):
    a = n = 0
    for w in W:
        for x, y in zip(w, w[1:]):
            n += 1; a += split(x)[1] == split(y)[1]
    return a / n
def shuffled(W, rng):
    pos = collections.defaultdict(list)
    for w in W:
        for i, x in enumerate(w): pos[(0 if i == 0 else 2 if i == len(w) - 1 else 1)].append(x)
    for v in pos.values(): rng.shuffle(v)
    it = {k: iter(v) for k, v in pos.items()}
    return [tuple(next(it[(0 if i == 0 else 2 if i == len(w) - 1 else 1)]) for i in range(len(w))) for w in W]
rng = random.Random(9)
C = {'Linear A': words('lineara'), 'Linear B Knossos': words('damos', lambda i: i.startswith('KN')), 'Linear B Pylos': words('damos', lambda i: i.startswith('PY')), 'Cypriot (Greek)': words('cypriot')}
n = min(len(v) for v in C.values()); print({k: len(v) for k, v in C.items()}, n)
res = {}
for k, W in C.items():
    obs = []; nul = []
    for i in range(10):
        S = random.Random(i).sample(W, n); obs.append(agree(S)); nul.append(np.mean([agree(shuffled(S, rng)) for _ in range(50)]))
    res[k] = dict(same_vowel=round(float(np.mean(obs)), 3), shuffled=round(float(np.mean(nul)), 3), ratio=round(float(np.mean(obs) / np.mean(nul)), 2))
    print(k, res[k])
json.dump(dict(sample_words=n, results=res), open(ROOT + '/data/vowel_harmony.json', 'w'), indent=1)
# adjacent identical signs (reduplication), same samples and controls
def rep(W):
    n = a = 0
    for w in W:
        for x, y in zip(w, w[1:]): n += 1; a += x == y
    return a / n
red = {}
for k, W in C.items():
    o = rep(W); nl = np.mean([rep(shuffled(W, rng)) for _ in range(100)])
    red[k] = dict(share=round(o, 4), shuffled=round(float(nl), 4), ratio=round(float(o / nl), 2))
print('reduplication', red)
d = json.load(open(ROOT + '/data/vowel_harmony.json')); d['reduplication'] = red
json.dump(d, open(ROOT + '/data/vowel_harmony.json', 'w'), indent=1)
