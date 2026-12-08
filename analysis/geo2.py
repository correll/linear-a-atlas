"""Direction 2: semantic geomapping.
(1) Sacred-landscape continuity: are Linear A votive findspots closer to sanctuaries used in Greek and
    Roman times than Linear A administrative findspots are? (If yes, later cult names are fair anchors.)
(2) Distance decay of vocabulary: do nearby sites share more words than distant ones, beyond corpus size?
    Compared with the same test on seal sharing.
"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, math, random, collections, itertools
import numpy as np
import aegean
rng = random.Random(4)
S = {s["site"]: s for s in json.load(open(ROOT + "/data/sites.json")) if s.get("lat")}
def km(a, b):
    la1, lo1 = map(math.radians, a); la2, lo2 = map(math.radians, b)
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))
xy = lambda s: (S[s]["lat"], S[s]["lon"])
OUT = {}

# ---------- (1) sacred landscape ----------
P = json.load(open("anchors/pleiades_crete_places.json"))
LATER = ("archaic", "classical", "hellenistic", "roman")
sanct = [p for p in P if any(t in p["types"] for t in ("sanctuary", "temple", "cave")) and any(x in (p["periods"] or "") for x in LATER)]
sxy = [(p["lat"], p["lon"]) for p in sanct]
crete = [s for s in S if S[s].get("region") == "Crete"]
votive = [s for s in crete if S[s].get("Religious / votive", 0) > 0]
admin = [s for s in crete if S[s].get("Administrative clay", 0) + S[s].get("Sealing devices", 0) > 0 and S[s].get("Religious / votive", 0) == 0]
dmin = {s: min(km(xy(s), q) for q in sxy) for s in crete}
obs = np.median([dmin[s] for s in votive]) - np.median([dmin[s] for s in admin])
pool = votive + admin
null = []
for _ in range(20000):
    rng.shuffle(pool)
    v, a = pool[:len(votive)], pool[len(votive):]
    null.append(np.median([dmin[s] for s in v]) - np.median([dmin[s] for s in a]))
null = np.array(null)
OUT["sacred_landscape"] = dict(
    later_sanctuaries=len(sanct), votive_sites=len(votive), admin_sites=len(admin),
    votive_median_km=round(float(np.median([dmin[s] for s in votive])), 1),
    admin_median_km=round(float(np.median([dmin[s] for s in admin])), 1),
    p=round(float(((null <= obs).sum() + 1) / (len(null) + 1)), 4),
    votive=sorted(((s, round(dmin[s], 1)) for s in votive), key=lambda x: x[1]),
    sanctuaries=[(p["title"], p["periods"][:60]) for p in sanct])
print("sacred:", {k: v for k, v in OUT["sacred_landscape"].items() if k not in ("votive", "sanctuaries")})

# ---------- (2) distance decay of vocabulary ----------
docs = list(aegean.load("lineara"))
vocab = collections.defaultdict(set)
for d in docs:
    s = d.meta.site
    if s in S and S[s].get("region") == "Crete":
        for w in d.words:
            if len(w.signs) >= 2 and not any(x.startswith("*") for x in w.signs):
                vocab[s].add("-".join(w.signs))
sites = [s for s in vocab if len(vocab[s]) >= 8]
pairs = list(itertools.combinations(sites, 2))
D = np.array([km(xy(a), xy(b)) for a, b in pairs])
def shared(a, b):  # shared words, normalised by the smaller vocabulary
    return len(vocab[a] & vocab[b]) / min(len(vocab[a]), len(vocab[b]))
Y = np.array([shared(a, b) for a, b in pairs])
def spearman(x, y):
    rx = np.argsort(np.argsort(x)); ry = np.argsort(np.argsort(y))
    return float(np.corrcoef(rx, ry)[0, 1])
r_obs = spearman(D, Y)
idx = {s: i for i, s in enumerate(sites)}
nulls = []
for _ in range(10000):   # Mantel: permute site labels of the distance matrix
    perm = sites[:]; rng.shuffle(perm); m = dict(zip(sites, perm))
    Dp = np.array([km(xy(m[a]), xy(m[b])) for a, b in pairs])
    nulls.append(spearman(Dp, Y))
nulls = np.array(nulls)
near = [(a, b, round(km(xy(a), xy(b))), round(shared(a, b), 2)) for a, b in pairs]
OUT["vocab_distance"] = dict(sites=len(sites), pairs=len(pairs), spearman=round(r_obs, 3),
                             mantel_null_mean=round(float(nulls.mean()), 3),
                             p=round(float(((nulls <= r_obs).sum() + 1) / (len(nulls) + 1)), 4),
                             within_30km=round(float(Y[D <= 30].mean()), 3) if (D <= 30).any() else None,
                             over_80km=round(float(Y[D > 80].mean()), 3),
                             pairs_table=sorted(near, key=lambda x: x[2]))
print("vocab decay:", {k: v for k, v in OUT["vocab_distance"].items() if k != "pairs_table"})
json.dump(OUT, open("anchors/geo_tests.json", "w"), ensure_ascii=False, indent=1)
