"""Economic profile of each site: which goods its documents record and at what scale.
(1) commodity mix by site vs shuffled site labels (chi-square-like statistic, permutation);
(2) quantity scale per commodity by site (Kruskal–Wallis), largest vs smallest."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random, collections, math
import numpy as np
from scipy.stats import kruskal
import aegean
rng = random.Random(6)
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "ratios.py")).read().split("multi = ")[0].replace("entries.append((d.id, cur))", "entries.append((d.id, cur))"))
site = {d.id: d.meta.site for d in aegean.load("lineara")}
FAM = {"GRA": "grain", "HORD": "grain", "OLE": "oil", "OLIV": "olives", "VIN": "wine", "NI": "figs", "CYP": "cyperus", "VIR": "people", "OVIS": "sheep", "CAP": "goats", "SUS": "pigs", "BOS": "cattle", "*304": "*304", "AROM": "spices"}
rows = []
for i, e in entries:
    for k, v in e.items():
        f = FAM.get(k)
        if f and site.get(i): rows.append((site[i], f, v, i))
sites = [s for s, c in collections.Counter(r[0] for r in rows).items() if c >= 8]
R = [r for r in rows if r[0] in sites]
def stat(labels):
    ct = collections.Counter(zip(labels, [r[1] for r in R])); S = collections.Counter(labels); F = collections.Counter(r[1] for r in R); n = len(R)
    return sum((ct[(s, f)] - S[s] * F[f] / n) ** 2 / (S[s] * F[f] / n) for s in S for f in F)
lab = [r[0] for r in R]; obs = stat(lab); null = []
for _ in range(10000):
    rng.shuffle(lab); null.append(stat(lab))
lab = [r[0] for r in R]
mix = {s: dict(collections.Counter(r[1] for r in R if r[0] == s).most_common()) for s in sites}
scale = {}
for f in sorted({r[1] for r in R}):
    groups = {s: [r[2] for r in R if r[0] == s and r[1] == f] for s in sites}
    groups = {s: v for s, v in groups.items() if len(v) >= 3}
    if len(groups) >= 2:
        H, p = kruskal(*groups.values())
        scale[f] = dict(p=round(float(p), 4), medians={s: round(float(np.median(v)), 2) for s, v in groups.items()}, n={s: len(v) for s, v in groups.items()})
out = dict(sites=sites, entries=len(R), mix_stat=round(obs, 1), mix_null_mean=round(float(np.mean(null)), 1),
           mix_p=round(float((np.sum(np.array(null) >= obs) + 1) / 10001), 4), mix=mix, scale=scale)
print(json.dumps({k: out[k] for k in ("sites", "entries", "mix_stat", "mix_null_mean", "mix_p")}))
for s in sites: print(s, mix[s])
for f, v in scale.items(): print(f, v)
json.dump(out, open(ROOT + "/data/site_economy.json", "w"), indent=1)
