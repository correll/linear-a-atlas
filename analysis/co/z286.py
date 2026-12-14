"""Z286 (data/z286_key.json): commodity mix and scale by site with tablets as the unit. PYTHONHASHSEED=0."""
import os, re, json, random, collections
import numpy as np, aegean
from scipy.stats import mannwhitneyu
ROOT = os.environ["ATLAS_ROOT"]; g = {"__name__": "p"}
exec(compile(open(ROOT + "/analysis/ratios.py").read().split("multi = ")[0], "ratios", "exec"), g); entries = g["entries"]
site = {d.id: d.meta.site for d in aegean.load("lineara")}; tab = lambda i: re.sub(r"[a-e]$", "", i)
FAM = {"GRA": "grain", "HORD": "grain", "OLE": "oil", "OLIV": "olives", "VIN": "wine", "NI": "figs", "CYP": "cyperus", "VIR": "people", "OVIS": "sheep", "CAP": "goats", "SUS": "pigs", "BOS": "cattle", "*304": "*304", "AROM": "spices"}
rows = [(site[i], FAM[k], v, tab(i)) for i, e in entries for k, v in e.items() if k in FAM and site.get(i)]
sites = [s for s, c in collections.Counter(r[0] for r in rows).items() if c >= 8]; R = [r for r in rows if r[0] in sites]
fams = [r[1] for r in R]
def stat(labels):
    ct = collections.Counter(zip(labels, fams)); S = collections.Counter(labels); F = collections.Counter(fams); n = len(R)
    return sum((ct[(s, f)] - S[s] * F[f] / n) ** 2 / (S[s] * F[f] / n) for s in S for f in F)
tabs = sorted({r[3] for r in R}); tsite = {r[3]: r[0] for r in R}; obs = stat([r[0] for r in R]); rng = random.Random(286); null = []
for _ in range(10000):
    ls = [tsite[t] for t in tabs]; rng.shuffle(ls); m = dict(zip(tabs, ls)); null.append(stat([m[r[3]] for r in R]))
res = dict(sites=sites, entries=len(R), tablets=len(tabs), tablets_by_site=dict(collections.Counter(tsite.values())), chi2=round(obs, 1), null_mean=round(float(np.mean(null)), 1),
           null_95=round(float(np.percentile(null, 95)), 1), p=round(float((np.sum(np.array(null) >= obs) + 1) / 10001), 4), scale={})
for f in ("cyperus", "people"):
    med = collections.defaultdict(lambda: collections.defaultdict(list))
    for s, ff, v, t in R:
        if ff == f: med[s][t].append(v)
    a = [float(np.median(v)) for v in med["Haghia Triada"].values()]; b = [float(np.median(v)) for v in med["Khania"].values()]
    res["scale"][f] = dict(HT_tablets=len(a), KH_tablets=len(b), HT_median=round(float(np.median(a)), 2) if a else None, KH_median=round(float(np.median(b)), 2) if b else None,
                           p=round(float(mannwhitneyu(a, b, alternative="greater").pvalue), 4) if min(len(a), len(b)) >= 3 else None)
res["P1"] = dict(holds=res["p"] < 0.01); res["P2"] = dict(holds=all(v["p"] is not None and v["p"] < 0.05 for v in res["scale"].values()))
_p = os.environ.get("OUT") or ROOT + "/data/z286_result.json"
if os.path.exists(_p) and "reading" in json.load(open(_p)): res["reading"] = json.load(open(_p))["reading"]
json.dump(res, open(_p, "w"), indent=1, ensure_ascii=False); print(json.dumps(res, ensure_ascii=False))
