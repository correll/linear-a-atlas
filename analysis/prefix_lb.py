"""Prefix pairs (w and X-w both attested) in Linear A vs Linear B, each against pseudo-vocabularies made by
shuffling signs among words of the same length position by position (keeps positional sign frequencies)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import random, collections, json
import numpy as np
import aegean
rng = random.Random(6)
def vocab(c, pref=None):
    V = set()
    for d in aegean.load(c):
        if pref and not d.id.startswith(pref): continue
        for w in d.words:
            raw = list(w.signs or w.text.split('-'))
            if any(ch in w.text + ''.join(raw) for ch in '[]?⸤⸥'): continue
            if getattr(w, 'status', None) is not None and getattr(w.status, 'value', 'certain') not in ('certain', 'clear'): continue
            s = tuple(x.upper() for x in raw)
            if len(s) >= 2 and all(s) and not any('*' in x or '+' in x or not x.isalpha() and not x[-1] in '₂₃' for x in s): V.add(s)
    return V
def pairs(V):
    c = collections.Counter()
    for w in V:
        if len(w) >= 3 and w[1:] in V: c[w[0]] += 1
    return c
def pseudo(V):
    bylen = collections.defaultdict(list)
    for w in sorted(V): bylen[len(w)].append(list(w))
    out = set()
    for L, ws in bylen.items():
        cols = [[w[i] for w in ws] for i in range(L)]
        for c in cols: rng.shuffle(c)
        out |= {tuple(c[j] for c in cols) for j in range(len(ws))}
    return out
def run(V, name, n=200):
    obs = pairs(V); sims = collections.defaultdict(list)
    for _ in range(n):
        p = pairs(pseudo(V))
        for k in set(p) | set(obs): sims[k].append(p.get(k, 0))
    rows = []
    for k, v in obs.items():
        s = np.array(sims[k] + [0] * (n - len(sims[k])))
        rows.append(dict(prefix=k, pairs=v, expected=round(float(s.mean()), 2), ratio=round(v / max(s.mean(), 0.1), 1), p=round(float(((s >= v).sum() + 1) / (n + 1)), 4)))
    rows.sort(key=lambda r: -r['ratio'])
    tot = sum(obs.values()); te = sum(np.mean(sims[k]) for k in sims)
    print(name, 'vocab', len(V), 'all prefix pairs', tot, 'expected', round(te, 1))
    for r in rows[:6]: print('   ', r)
    print('    A/I:', [r for r in rows if r['prefix'] in ('A','I')])
    return dict(corpus=name, vocab=len(V), pairs=tot, expected=round(float(te), 1), top=rows)
if __name__ == '__main__':
    VA = vocab('lineara'); VB = vocab('damos')
    # whole-site vocabularies: random subsamples of a vocabulary break up families of related words
    res = [run(VA, 'Linear A', 10000), run(vocab('damos', 'KN'), 'Linear B Knossos', 10000), run(vocab('damos', 'PY'), 'Linear B Pylos', 10000)]
    for r in res: r['A_I'] = [x for x in r.pop('top') if x['prefix'] in ('A', 'I')]
    json.dump(res, open(ROOT + '/data/prefix_lb.json', 'w'), indent=1, ensure_ascii=False)
