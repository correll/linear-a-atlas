"""Z152 (pre-registered in CLAUDE.md before this code): does the model forecast what a new archive is worth?
For each of 7 units (Khania, Zakros, five Haghia Triada deposits): actual value = kind entropy of the 151 recurring
words fitted without the unit minus with everything (Z148 model, sig=True). Forecast from the model without the unit,
knowing only the unit's size and document-class mix: 5 simulated archives (occurrences resampled within class from the
remaining corpus, features drawn from the fitted emissions of each word's sampled kind). Spearman rho over units,
exact one-sided permutation p. Writes data/z152_archive_forecast.json."""
import os, sys, json, itertools, importlib, collections
import numpy as np, aegean
sys.path.insert(0, os.path.dirname(__file__)); import z147_model as M
FS = {d.id: (d.meta.findspot or '') for d in aegean.load('lineara')}
UNITS = [('Khania', 'Khania', None), ('Zakros', 'Zakros', None), ('HT Villa Magazine', 'Haghia Triada', 'Villa Magazine'),
         ('HT Casa Room 7', 'Haghia Triada', 'Casa Room 7'), ('HT Casa del Lebete', 'Haghia Triada', 'Casa del Lebete'),
         ('HT Casa Room 9', 'Haghia Triada', 'Casa Room 9'), ('HT Portico 11 and Room 13', 'Haghia Triada', 'Portico 11 and Room 13')]
def Hk(q): qk = np.stack([q[:, M.KOF == k].sum(1) for k in range(len(M.KINDS))], 1); return float(-(qk * np.log(np.clip(qk, 1e-300, 1))).sum())
CLS = lambda c: 'tablet' if c == 'tablet' else 'sealing' if c in ('hanging', 'roundel', 'nodulus', 'other_sealing') else 'object'
base = M.fit(gibbs=False, sig=True); H_all = Hk(base['q'])
out = []
for name, site, spot in UNITS:
    importlib.reload(M)
    docs = {o['doc'] for o in M.D['occ'] if o['site'] == site and (spot is None or FS.get(o['doc']) == spot)}
    n_unit = sum(o['doc'] in docs for o in M.D['occ'])
    mix = collections.Counter(CLS(o['cls']) for o in M.D['occ'] if o['doc'] in docs)
    r0 = M.fit(gibbs=False, sig=True, drop_docs=frozenset(docs)); H_wo = Hk(r0['q'])
    actual = H_wo - H_all
    th, qk0 = r0['theta'], np.stack([r0['q'][:, M.KOF == k].sum(1) for k in range(len(M.KINDS))], 1)
    rest = [i for i, o in enumerate(M.D['occ']) if o['doc'] not in docs]
    byc = collections.defaultdict(list)
    for i in rest: byc[CLS(M.D['occ'][i]['cls'])].append(i)
    sims = []
    for rep in range(5):
        importlib.reload(M); rng = np.random.default_rng(152 + rep)
        truth = np.array([rng.choice(len(M.KINDS), p=qk0[i] / qk0[i].sum()) for i in range(M.N)])
        pick = []
        for c, n in mix.items():
            pool = byc.get(c) or rest
            pick += list(rng.choice(pool, n, replace=True))
        newOW = M.OW[pick]
        newOV = [np.array([rng.choice(len(v), p=th[f][truth[w]]) for w in newOW]) for f, (_, v) in enumerate(M.FEATS)]
        M.OW = np.concatenate([M.OW, newOW]); M.OV = [np.concatenate([a, b]) for a, b in zip(M.OV, newOV)]
        M.D = dict(M.D); M.D['occ'] = M.D['occ'] + [dict(M.D['occ'][i], doc='SIM' + str(k)) for k, i in enumerate(pick)]
        rs = M.fit(gibbs=False, sig=True, drop_docs=frozenset(docs))
        sims.append(H_wo - Hk(rs['q']))
    fc = float(np.mean(sims))
    out.append(dict(unit=name, docs=len(docs), occurrences=n_unit, mix=dict(mix), actual=round(actual, 3), forecast=round(fc, 3),
                    forecast_reps=[round(s, 3) for s in sims], ratio=round(actual / fc, 3) if fc else None))
    print(out[-1], flush=True)
def ranks(x): return np.argsort(np.argsort(x)).astype(float)
a = np.array([u['actual'] for u in out]); f = np.array([u['forecast'] for u in out])
rho = float(np.corrcoef(ranks(a), ranks(f))[0, 1])
perm = [np.corrcoef(ranks(a), ranks(np.array(p)))[0, 1] for p in itertools.permutations(f)]
pv = float(np.mean([r >= rho - 1e-12 for r in perm]))
res = dict(H_all=round(H_all, 3), units=out, spearman_rho=round(rho, 3), p_value=round(pv, 4), verdict='PASS' if rho >= 0.6 and pv < 0.05 else 'FAIL')
json.dump(res, open(M.ROOT + '/data/z152_archive_forecast.json', 'w'), indent=1)
print('rho', round(rho, 3), 'p', round(pv, 4), res['verdict'])
