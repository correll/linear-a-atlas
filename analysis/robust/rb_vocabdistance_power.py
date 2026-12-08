"""Power of the vocabulary-distance test ('Shared vocabulary does not fall off with distance'): on the real 12 sites
(distances and vocabulary sizes), simulate shared-word counts with a planted distance decay exp(-d/L), scaled to the
observed mean sharing, and run the same Spearman + Mantel test. Power = share of simulations with Mantel p < 0.05."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, math, random, itertools, collections, json
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import numpy as np, aegean
rng = random.Random(4); nrng = np.random.default_rng(4)
S = {s["site"]: s for s in json.load(open(ROOT + "/data/sites.json")) if s.get("lat")}
def km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))
xy = lambda s: (S[s]["lat"], S[s]["lon"])
vocab = collections.defaultdict(set)
for d in aegean.load("lineara"):
    s = d.meta.site
    if s in S and S[s].get("region") == "Crete":
        for w in d.words:
            if len(w.signs) >= 2 and not any(x.startswith("*") for x in w.signs): vocab[s].add("-".join(w.signs))
sites = [s for s in vocab if len(vocab[s]) >= 8]; pairs = list(itertools.combinations(sites, 2))
D = np.array([km(xy(a), xy(b)) for a, b in pairs]); M = np.array([min(len(vocab[a]), len(vocab[b])) for a, b in pairs])
obs_mean = np.mean([len(vocab[a] & vocab[b]) / min(len(vocab[a]), len(vocab[b])) for a, b in pairs])
def spear(x, y):
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y)); return float(np.corrcoef(rx, ry)[0, 1])
perms = []
for _ in range(300):
    p = sites[:]; rng.shuffle(p); m = dict(zip(sites, p)); perms.append(np.array([km(xy(m[a]), xy(m[b])) for a, b in pairs]))
res = {}
for L in (25, 50, 100, 200):
    w = np.exp(-D / L); q = w / w.mean() * obs_mean; q = np.clip(q, 0, 1)
    hits = 0
    for _ in range(100):
        Y = nrng.binomial(M, q) / M
        r = spear(D, Y); null = [spear(Dp, Y) for Dp in perms]
        hits += (sum(x <= r for x in null) + 1) / (len(null) + 1) < 0.05
    res[L] = hits / 100
    print(L, res[L], "sharing at 20 km vs 100 km:", round(math.exp(-20 / L) / math.exp(-100 / L), 2))
desc = "; ".join(f"decay length {L} km (sharing {math.exp(80/L):.1f}× higher at 20 km than at 100 km): power {res[L]:.0%}" for L in res)
record("vocabdistance", "power", "holds" if res[50] >= 0.8 else "weakens",
       f"simulated on the real 12 sites: {desc}. A strong gradient would have been seen; a gentle one (decay length 100 km or more) could be missed", "analysis/robust/rb_vocabdistance_power.py")
