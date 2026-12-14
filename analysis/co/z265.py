"""Z265 (data/z265_key.json): name-crib counts (name_cribs.py rules) against Markov-chain synthetic Linear A corpora."""
import os, sys, json, re, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis")
import aegean
SY = re.compile(r"^([A-Z]*?)([AEIOU])$")
LA = set(); ALLW = set()
for d in aegean.load("lineara"):
    for w in d.words:
        s = tuple(x.upper() for x in (w.signs or w.text.split("-")))
        if all(SY.match(x) for x in s):
            if len(s) >= 3: LA.add(s)
            if len(s) >= 2: ALLW.add(s)
voc = {k: set() for k in ("KN", "PY")}
for d in aegean.load("damos"):
    p = d.id.split()[0]
    if p in voc:
        for w in d.words:
            if not re.search(r"[\[\]?]", w.text): voc[p].add(w.text.upper())
def cv(x): m = SY.match(x); return m.group(1), m.group(2)
def forms(t):
    j = "-".join(t); c, v = cv(t[-1]); out = {"exact": [j]}
    out["last vowel -> o"] = [] if v == "O" else ["-".join(t[:-1] + (c + "O",))]
    out["last vowel -> other"] = ["-".join(t[:-1] + (c + u,)) for u in "AEIOU" if u != v and u != "O"]
    out["+ -jo / -ja"] = [j + "-JO", j + "-JA"]
    out["initial A- dropped"] = ["-".join(t[1:])] if t[0] == "A" and len(t) >= 4 else []
    return out
RULES = list(forms(("KA", "KA", "KA")))
def count(words):
    c = collections.Counter()
    for s in words:
        F = forms(s)
        for site in ("KN", "PY"):
            any_ = False
            for r in RULES:
                if any(f in voc[site] for f in F[r]): c[(site, r)] += 1; any_ = True
            c[(site, "union")] += any_
    return c
start = collections.Counter(s[0] for s in ALLW); tr = collections.defaultdict(collections.Counter)
for s in ALLW:
    for a, b in zip(s, s[1:]): tr[a][b] += 1
lens = [len(s) for s in LA]
def draw(c, rng): k = list(c); return rng.choices(k, weights=[c[x] for x in k])[0]
def synth(rng):
    out = set()
    while len(out) < len(LA):
        n = rng.choice(lens); s = [draw(start, rng)]
        while len(s) < n and tr[s[-1]]: s.append(draw(tr[s[-1]], rng))
        if len(s) == n: out.add(tuple(s))
    return out
real = count(LA); rng = random.Random(265); S = [count(synth(rng)) for _ in range(int(os.environ.get("NSYN", 200)))]
res = {"n_LA_types": len(LA)}
for site in ("KN", "PY"):
    for r in RULES + ["union"]:
        v = [s[(site, r)] for s in S]
        res[f"{site} | {r}"] = dict(real=real[(site, r)], synth_mean=round(float(np.mean(v)), 2), synth_p95=float(np.percentile(v, 95)), p=round((1 + sum(x >= real[(site, r)] for x in v)) / (1 + len(v)), 4))
res["P1"] = dict(holds=res["KN | exact"]["p"] < 0.01); res["P2"] = dict(holds=res["KN | last vowel -> o"]["p"] < 0.01)
res["P3"] = dict(holds=res["KN | + -jo / -ja"]["p"] < 0.01); res["P4"] = dict(holds=res["PY | exact"]["p"] > 0.05)
json.dump(res, open(ROOT + "/data/z265_result.json", "w"), indent=1, ensure_ascii=False)
for k, v in res.items(): print(k, v)
