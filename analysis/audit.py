import json, re, collections, aegean
from arith import run as arith_run
docs = json.load(open('out/inscriptions.json'))
issues = []
series = {'Wa':'Nodule','Wb':'Sealing','Wc':'Roundel','Za':'Stone vessel','Zb':'Clay vessel','Zc':'Inked inscription',
          'Zd':'Graffito','Ze':'Architecture','Zf':'Metal object'}
for d in docs:
    m = re.match(r'^[A-Z]+?(W[a-y]|Z[a-g])', d['id'])
    if m and m.group(1) in series and d['object'].lower() != series[m.group(1)].lower():
        issues.append(dict(kind='object type vs ID series', id=d['id'], detail=f"{m.group(1)} usually = {series[m.group(1)]}, corpus says {d['object']}"))
    if not d['period']: pass
cases, obs, null = arith_run(list(aegean.load('lineara')), trials=10)
for c in cases:
    if not c['match']:
        issues.append(dict(kind='total does not balance', id=c['doc'], detail=f"{c['word']} {c['total']} vs entries {[str(v) for v in c['prev']][-6:]}"))
sign_freq = collections.Counter(s for d in docs for w in d['words'].split() for s in w.split('-'))
for d in docs:
    for w in d['words'].split():
        rare = [s for s in w.split('-') if sign_freq[s] == 1]
        if rare: issues.append(dict(kind='sign used only once in the corpus', id=d['id'], detail=f"{w}: {', '.join(rare)}"))
sites = json.load(open('out/sites.json'))
for s in sites:
    if s['precision'] == 'approx': issues.append(dict(kind='findspot position approximate', id=s['site'], detail=f"{s['n']} inscriptions"))
    if s['lat'] is None: issues.append(dict(kind='no findspot', id=s['site'], detail=f"{s['n']} inscriptions"))
undated = sum(1 for d in docs if not d['period'])
issues.append(dict(kind='no period recorded', id=f'{undated} inscriptions', detail='period missing in the corpus metadata'))
c = collections.Counter(i['kind'] for i in issues); print(c)
for i in issues:
    if i['kind'] in ('object type vs ID series',): print(i)
json.dump(issues, open('out/audit.json','w'), ensure_ascii=False, indent=1)
