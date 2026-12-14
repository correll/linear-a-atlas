"""Z256 (data/z256_key.json): one consonant posterior per sign from three channels (CRIB, COMPANY, ALT), product of
experts with one prior, gated by leaving each known sign out; permutation null renames the plain signs."""
import os, sys, json, re, collections, random, math
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis")
import aegean
PLAIN = re.compile(r"^[A-Z]*[AEIOU]$"); OKB = re.compile(r"^[A-Z0-9*+]+$")
norm = lambda x: x.upper().replace("₂", "2").replace("₃", "3").strip("[]?")
def cons(x): return "V" if x in "AEIOU" else re.match(r"^([A-Z]*?)[AEIOU]$", x).group(1)
W0 = []
for d in aegean.load("lineara"):
    for w in d.words:
        s = tuple(norm(x) for x in (w.signs or w.text.split("-")))
        if len(s) >= 2 and all(s) and all(OKB.match(x) for x in s): W0.append(s)
TYPES0 = sorted(set(W0))
cnt = collections.Counter(x for w in W0 for x in w)
SIGNS = sorted(s for s, c in cnt.items() if c >= 5 and not re.match(r"^[A-Z]{3,}", s) or (c >= 5 and PLAIN.match(s)))
SIGNS = [s for s in SIGNS if PLAIN.match(s) or s.startswith("*") or re.match(r"^[A-Z]+\d$", s)]
KNOWN = [s for s in SIGNS if PLAIN.match(s)]
PLAINALL = sorted({x for w in W0 for x in w if PLAIN.match(x)})
LB = set()
for d in aegean.load("damos"):
    if d.id.split()[0] != "KN": continue
    for w in d.words:
        s = tuple(x.upper() for x in w.text.split("-"))
        if len(s) >= 3 and all(OKB.match(x) for x in s): LB.add(s)
IX = collections.defaultdict(list)
for s in LB:
    for i in range(len(s)):
        if PLAIN.match(s[i]): IX[(len(s), i, s[:i] + s[i + 1:])].append(s[i])
CLASSES = sorted({cons(s) for s in KNOWN})
def channels(types):
    """types: renamed word types. Returns per-sign vote Counters over consonant classes for CRIB, COMPANY, ALT,
    with the sign's own label never used."""
    tset = set(types)
    crib = {X: collections.Counter() for X in SIGNS}
    for s in types:
        if len(s) < 3: continue
        for X in set(s):
            if X not in crib or s.count(X) != 1: continue
            if not all(PLAIN.match(r) for r in s if r != X): continue
            i = s.index(X); f = {cons(x) for x in IX.get((len(s), i, s[:i] + s[i + 1:]), []) if cons(x) in CLASSES}
            for c in f: crib[X][c] += 1 / len(f)
    idx = {s: i for i, s in enumerate(SIGNS)}; n = len(SIGNS)
    F = np.zeros((n, 2 * n + 3))
    for w in types:
        for i, x in enumerate(w):
            if x not in idx: continue
            r = idx[x]
            if i > 0 and w[i - 1] in idx: F[r, idx[w[i - 1]]] += 1
            if i < len(w) - 1 and w[i + 1] in idx: F[r, n + idx[w[i + 1]]] += 1
            F[r, 2 * n + (0 if i == 0 else 2 if i == len(w) - 1 else 1)] += 1
    P = np.sqrt(F / np.maximum(F.sum(1, keepdims=True), 1)); S = P @ P.T
    comp = {}
    for X in SIGNS:
        nb = sorted((t for t in KNOWN if t != X), key=lambda t: -S[idx[X], idx[t]])[:3]
        comp[X] = collections.Counter(cons(t) for t in nb)
    alt = {X: collections.Counter() for X in SIGNS}
    stems = collections.defaultdict(set)
    for w in tset:
        if len(w) >= 2: stems[w[:-1]].add(w[-1])
    for st, ends in stems.items():
        for X in ends:
            if X in alt:
                for Y in ends:
                    if Y != X and PLAIN.match(Y): alt[X][cons(Y)] += 1
    return dict(CRIB=crib, COMPANY=comp, ALT=alt)
def prior(excl):
    c = collections.Counter(cons(s) for s in KNOWN if s != excl); t = sum(c.values())
    return {k: (c[k] + 1) / (t + len(CLASSES)) for k in CLASSES}   # code_fix: add-one, a class whose only sign is held out had prior 0
def dist(v, pr):
    t = sum(v.values()); return {c: (v.get(c, 0) + pr[c]) / (t + 1) for c in CLASSES}
def posterior(ch, X):
    pr = prior(X); out = {k: dist(ch[k][X], pr) for k in ch}
    comb = {c: math.prod(out[k][c] for k in ch) / pr[c] ** (len(ch) - 1) for c in CLASSES}; z = sum(comb.values())
    out["COMBINED"] = {c: v / z for c, v in comb.items()}; return out
def score(types):
    ch = channels(types); acc = collections.Counter(); lp = collections.defaultdict(float); rows = {}
    for X in KNOWN:
        po = posterior(ch, X); t = cons(X); rows[X] = po
        for k, p in po.items(): acc[k] += max(p, key=p.get) == t; lp[k] += math.log(p[t])
    return acc, {k: v / len(KNOWN) for k, v in lp.items()}, rows, ch
acc, lp, rows, ch = score(TYPES0)
rng = random.Random(256); NP = int(os.environ.get("NPERM", 1000)); nacc = collections.defaultdict(list)
for _ in range(NP):
    perm = PLAINALL[:]; rng.shuffle(perm); m = dict(zip(PLAINALL, perm))
    a, _, _, _ = score(sorted({tuple(m.get(x, x) for x in w) for w in TYPES0}))
    for k in a: nacc[k].append(a[k])
res = dict(code_fix="prior smoothed add-one over classes: a consonant series whose only known sign is the held-out one had prior 0 (division by zero); not in the key", known_signs=len(KNOWN), classes=CLASSES, gate={k: dict(top1=acc[k], null_top1=round(float(np.mean(nacc[k])), 2),
            p=float(np.mean([x >= acc[k] for x in nacc[k]])), mean_logp_true=round(lp[k], 3)) for k in ["CRIB", "COMPANY", "ALT", "COMBINED"]})
res["P1"] = dict(holds=res["gate"]["COMBINED"]["p"] < 0.01)
res["P2"] = dict(holds=all(lp["COMBINED"] > lp[k] for k in ["CRIB", "COMPANY", "ALT"]))
bins = [(0, .3), (.3, .5), (.5, 1.01)]; rel = {}
for lo, hi in bins:
    xs = [(X, r["COMBINED"]) for X, r in rows.items() if lo <= max(r["COMBINED"].values()) < hi]
    rel[f"{lo}-{min(hi,1)}"] = f"{sum(max(p, key=p.get) == cons(X) for X, p in xs)}/{len(xs)}"
res["reliability_by_top_prob"] = rel
res["known_rows"] = {X: dict(true=cons(X), pred=max(r["COMBINED"], key=r["COMBINED"].get), p_top=round(max(r["COMBINED"].values()), 2)) for X, r in rows.items()}
app = {}
for X in SIGNS:
    if X in KNOWN: continue
    po = posterior(ch, X); top = sorted(po["COMBINED"].items(), key=lambda kv: -kv[1])[:4]
    app[X] = dict(uses=cnt[X], combined_top=[(c, round(p, 2)) for c, p in top],
                  votes={k: dict(ch[k][X]) for k in ch})
res["P3_application"] = app
json.dump(res, open(ROOT + "/data/z256_result.json", "w"), indent=1, ensure_ascii=False, default=float)
print(json.dumps({k: res[k] for k in ["known_signs", "gate", "P1", "P2", "reliability_by_top_prob"]}, indent=1))
for X, a in app.items(): print(X, a["uses"], a["combined_top"])
