"""P7 known answer for 'territory from an archive': can the two provinces of the Pylian state (Hither: 9 towns,
Further: 7 towns) be recovered from the archive graph alone, and which channels carry it?
Channels between two towns: N1 tablets naming both; N2 persons named on tablets of both; C goods profile (cosine of
commodity signs on tablets naming each town). Two-way split by spectral clustering of each channel's graph and of
their combination (rank-normalised sum). Score: share of towns in the right province (best of the two label
assignments) against 10,000 random equal-size splits. Writes data/territory_py.json."""
import os, sys, re, json, math, random, collections, itertools
import numpy as np, networkx as nx
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import aegean
sys.path.insert(0, ROOT + "/analysis"); from lb_gold import GOLD; from lb_gold_series import SERIES_GOLD
K = {**SERIES_GOLD, **GOLD}
HITHER = {"pi-*82": "pi-*82", "me-ta-pa": "me-ta-pa", "pe-to-no": "pe-to-no", "pa-ki-ja": "pa-ki-ja-ne", "a-pu2": "a-pu2", "a-ke-re-wa": "a-ke-re-wa",
          "ro-u-so": "ro-u-so", "ka-ra-do-ro": "ka-ra-do-ro", "ri-jo": "ri-jo"}
FURTHER = {"ti-mi-to": "ti-mi-to-a-ke-e", "ra-u-ra-ti-ja": "ra-u-ra-ti-ja", "ra-wa-ra-ta2": "ra-u-ra-ti-ja", "sa-ma-ra": "sa-ma-ra", "a-si-ja-ti-ja": "a-si-ja-ti-ja",
           "e-ra-te-re-wa": "e-ra-te-re-wa", "za-ma-e-wi-ja": "za-ma-e-wi-ja", "e-re-i": "e-re-i"}
PRE = {**HITHER, **FURTHER}; TRUE = {v: 0 for v in HITHER.values()}; TRUE.update({v: 1 for v in FURTHER.values()})
def town(w):
    w = re.sub(r"[̣̜⌞⌟\[\]]", "", w)
    for p in sorted(PRE, key=len, reverse=True):
        if w == p or w.startswith(p + "-") or (p in ("pa-ki-ja", "a-pu2", "ti-mi-to") and w.startswith(p)): return PRE[p]
    return None
tabs = collections.defaultdict(set); pers = collections.defaultdict(set); goods = collections.defaultdict(collections.Counter)
EXCL = set(os.environ.get("EXCLUDE", "").split(",")) - {""}
for d in aegean.load("damos"):
    if not d.id.startswith("PY") or any(d.id.startswith("PY " + e) for e in EXCL): continue
    ws = [t.text for t in d.tokens if t.kind.value == "word"]
    T = {town(w) for w in ws} - {None}
    if not T: continue
    P = {w for w in ws if K.get(w) == "person"}
    G = collections.Counter(t.text.split("+")[0] for t in d.tokens if t.kind.value == "logogram")
    for t in T: tabs[t].add(d.id); pers[t] |= P; goods[t].update(G)
towns = sorted(t for t in TRUE if tabs[t]); n = len(towns)
def mat(f):
    M = np.zeros((n, n))
    for i, j in itertools.combinations(range(n), 2): M[i, j] = M[j, i] = f(towns[i], towns[j])
    return M
def cos(a, b):
    num = sum(a[k] * b[k] for k in a); den = math.sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values())); return num / den if den else 0
CHM = {"N1 shared tablets": mat(lambda a, b: len(tabs[a] & tabs[b])), "N2 shared persons": mat(lambda a, b: len(pers[a] & pers[b])), "C goods profile": mat(lambda a, b: cos(goods[a], goods[b]))}
def rnorm(M):
    v = M[np.triu_indices(n, 1)]; r = np.argsort(np.argsort(v)) / max(len(v) - 1, 1); R = np.zeros_like(M); R[np.triu_indices(n, 1)] = r; return R + R.T
CHM["combined"] = sum(rnorm(M) for k, M in list(CHM.items()))
def split(M):
    W = M.copy(); np.fill_diagonal(W, 0); d = W.sum(1); d[d == 0] = 1e-9; L = np.eye(n) - W / np.sqrt(np.outer(d, d))
    vals, vecs = np.linalg.eigh(L); f = vecs[:, 1]; return (f > np.median(f)).astype(int)
def acc(lab):
    y = np.array([TRUE[t] for t in towns]); a = (lab == y).mean(); return max(a, 1 - a)
rng = np.random.default_rng(1); ycount = sum(TRUE[t] for t in towns)
null = [acc(rng.permutation([1] * ycount + [0] * (n - ycount))) for _ in range(10000)]
out = dict(towns=towns, n_tablets={t: len(tabs[t]) for t in towns}, channels={})
for k, M in CHM.items():
    lab = split(M); a = acc(lab); p = (1 + sum(x >= a for x in null)) / (1 + len(null))
    out["channels"][k] = dict(accuracy=round(float(a), 3), p=round(p, 4), groups=[[t for t, l in zip(towns, lab) if l == g] for g in (0, 1)])
    print(k, round(a, 3), p)
out["null_mean"] = round(float(np.mean(null)), 3); out["excluded_series"] = sorted(EXCL)
json.dump(out, open(os.environ.get("OUT") or ROOT + "/data/territory_py.json", "w"), indent=1, ensure_ascii=False)
