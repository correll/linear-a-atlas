"""Does the account/formula difference in word beginnings follow geography? Word-initial sign profiles per
site x genre (accounts: tablets, nodules, roundels, sealings, labels; formulae and other objects: everything else).
Distance between two cells = Jensen-Shannon divergence of their word-initial sign distributions, rarefied: each
cell drawn down to the smallest cell's number of word types, RARE times, divergence averaged (so small cells are
not farther apart merely by being small). Statistic D = mean distance between the two genres at the same site minus
mean distance between sites within one genre. D < 0: a site's accounts and formulae begin words alike (geography
over genre); D > 0: genre over geography. Null: genre labels shuffled among a site's word types (NPERM), each cell keeping its
number of types. Only sites with MIN+ word types in both genres. Literature-free: sites and object types only.
Writes data/genre_geo.json."""
import os, sys, json, math, random, collections, itertools
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
src = open(ROOT + "/analysis/net/grammar_matched.py").read(); exec(src[:src.index("LA = set()")])
sys.path.insert(0, ROOT + "/analysis"); from support import support
rng = random.Random(61); NPERM = int(os.environ.get("NPERM", 10000)); RARE = int(os.environ.get("RARE", 20)); MIN = int(os.environ.get("MIN", 10))
ACC = {"Tablet", "Nodule", "Roundel", "Sealing", "Label", "Page tablet"}
docs = collections.defaultdict(list)
for d in aegean.load("lineara"):
    w = wt(d)
    if w: docs[d.meta.site].append(("accounts" if support(d) in ACC else "formulae", w))
def cells(assign):
    C = {}
    for site, D in assign.items():
        for g in ("accounts", "formulae"): C[(site, g)] = sorted(set().union(*[w for gg, w in D if gg == g] or [set()]))
    return C
size_all = {k: len(v) for k, v in cells(docs).items()}
SITES = sorted(s for s in docs if size_all[(s, "accounts")] >= MIN and size_all[(s, "formulae")] >= MIN)
def jsd(a, b):
    ca, cb = collections.Counter(a), collections.Counter(b); na, nb = len(a), len(b); out = 0.0
    for k in set(ca) | set(cb):
        p, q = ca[k] / na, cb[k] / nb; m = (p + q) / 2
        if p: out += .5 * p * math.log2(p / m)
        if q: out += .5 * q * math.log2(q / m)
    return out
def stat(C):
    m = min(len(C[(s, g)]) for s in SITES for g in ("accounts", "formulae"))
    if m < 5: return float("nan"), m
    ini = {k: [w[0] for w in v] for k, v in C.items() if k[0] in SITES}
    def dist(k1, k2): return np.mean([jsd(rng.sample(ini[k1], m), rng.sample(ini[k2], m)) for _ in range(RARE)])
    within_site = [dist((s, "accounts"), (s, "formulae")) for s in SITES]
    within_genre = [dist((a, g), (b, g)) for g in ("accounts", "formulae") for a, b in itertools.combinations(SITES, 2)]
    return float(np.mean(within_site) - np.mean(within_genre)), m
res = dict(min_types=MIN, sites=SITES, cell_types={f"{s} / {g}": size_all[(s, g)] for s in SITES for g in ("accounts", "formulae")},
           cells_with_30plus_types_in_both_genres=[s for s in docs if size_all[(s, "accounts")] >= 30 and size_all[(s, "formulae")] >= 30])
obs, m = stat(cells(docs)); res.update(D=round(obs, 4), rarefied_to=m)
# null: within each site, genre labels shuffled among the site's word types (each cell keeps its number of types)
C0 = cells(docs); null = []
for _ in range(NPERM):
    C = dict(C0)
    for st in SITES:
        pool = C0[(st, "accounts")] + C0[(st, "formulae")]; rng.shuffle(pool); na = len(C0[(st, "accounts")])
        C[(st, "accounts")], C[(st, "formulae")] = pool[:na], pool[na:]
    v, _ = stat(C)
    if v == v: null.append(v)
null = np.array(null)
res["null"] = dict(perms=len(null), mean=round(float(null.mean()), 4), p5=round(float(np.percentile(null, 5)), 4), p95=round(float(np.percentile(null, 95)), 4),
                   p_genre_over_geography=round(float((1 + np.sum(null >= obs)) / (1 + len(null))), 4),
                   p_geography_over_genre=round(float((1 + np.sum(null <= obs)) / (1 + len(null))), 4))
print(res, flush=True)
json.dump(res, open(os.environ.get("OUT") or ROOT + "/data/genre_geo.json", "w"), indent=1)
