"""Do religious words travel more than administrative ones? For word families (last three signs) on 2+
documents of a genre, the share found at 2+ sites, against the same numbers of documents drawn at random
from that genre (each genre has its own spread of findspots)."""
import json, collections, random
import numpy as np
O = json.load(open('/home/claude/linear-a-atlas/data/objects.json'))
rng = random.Random(6); out = {}
for g in ('Religious / votive', 'Administrative clay'):
    docs = {o['id']: o['site'] for o in O if o.get('group') == g and o.get('words')}
    occ = collections.defaultdict(set)
    for o in O:
        if o.get('group') != g: continue
        for w in (o.get('words') or '').split():
            s = w.split('-')
            if '-' in w and '*' not in w: occ[tuple(s[-3:])].add(o['id'])
    fam = [v for v in occ.values() if len(v) >= 2]
    obs = np.mean([len({docs[i] for i in v}) >= 2 for v in fam]); ids = list(docs)
    nl = np.array([np.mean([len({docs[i] for i in rng.sample(ids, len(v))}) >= 2 for v in fam]) for _ in range(2000)])
    out[g] = dict(families=len(fam), multi_site=round(float(obs), 3), random=round(float(nl.mean()), 3), ratio=round(float(obs / nl.mean()), 2),
                  p_fewer=round(float(((nl <= obs).sum() + 1) / 2001), 4))
    print(g, out[g])
json.dump(out, open('/home/claude/linear-a-atlas/data/genre_spread.json', 'w'), indent=1)
