"""Do word endings go with a word's role? If Minoan marked case or word class with endings,
the final sign should be associated with role (name / heading / before commodity / formula).
Mutual information of final sign x role vs roles shuffled across words."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, math, random, collections
import numpy as np
R = json.load(open(ROOT + '/data/word_roles2.json'))['roles']
keep = {'local entry word (name, or class of people or goods)': 'name', 'before a commodity sign (recipient or kind of goods)': 'before goods', 'heading / title': 'heading', 'formula / religious': 'formula', 'entry word, widespread': 'entry'}
rows = [(r['word'].split('-')[-1], keep[r['role']]) for r in R if r['role'] in keep and '-' in r['word']]
def mi(p):
    n = len(p); a = collections.Counter(x for x, _ in p); b = collections.Counter(y for _, y in p); j = collections.Counter(p)
    return sum(c / n * math.log(c * n / (a[x] * b[y])) for (x, y), c in j.items())
obs = mi(rows); rng = random.Random(3); ys = [y for _, y in rows]; null = []
for _ in range(10000):
    rng.shuffle(ys); null.append(mi([(x, y) for (x, _), y in zip(rows, ys)]))
null = np.array(null)
tab = collections.defaultdict(collections.Counter)
for x, y in rows: tab[y][x] += 1
res = dict(words=len(rows), mi=round(obs, 3), null_mean=round(float(null.mean()), 3), p=round(float(((null >= obs).sum() + 1) / 10001), 4),
           endings_by_role={k: v.most_common(6) for k, v in tab.items()})
print(json.dumps(res, indent=1, ensure_ascii=False))
# also: excluding formula words (religious vocabulary is a small fixed set)
r2 = [p for p in rows if p[1] != 'formula']; o2 = mi(r2); ys = [y for _, y in r2]; n2 = []
for _ in range(10000):
    rng.shuffle(ys); n2.append(mi([(x, y) for (x, _), y in zip(r2, ys)]))
n2 = np.array(n2); res['without_formula'] = dict(words=len(r2), mi=round(o2, 3), null_mean=round(float(n2.mean()), 3), p=round(float(((n2 >= o2).sum() + 1) / 10001), 4))
print(res['without_formula'])
json.dump(res, open(ROOT + '/data/endings_roles.json', 'w'), indent=1, ensure_ascii=False)
