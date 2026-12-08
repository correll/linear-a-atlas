"""Direction 4.
(a) One language across Crete? Sign-sequence (syllabotactic) divergence between regions of Linear A,
    against random regroupings of documents; positive control Linear A vs Linear B; negative control
    Knossos vs Pylos Linear B (same language).
(b) Power: how the evidence grows with the corpus. Subsample documents, count words seen 3+ times
    (the ones we can classify), extrapolate, and measure which kinds of find add most per document.
"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, math
import numpy as np
import aegean
rng = random.Random(21)
O = {o["id"]: o for o in json.load(open(ROOT + "/data/objects.json"))}
EAST = {"Zakros", "Palaikastro", "Petras", "Sitia", "Mokhilos", "Pseira", "Gournia", "Prassa", "Psykhro"}
WEST = {"Khania", "Armenoi", "Apodoulou", "Sybrita (Thronos Kefala)", "Kythera", "Kardamoutsa", "Vrysinas", "Nerokurou"}
def region(site, rgn):
    if rgn != "Crete": return None
    if site in EAST: return "East"
    if site in WEST: return "West"
    if site == "Haghia Triada": return "Haghia Triada"
    return "Central (other)"
la = list(aegean.load("lineara"))
def bigrams(words):
    c = collections.Counter()
    for w in words:
        s = ["#"] + list(w) + ["$"]
        for a, b in zip(s, s[1:]):
            c[(a, b)] += 1
    return c
def jsd(c1, c2):
    keys = set(c1) | set(c2)
    a = np.array([c1[k] for k in keys], float) + 0.5; b = np.array([c2[k] for k in keys], float) + 0.5
    a /= a.sum(); b /= b.sum(); m = (a + b) / 2
    kl = lambda p, q: float((p * np.log2(p / q)).sum())
    return 0.5 * kl(a, m) + 0.5 * kl(b, m)
def doc_words(d):
    return [w.signs for w in d.words if len(w.signs) >= 2 and not any(s.startswith("*") or "+" in s for s in w.signs)]
groups = collections.defaultdict(list)
for d in la:
    o = O.get(d.id, {})
    r = region(d.meta.site, o.get("region"))
    ws = doc_words(d)
    if r and ws:
        groups[r].append(ws)
def test(gA, gB, n=1000):
    """divergence between two sets of documents vs random splits of their union, size-matched"""
    obs = jsd(bigrams(sum(gA, [])), bigrams(sum(gB, [])))
    pool = gA + gB; null = []
    for _ in range(n):
        rng.shuffle(pool)
        null.append(jsd(bigrams(sum(pool[:len(gA)], [])), bigrams(sum(pool[len(gA):], []))))
    null = np.array(null)
    return dict(observed=round(obs, 4), random_split_mean=round(float(null.mean()), 4), excess=round(obs / null.mean(), 2),
                p=round(float(((null >= obs).sum() + 1) / (len(null) + 1)), 4),
                words=(sum(len(x) for x in gA), sum(len(x) for x in gB)))
OUT = {"regions": {}}
names = sorted(groups)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        OUT["regions"][f"{names[i]} vs {names[j]}"] = test(groups[names[i]], groups[names[j]])
# controls with Linear B
lb = list(aegean.load("damos"))
lbg = collections.defaultdict(list)
for d in lb:
    p = d.id.split()[0]
    ws = [w.text.upper().split("-") for w in d.words if w.text.count("-") >= 1]
    if p in ("KN", "PY") and ws:
        lbg[p].append(ws)
# size-match: sample Linear B documents to the size of the Linear A regions being compared
def sample_words(g, nwords):
    g = g[:]; rng.shuffle(g); out, n = [], 0
    for x in g:
        if n >= nwords: break
        out.append(x); n += len(x)
    return out
ha = groups["Haghia Triada"]; ot = groups["Central (other)"] + groups["East"] + groups["West"]
n_ha, n_ot = sum(len(x) for x in ha), sum(len(x) for x in ot)
OUT["control_same_language_KN_vs_PY"] = test(sample_words(lbg["KN"], n_ha), sample_words(lbg["PY"], n_ot))
OUT["control_different_script_LA_vs_KN"] = test(ha + ot, sample_words(lbg["KN"], n_ha + n_ot))
OUT["LA_HT_vs_rest"] = test(ha, ot)
print(json.dumps(OUT, indent=0))

# ---------- (b) power and yield ----------
docs = [(d.id, doc_words(d), O.get(d.id, {}).get("group", "Other")) for d in la]
docs = [x for x in docs if x[1]]
def classifiable(sub, k=3):
    c = collections.Counter()
    for _, ws, _ in sub:
        for w in set("-".join(x) for x in ws):
            c[w] += 1
    return sum(v >= k for v in c.values())
curve = []
for frac in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
    vals = []
    for _ in range(60):
        sub = rng.sample(docs, int(len(docs) * frac))
        vals.append(classifiable(sub))
    curve.append((frac, len(docs) * frac, float(np.mean(vals))))
# fit power law y = a * n^b on the curve and extrapolate
xs = np.log([c[1] for c in curve]); ys = np.log([max(c[2], 0.1) for c in curve])
b, a = np.polyfit(xs, ys, 1)
proj = {f"{m}x corpus": round(float(math.exp(a) * (len(docs) * m) ** b)) for m in (1, 2, 3, 5, 10)}
# yield by kind of find: marginal words reaching 3+ uses when adding 100 documents of each kind
yield_by = {}
base = rng.sample(docs, int(len(docs) * 0.8))
rest = [d for d in docs if d not in base]
for g in ("Administrative clay", "Sealing devices", "Religious / votive", "Pottery & graffiti"):
    pool = [d for d in docs if d[2] == g]
    gains = []
    for _ in range(200):
        add = [rng.choice(pool) for _ in range(50)]
        gains.append(classifiable(base + add) - classifiable(base))
    yield_by[g] = dict(documents_in_corpus=len(pool), words_per_document=round(float(np.mean([len(d[1]) for d in pool])), 2),
                       new_classifiable_words_per_50_docs=round(float(np.mean(gains)), 1))
OUT["power"] = dict(documents_with_words=len(docs), curve=[dict(fraction=f, documents=round(n), classifiable_words=round(v, 1)) for f, n, v in curve],
                    growth_exponent=round(float(b), 2), projection=proj, yield_by_find_type=yield_by)
print(json.dumps(OUT["power"], indent=0))
json.dump(OUT, open("anchors/stats4.json", "w"), indent=1)
