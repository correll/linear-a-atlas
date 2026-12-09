"""Plan P7 / L4: is spelling variation in Linear A geographic (a dialect signal), and is it absent in Linear B?
Word families: types of 4+ signs that differ by one sign (substitution, insertion or deletion, including an initial
A-/JA-/I-/U-), joined transitively, plus the curated libation-formula families (data/formula.json). For every pair
of tokens of one family written at two different sites: spelled the same or not, and the distance in km.
Statistic: slope of 'spelled differently' on log distance (and the east-Crete isogloss share). Null: the family's
tokens are reassigned to its sites at random (10,000 draws), keeping how often each site and each spelling occurs.
Linear B control: the same on Knossos, Khania, Pylos, Thebes, Mycenae, Tiryns. Writes data/dialect_geo[_lb].json."""
import os, sys, json, math, collections, itertools
import numpy as np
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import aegean
CORPUS = os.environ.get("CORPUS", "lineara"); N = int(os.environ.get("NPERM", 10000)); rng = np.random.default_rng(11)
MINLEN = int(os.environ.get("MINLEN", 4))
LB = {"KN": ("Knossos", 35.298, 25.163), "KH": ("Khania", 35.517, 24.020), "PY": ("Pylos", 37.028, 21.695),
      "TH": ("Thebes", 38.320, 23.319), "MY": ("Mycenae", 37.731, 22.756), "TI": ("Tiryns", 37.600, 22.800)}
if CORPUS == "lineara":
    S = json.load(open(ROOT + "/data/sites.json")); XY = {s["site"]: (s["lat"], s["lon"]) for s in S if s.get("region") == "Crete"}
else:
    XY = {v[0]: v[1:] for v in LB.values()}
EAST = {"Palaikastro", "Zakros", "Petras", "Gournia", "Mokhilos", "Sitia", "Prassa_", "Pseira", "Kardamoutsa", "Skhinia"}
def km(a, b):
    (la, lo), (lb, lob) = XY[a], XY[b]; p = math.pi / 180
    x = math.sin((lb - la) * p / 2) ** 2 + math.cos(la * p) * math.cos(lb * p) * math.sin((lob - lo) * p / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(x))
def ok(w): return "-" in w and not any(c in w for c in "[]?")
tok = []
for d in aegean.load(CORPUS):
    s = d.meta.site if CORPUS == "lineara" else LB.get(d.id[:2], (None,))[0]
    if s not in XY: continue
    for t in d.tokens:
        if t.kind.value == "word" and ok(t.text): tok.append((t.text, s, d.id))
types = collections.Counter(w for w, s, _ in tok)
sig = {w: tuple(w.split("-")) for w in types}
def near(a, b):
    if a == b: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
    if abs(len(a) - len(b)) != 1: return False
    L, Sh = (a, b) if len(a) > len(b) else (b, a)
    return any(L[:i] + L[i + 1:] == Sh for i in range(len(L)))
def ed(a, b):
    D = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        P, D[0] = D[0], i
        for j, y in enumerate(b, 1): P, D[j] = D[j], min(D[j] + 1, D[j - 1] + 1, P + (x != y))
    return D[-1]
long = [w for w in types if len(sig[w]) >= MINLEN]
par = {w: w for w in types}
def f(x):
    while par[x] != x: par[x] = par[par[x]]; x = par[x]
    return x
byk = collections.defaultdict(list)
for w in long: byk[len(sig[w])].append(w)
def diffpos(a, b):
    """index range where a and b differ (for one-sign difference); 'final' if only the last sign differs or is added"""
    if len(a) == len(b): i = [k for k, (x, y) in enumerate(zip(a, b)) if x != y][0]; return "final" if i == len(a) - 1 else ("initial" if i == 0 else "internal")
    L, Sh = (a, b) if len(a) > len(b) else (b, a)
    ks = [i for i in range(len(L)) if L[:i] + L[i + 1:] == Sh]
    return "final" if ks == [len(L) - 1] else ("initial" if 0 in ks else "internal")
STAR = os.environ.get("STAR"); NONFINAL = os.environ.get("NONFINAL")
if STAR:
    # each type joins its most frequent one-sign neighbour if that neighbour is more frequent: families are stars, no chains
    for L in byk:
        for a in byk[L]:
            nb = [b for b in byk.get(L - 1, []) + byk[L] + byk.get(L + 1, []) if near(sig[a], sig[b]) and types[b] > types[a]
                  and not (NONFINAL and diffpos(sig[a], sig[b]) == "final")]
            if nb:
                h = max(nb, key=lambda b: types[b]); par[a] = h
    def f(x):
        while par[x] != x: x = par[x]
        return x
for L in ([] if STAR else byk):
    for a in byk[L]:
        for b in byk[L] + byk.get(L + 1, []):
            if a < b or len(sig[b]) != len(sig[a]):
                if near(sig[a], sig[b]) and not (NONFINAL and diffpos(sig[a], sig[b]) == "final"): par[f(a)] = f(b)
if CORPUS == "lineara":
    for r in json.load(open(ROOT + "/data/formula.json")):
        if r["form"] in par and r["canon"] in par and ed(sig[r["form"]], sig[r["canon"]]) <= int(os.environ.get("FORMULA_MAXED", 2)): par[f(r["form"])] = f(r["canon"])
fam = collections.defaultdict(list)
for w, s, i in tok:
    if w in par: fam[f(w)].append((w, s))
if os.environ.get("DEDUP"): fam = {k: sorted(set(v)) for k, v in fam.items()}
fams = {k: v for k, v in fam.items() if len({w for w, _ in v}) >= 2 and len({s for _, s in v}) >= 2}
print(len(fams), "families with 2+ spellings at 2+ sites;", sum(len(v) for v in fams.values()), "tokens")
for k, v in sorted(fams.items(), key=lambda x: -len(x[1]))[:25]:
    print("  ", sorted(collections.Counter(v).items(), key=lambda x: -x[1])[:8])
# pair statistic
def pairs_stat(fams_tokens):
    xs, ys, east = [], [], []
    for v in fams_tokens:
        for (w1, s1), (w2, s2) in itertools.combinations(v, 2):
            if s1 == s2: continue
            xs.append(math.log(km(s1, s2) + 1)); ys.append(w1 != w2); east.append(((s1 in EAST) != (s2 in EAST)))
    xs, ys, east = np.array(xs), np.array(ys, float), np.array(east)
    slope = np.cov(xs, ys, bias=True)[0, 1] / (xs.var() or 1)
    diff_across = ys[east].mean() if east.any() else np.nan; diff_within = ys[~east].mean() if (~east).any() else np.nan
    return slope, diff_across - diff_within, len(xs), ys.mean(), diff_across, diff_within
FT = list(fams.values())
obs = pairs_stat(FT)
null = []
for r in range(N):
    sh = []
    for v in FT:
        ws = [w for w, _ in v]; ss = [s for _, s in v]; rng.shuffle(ss); sh.append(list(zip(ws, ss)))
    null.append(pairs_stat(sh)[:2])
null = np.array(null)
p_slope = (1 + (null[:, 0] >= obs[0]).sum()) / (1 + N); p_east = (1 + (null[:, 1] >= obs[1]).sum()) / (1 + N) if CORPUS == "lineara" else None
out = dict(corpus=CORPUS, min_signs=MINLEN, families=len(fams), cross_site_pairs=obs[2], share_spelled_differently=round(float(obs[3]), 3),
           slope_per_log_km=round(float(obs[0]), 4), null_slope_mean=round(float(null[:, 0].mean()), 4), p_slope=round(float(p_slope), 5),
           east_isogloss=None if CORPUS != "lineara" else dict(differ_across_east_line=round(float(obs[4]), 3), differ_within=round(float(obs[5]), 3),
                                                               excess=round(float(obs[1]), 3), null_excess_mean=round(float(np.nanmean(null[:, 1])), 3), p=round(float(p_east), 5)),
           permutations=N, null="tokens of each family reassigned to its sites at random",
           family_list=[sorted(collections.Counter(f"{w} @ {s}" for w, s in v).items(), key=lambda x: -x[1]) for v in sorted(FT, key=lambda v: -len(v))])
json.dump(out, open(os.environ.get("OUT") or ROOT + "/data/dialect_geo" + ("" if CORPUS == "lineara" else "_lb") + ".json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in out.items() if k != "family_list"})
