import json, collections, itertools
docs = json.load(open('out/inscriptions.json'))
CANON = ['A-TA-I-*301-WA-JA', 'JA-SA-SA-RA-ME', 'U-NA-KA-NA-SI', 'I-PI-NA-MA', 'SI-RU-TE', 'TA-NA-I-*301-U-TI-NU', 'I-DA-MA-TE']
def ed(a, b):
    a, b = a.split('-'), b.split('-')
    d = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        p, d[0] = d[0], i
        for j, y in enumerate(b, 1):
            p, d[j] = d[j], min(d[j] + 1, d[j-1] + 1, p + (x != y))
    return d[-1]
REGION = lambda lon: 'west' if lon < 24.6 else ('central' if lon < 25.6 else 'east')
rows = []
for d in docs:
    if d['group'] != 'Religious / votive' or d['lon'] is None: continue
    for w in d['words'].split():
        best = min(CANON, key=lambda c: ed(w, c))
        k = ed(w, best)
        if k <= 2 and len(w.split('-')) >= 3 or w == best:
            rows.append(dict(id=d['id'], site=d['site'], region=REGION(d['lon']) if d['region'] == 'Crete' else d['region'], canon=best, form=w, dist=k))
by = collections.defaultdict(list)
for r in rows: by[r['canon']].append(r)
for c, rs in by.items():
    print('\n', c)
    forms = collections.defaultdict(list)
    for r in rs: forms[r['form']].append(f"{r['site']}({r['region']})")
    for f, s in forms.items(): print('   ', f, '->', ', '.join(s))
json.dump(rows, open('out/formula.json', 'w'), indent=1)
