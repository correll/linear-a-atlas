"""Do religious words travel more than administrative ones? For word families (last three signs) on 2+
documents of a genre, the share found at 2+ sites, against the same numbers of documents drawn at random
from that genre (each genre has its own spread of findspots)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, collections, random
import numpy as np
O = json.load(open(ROOT + '/data/objects.json'))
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
json.dump(out, open(ROOT + '/data/genre_spread.json', 'w'), indent=1)
# Linear B control: religious series (KN Fp, Fs, Gg; PY Fr, Tn, Un; TH Of, Fq, Av) vs all other tablets
import re, aegean
dg = {'rel': {}, 'adm': {}}; occ2 = {'rel': collections.defaultdict(set), 'adm': collections.defaultdict(set)}
for d in aegean.load('damos'):
    p = d.id.split()
    if p[0] not in ('KN', 'PY', 'TH', 'MY') or len(p) < 2: continue
    m = re.match(r'[A-Za-z]+', p[1]); ser = m.group(0) if m else ''
    rel = (p[0] == 'KN' and ser in ('Fp', 'Fs', 'Gg')) or (p[0] == 'PY' and ser in ('Fr', 'Tn', 'Un')) or (p[0] == 'TH' and ser in ('Of', 'Fq', 'Av'))
    g = 'rel' if rel else 'adm'; ws = [w.text for w in d.words if '-' in w.text and '[' not in w.text]
    if not ws: continue
    dg[g][d.id] = p[0]
    for w in ws: occ2[g][tuple(w.split('-')[-3:])].add(d.id)
for g in ('rel', 'adm'):
    fam = [v for v in occ2[g].values() if len(v) >= 2]; ids = list(dg[g])
    obs = np.mean([len({dg[g][i] for i in v}) >= 2 for v in fam])
    nl = np.mean([np.mean([len({dg[g][i] for i in rng.sample(ids, len(v))}) >= 2 for v in fam]) for _ in range(200)])
    out['Linear B ' + g] = dict(families=len(fam), multi_site=round(float(obs), 3), random=round(float(nl), 3), ratio=round(float(obs / nl), 2))
    print('Linear B', g, out['Linear B ' + g])
json.dump(out, open(ROOT + '/data/genre_spread.json', 'w'), indent=1)
