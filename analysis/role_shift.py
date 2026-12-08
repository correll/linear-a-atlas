"""T7 / H3: do words change their slot (what follows them, first word or not) between sites more in Linear A
than in Linear B? For words at 2+ sites with 2+ occurrences at each, total-variation distance between the
slot distributions at the two sites; compared with the same words' occurrences reshuffled between sites."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, itertools
import numpy as np
import aegean
rng = random.Random(13)
O = {o['id']: o['site'] for o in json.load(open(ROOT + '/data/objects.json'))}
def occ(corpus, sitef):
    D = collections.defaultdict(lambda: collections.defaultdict(list))
    for d in aegean.load(corpus):
        s = sitef(d.id)
        if not s: continue
        toks = [t for t in d.tokens if t.kind.value != 'separator']
        for i, t in enumerate(toks):
            if t.kind.value != 'word' or len(t.text.split('-')) < 2 or '[' in t.text or '*' in t.text: continue
            nxt = toks[i + 1].kind.value if i + 1 < len(toks) else 'end'
            first = not any(x.kind.value == 'word' for x in toks[:i])
            D[t.text][s].append(('first-' if first else '') + nxt)
    return D
def tv(a, b):
    ca, cb = collections.Counter(a), collections.Counter(b); ks = set(ca) | set(cb)
    return 0.5 * sum(abs(ca[k] / len(a) - cb[k] / len(b)) for k in ks)
def run(D, name):
    rows = []
    for w, S in D.items():
        sites = [s for s, v in S.items() if len(v) >= 2]
        for a, b in itertools.combinations(sorted(sites), 2):
            rows.append((w, S[a], S[b]))
    obs = np.mean([tv(a, b) for _, a, b in rows])
    null = []
    for _ in range(10000):
        x = []
        for _, a, b in rows:
            p = a + b; rng.shuffle(p); x.append(tv(p[:len(a)], p[len(a):]))
        null.append(np.mean(x))
    null = np.array(null)
    r = dict(corpus=name, word_site_pairs=len(rows), mean_tv=round(float(obs), 3), null_mean=round(float(null.mean()), 3), excess=round(float(obs - null.mean()), 3), p=round(float(((null >= obs).sum() + 1) / 10001), 4),
             examples=sorted([(w, round(tv(a, b), 2)) for w, a, b in rows], key=lambda x: -x[1])[:10])
    print(r); return r
res = [run(occ('lineara', lambda i: O.get(i)), 'Linear A'), run(occ('damos', lambda i: i.split()[0] if i.split()[0] in ('KN', 'PY', 'TH', 'MY', 'TI') else None), 'Linear B')]
json.dump(res, open(ROOT + '/data/role_shift.json', 'w'), indent=1)
