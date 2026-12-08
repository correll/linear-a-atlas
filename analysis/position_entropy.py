"""How concentrated are word endings? Entropy of the first, middle and last sign of words (word types, 3+ signs),
Linear A vs Linear B Knossos and Pylos, and Cypriot (Greek), each from samples of the same number of words of text."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, math, re
import numpy as np
import aegean
def words(c, keep=lambda i: True):
    W = []
    for d in aegean.load(c):
        if not keep(d.id): continue
        for w in d.words:
            s = [x.upper().strip('[]?') for x in (w.signs or w.text.split('-'))]
            if len(s) >= 3 and all(s) and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s): W.append(tuple(s))
    return W
def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())
def ent(W):
    T = sorted(set(W))
    return dict(first=H(collections.Counter(w[0] for w in T)), middle=H(collections.Counter(x for w in T for x in w[1:-1])), last=H(collections.Counter(w[-1] for w in T)), types=len(T),
                top5_last_share=sum(v for _, v in collections.Counter(w[-1] for w in T).most_common(5)) / len(T))
C = {'Linear A': words('lineara'), 'Linear B Knossos': words('damos', lambda i: i.startswith('KN')), 'Linear B Pylos': words('damos', lambda i: i.startswith('PY')), 'Cypriot (Greek)': words('cypriot')}
n = min(len(v) for v in C.values()); print({k: len(v) for k, v in C.items()}, 'sample', n)
res = {}
for k, W in C.items():
    runs = [ent(random.Random(i).sample(W, n)) for i in range(20)]
    res[k] = {m: round(float(np.mean([r[m] for r in runs])), 3) for m in runs[0]}
    print(k, res[k])
json.dump(dict(sample_words=n, results=res), open(ROOT + '/data/position_entropy.json', 'w'), indent=1)
# control: Linear B words written just before VIR or MUL (people, mostly personal names)
N = []
for d in aegean.load('damos'):
    if d.id[:2] not in ('KN', 'PY'): continue
    toks = [t for t in d.tokens if t.kind.value != 'separator']
    for i, t in enumerate(toks[:-1]):
        if t.kind.value == 'word' and toks[i + 1].kind.value == 'logogram' and toks[i + 1].text.split('+')[0] in ('VIR', 'MUL'):
            s = [x.upper().strip('[]?') for x in t.text.split('-')]
            if len(s) >= 3 and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s): N.append(tuple(s))
T = sorted(set(N)); runs = [ent(random.Random(i).sample(T, min(255, len(T)))) for i in range(30)]
res['Linear B words before VIR/MUL'] = {m: round(float(np.mean([r[m] for r in runs])), 3) for m in runs[0]}
print('names control', res['Linear B words before VIR/MUL'])
json.dump(dict(sample_words=n, results=res), open(ROOT + '/data/position_entropy.json', 'w'), indent=1)
# word length of undamaged word types (2+ signs)
def wlen(c, keep=lambda i: True):
    W = set()
    for d in aegean.load(c):
        if not keep(d.id): continue
        for w in d.words:
            raw = list(w.signs or w.text.split('-'))
            if any(ch in w.text + ''.join(raw) for ch in '[]?'): continue
            s = tuple(x.upper() for x in raw)
            if len(s) >= 2 and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s): W.add(s)
    L = [len(w) for w in W]; return dict(types=len(L), mean=round(float(np.mean(L)), 2), two_sign_share=round(L.count(2) / len(L), 2))
res['word_length'] = {'Linear A': wlen('lineara'), 'Linear B Knossos': wlen('damos', lambda i: i.startswith('KN')), 'Linear B Pylos': wlen('damos', lambda i: i.startswith('PY')), 'Cypriot (Greek)': wlen('cypriot')}
print(res['word_length'])
json.dump(dict(sample_words=n, results=res), open(ROOT + '/data/position_entropy.json', 'w'), indent=1)
