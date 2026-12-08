"""'Goods were allotted in fixed proportions', counted once per tablet (median log-ratio of each tablet's entries,
faces merged), at 10,000 draws. Two nulls: (1) corpus — each tablet's amounts drawn from all entries of each
commodity; (2) re-pairing — the tablets' own amounts kept, the second commodity's amounts shuffled among tablets.
Writes data/ration_pertablet.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, math, random, re, json, collections
import numpy as np
src = open(ROOT + "/analysis/ratios.py").read().split("# quantities by commodity")[0]
exec(src)
pool = collections.defaultdict(list)
for _i, _e in entries:
    for _k, _v in _e.items(): pool[_k].append(_v)
rng = random.Random(8); N = 10000; out = []
tab = lambda i: re.sub(r"[a-e]$", "", i.split("+")[0])
for key in (("GRA", "OLE"), ("NI", "VIN"), ("CYP", "NI"), ("*304", "OLE"), ("GRA", "NI")):
    L = pairs.get(key) or pairs.get(key[::-1])
    if not L: continue
    flip = key not in pairs
    by = collections.defaultdict(list)
    for i, x, y in L: by[tab(i)].append((y, x) if flip else (x, y))
    T = sorted(by); n = len(T)
    if n < 5: continue
    lr = np.array([np.median([math.log(x / y) for x, y in by[t]]) for t in T]); sd = float(lr.std())
    xs = [float(np.median([x for x, _ in by[t]])) for t in T]; ys = [float(np.median([y for _, y in by[t]])) for t in T]
    poolx, pooly = pool[key[0]], pool[key[1]]   # every entry of each commodity in the corpus, as in ratios.py
    n1 = np.array([np.std([math.log(rng.choice(poolx) / rng.choice(pooly)) for _ in T]) for _ in range(N)])
    n2 = []
    for _ in range(N):
        y2 = ys[:]; rng.shuffle(y2); n2.append(np.std([math.log(x / y) for x, y in zip(xs, y2)]))
    n2 = np.array(n2)
    r = dict(pair=f"{key[0]}:{key[1]}", tablets=n, ratio=round(float(math.exp(np.median(lr))), 2), spread=round(sd, 2),
             corpus_null=round(float(n1.mean()), 2), p_corpus=round(float(((n1 <= sd).sum() + 1) / (N + 1)), 5),
             repair_null=round(float(n2.mean()), 2), p_repair=round(float(((n2 <= sd).sum() + 1) / (N + 1)), 5))
    out.append(r); print(r)
json.dump(out, open(ROOT + "/data/ration_pertablet.json", "w"), indent=1)
