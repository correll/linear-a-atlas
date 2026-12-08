"""Leave-series-out check for the sign-company finding, on the main corpus (pyaegean) and on SigLA."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random
import numpy as np
exec(open(ROOT + '/analysis/sign_value_knn.py').read().split("WA = words")[0])
O = json.load(open(ROOT + '/data/objects.json'))
WS = [[x.upper() for x in w.split('-')] for o in O for w in (o.get('sigla_reading') or '').split()]
WS = [s for s in WS if len(s) >= 2 and all(re.match(r'^[A-Z]+[₂₃]?$', x) or x.startswith('*') for x in s)]
for name, W in (('main', words('lineara')), ('SigLA', WS)):
    signs, idx, S, cnt = profile(W, minc=12)
    for drop in ([], ['R'], ['R', 'N'], ['R', 'N', 'W']):
        known = [s for s in signs if split(s) and split(s)[0] != '' and split(s)[0] not in drop]
        lab = {s: split(s)[0] for s in known}
        nb = {s: max((t for t in known if t != s), key=lambda t: S[idx[s], idx[t]]) for s in known}
        o = np.mean([lab[s] == lab[nb[s]] for s in known])
        order = sorted(known, key=lambda s: cnt[s]); strata = [order[i:i+8] for i in range(0, len(order), 8)]
        rng = random.Random(2); nl = []
        for _ in range(10000):
            l = {}
            for st in strata:
                v = [lab[s] for s in st]; rng.shuffle(v); l.update(zip(st, v))
            nl.append(np.mean([l[s] == l[nb[s]] for s in known]))
        nl = np.array(nl); print(name, 'without', drop, len(known), round(float(o), 3), round(float(nl.mean()), 3), ((nl >= o).sum() + 1) / 10001)
