"""Size-matched Linear B control for 'affixinventory': Knossos tablets drawn at random (whole tablets) until their
vocabulary reaches Linear A's 782 words, five draws; the affix test of affix_inventory.py on each (200 shuffles).
Writes data/affix_kn_subsets.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, random, io, contextlib, json, re
sys.path.insert(0, ROOT + "/analysis")
with contextlib.redirect_stdout(io.StringIO()):
    import affix_inventory as A
import aegean
docs = [d for d in aegean.load('damos') if d.id.startswith('KN')]
def dvocab(d):
    V = set()
    for w in d.words:
        raw = list(w.signs or w.text.split('-'))
        if any(ch in w.text + ''.join(raw) for ch in '[]?⸤⸥'): continue
        if getattr(w, 'status', None) is not None and getattr(w.status, 'value', 'certain') not in ('certain', 'clear'): continue
        s = tuple(x.upper() for x in raw)
        if len(s) >= 2 and all(s) and not any('*' in x or '+' in x or not x.isalpha() and not x[-1] in '₂₃' for x in s): V.add(s)
    return V
DV = [dvocab(d) for d in docs]
rng = random.Random(4); res = []
for rep in range(5):
    idx = list(range(len(docs))); rng.shuffle(idx); V = set()
    for i in idx:
        if len(V) >= 782: break
        V |= DV[i]
    with contextlib.redirect_stdout(io.StringIO()): r = A.run(V, 'KNsub', 200)
    row = {k: dict(pairs=sum(x['pairs'] for x in r[k]), expected=round(sum(x['expected'] for x in r[k]), 1), significant=[x['sign'] for x in r[k] if x['q'] < 0.05]) for k in ('prefix', 'suffix')}
    print(len(V), row); res.append(dict(vocab=len(V), **row))
json.dump(res, open(ROOT + '/data/affix_kn_subsets.json', 'w'), indent=1, ensure_ascii=False)
