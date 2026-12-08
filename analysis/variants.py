"""Regional spelling (H22): are near-identical words (one sign different) attested at different sites
more often than random word pairs of similar frequency? Same test on Linear B (KN, PY, TH, MY...) as control."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, itertools
import numpy as np
import aegean
rng = random.Random(4)
def site(i): return i.split()[0] if ' ' in i else ''.join(c for c in i[:3] if c.isalpha())[:2]
def table(docs, sitef):
    S = collections.defaultdict(set)
    for d in docs:
        for w in d.words:
            s = tuple(x.upper().strip('[]?') for x in (w.signs or w.text.split('-')))
            if len(s) >= 3 and all(s): S[s].add(sitef(d.id))
    return S
def run(S, name, where='any'):
    W = list(S); n = len(W)
    idx = collections.defaultdict(list)
    for w in W:
        rngi = range(len(w)) if where == 'any' else ([len(w)-1] if where == 'final' else range(len(w)-1))
        for i in rngi: idx[w[:i] + ('*',) + w[i+1:]].append(w)
    pairs = set()
    for k, v in idx.items():
        for a, b in itertools.combinations(sorted(v), 2): pairs.add((a, b))
    pairs = list(pairs)
    dis = lambda a, b: not (S[a] & S[b])
    obs = np.mean([dis(a, b) for a, b in pairs])
    bylen = collections.defaultdict(list)
    for w in W: bylen[(len(w), min(len(S[w]), 3))].append(w)
    sims = []
    for _ in range(10000):
        x = []
        for a, b in pairs:
            ra = rng.choice(bylen[(len(a), min(len(S[a]), 3))]); rb = rng.choice(bylen[(len(b), min(len(S[b]), 3))])
            x.append(dis(ra, rb))
        sims.append(np.mean(x))
    sims = np.array(sims)
    r = dict(corpus=name, differing_sign=where, words=n, variant_pairs=len(pairs), cross_site_share=round(float(obs), 3), random_share=round(float(sims.mean()), 3),
             p_more=round(float(((sims >= obs).sum() + 1) / 10001), 4), p_less=round(float(((sims <= obs).sum() + 1) / 10001), 4))
    print(r); return r
la = [d for d in aegean.load('lineara')]
def lasite(i):
    import re; m = re.match(r'([A-Z]+?)(W|Z|I|K|S|T|P|H|X|U|L|N|F|R|A|O|D|C)?[a-z]', i); return re.match(r'[A-Z]{2,4}?(?=[A-Z][a-z])', i).group(0) if re.match(r'[A-Z]{2,4}?(?=[A-Z][a-z])', i) else i[:2]
O = {o['id']: o['site'] for o in json.load(open(ROOT + '/data/objects.json'))}
SA = table(la, lambda i: O.get(i, i[:2])); SB = table(list(aegean.load('damos')), lambda i: i.split()[0])
res = [run(S, n, w) for S, n in ((SA, 'Linear A'), (SB, 'Linear B')) for w in ('final', 'internal')]
json.dump(res, open(ROOT + '/data/spelling_variants.json', 'w'), indent=1)
