"""Which first signs alternate on the same stem (A-X and JA-X both attested)? Counts per pair of first signs,
against position-shuffled pseudo-vocabularies (pseudo() from prefix_lb.py)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import collections, itertools
import numpy as np
src = open(ROOT + '/analysis/prefix_lb.py').read()
exec(src.split("if __name__")[0])
VA = vocab('lineara')
def alt(V):
    stems = collections.defaultdict(set)
    for w in V:
        if len(w) >= 3: stems[w[1:]].add(w[0])
    c = collections.Counter()
    for st, firsts in stems.items():
        for a, b in itertools.combinations(sorted(firsts), 2): c[(a, b)] += 1
    return c
obs = alt(VA); sims = collections.defaultdict(list)
for _ in range(10000):
    s = alt(pseudo(VA))
    for k in set(s) | set(obs): sims[k].append(s.get(k, 0))
rows = sorted((round(float(((np.array(sims[k] + [0] * (300 - len(sims[k]))) >= v).sum() + 1) / 10001), 4), k, v, round(float(np.mean(sims[k] + [0] * (300 - len(sims[k])))), 2)) for k, v in obs.items())
for r in rows[:12]: print(r)
