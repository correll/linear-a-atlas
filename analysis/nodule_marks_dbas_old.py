"""Haghia Triada Wa nodules: incised sign marks vs the seal that impressed them.
If marks named the seal holder, each seal would carry one mark; if they named the goods or transaction,
marks would be spread across seals independent of the seal. Permutation: shuffle marks across marked impressions."""
import json, collections, random, math
import numpy as np
rec = [r.split(',') for r in open('/home/claude/dl/dbas/ht_seals.txt').read().strip().split(';') if r]
inst = []
for r in rec:
    sid, n, cls, kind, motif, marks = r[0], int(r[1]), r[2], r[3], r[4], r[5]
    for m in marks.split('/'):
        if '=' in m:
            s, k = m.split('='); k = int(k)
            inst += [(sid, s, kind, motif)] * k
print(len(inst), 'marked impressions on', len({i[0] for i in inst}), 'seals')
marks = collections.Counter(i[1] for i in inst); print(marks)
def distinct(inst):
    d = collections.defaultdict(set)
    for sid, m, *_ in inst: d[sid].add(m)
    return sum(len(v) for v in d.values())
def mi(pairs):
    n = len(pairs); a = collections.Counter(x for x, _ in pairs); b = collections.Counter(y for _, y in pairs); j = collections.Counter(pairs)
    return sum(c / n * math.log(c * n / (a[x] * b[y])) for (x, y), c in j.items())
rng = random.Random(1)
obs = distinct(inst); ms = [i[1] for i in inst]
sim = []; simmi = {'seal': [], 'kind': [], 'motif': []}
obsmi = {k: mi([(i[j], i[1]) for i in inst]) for k, j in (('seal', 0), ('kind', 2), ('motif', 3))}
for _ in range(5000):
    rng.shuffle(ms); sh = [(i[0], m, i[2], i[3]) for i, m in zip(inst, ms)]
    sim.append(distinct(sh))
    for k, j in (('seal', 0), ('kind', 2), ('motif', 3)): simmi[k].append(mi([(x[j], x[1]) for x in sh]))
sim = np.array(sim)
res = dict(impressions=len(inst), seals=len({i[0] for i in inst}), marks=dict(marks),
           distinct_marks_per_seal=dict(observed=obs, expected=round(float(sim.mean()), 1), p_fewer=round(float(((sim <= obs).sum() + 1) / 5001), 4)))
for k in simmi:
    s = np.array(simmi[k]); res['mi_mark_' + k] = dict(observed=round(obsmi[k], 3), expected=round(float(s.mean()), 3), p=round(float(((s >= obsmi[k]).sum() + 1) / 5001), 4))
# the big multi-mark seals
big = collections.defaultdict(collections.Counter)
for sid, m, *_ in inst: big[sid][m] += 1
res['multi_mark_seals'] = {k: dict(v) for k, v in big.items() if sum(v.values()) >= 5}
# ZE vs bird
print(json.dumps(res, indent=1))
tab = collections.defaultdict(collections.Counter)
for sid, m, kind, motif in inst: tab[motif][m] += 1
for k, v in tab.items(): print(k, dict(v))
json.dump(res, open('/home/claude/linear-a-atlas/data/nodule_marks.json', 'w'), indent=1)
