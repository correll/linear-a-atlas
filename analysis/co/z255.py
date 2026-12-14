"""Z255 (data/z255_key.json): sound values from cribs - wildcard matching of Linear A words against Linear B words,
gated by hiding each sign whose Linear B value is known."""
import os, sys, json, re, collections, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis")
import aegean
PLAIN = re.compile(r"^[A-Z]*[AEIOU]$"); OKB = re.compile(r"^[A-Z0-9*]+$")
norm = lambda x: x.upper().replace("₂", "2").replace("₃", "3")
LA = set()
for d in aegean.load("lineara"):
    for w in d.words:
        s = tuple(norm(x) for x in (w.signs or w.text.split("-")))
        if len(s) >= 3 and all(OKB.match(x) for x in s): LA.add(s)
LB = collections.defaultdict(set)
for d in aegean.load("damos"):
    site = d.id.split()[0]
    for w in d.words:
        s = tuple(x.upper() for x in w.text.split("-"))
        if len(s) >= 3 and all(OKB.match(x) for x in s): LB[site].add(s)
IDX = {}
for site, V in LB.items():
    ix = collections.defaultdict(list)
    for s in V:
        for i in range(len(s)): ix[(len(s), i, s[:i] + s[i + 1:])].append(s[i])
    IDX[site] = ix
cons = lambda x: re.match(r"^([A-Z]*?)[AEIOU]", x).group(1) if PLAIN.match(x) else x
def votes(X, words, site, m=None):
    v = collections.Counter(); n = 0
    for s in words:
        i = s.index(X); rest = s[:i] + s[i + 1:]
        if m: rest = tuple(m[r] for r in rest)
        f = set(IDX[site].get((len(s), i, rest), []))
        if f: n += 1; [v.update({x: 1 / len(f)}) for x in f]
    return v, n
def target_words(X):
    return [s for s in LA if s.count(X) == 1 and all(PLAIN.match(r) for j, r in enumerate(s) if r != X)]
plain = sorted({x for s in LA for x in s if PLAIN.match(x)})
def gate(site, m=None):
    rows = {}
    for X in plain:
        ws = target_words(X); v, n = votes(X, ws, site, m)
        if n: p = sorted(v.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]; rows[X] = dict(pred=p, informative=n, top=[(k, round(c, 2)) for k, c in v.most_common(4)])
    ex = sum(r["pred"] == X for X, r in rows.items()); co = sum(cons(r["pred"]) == cons(X) for X, r in rows.items())
    return rows, ex, co
res = {}; rng = random.Random(255); NP = int(os.environ.get("NPERM", 2000))
for site in ("KN", "PY"):
    rows, ex, co = gate(site); nE = []; nC = []
    for _ in range(NP):
        perm = plain[:]; rng.shuffle(perm); m = dict(zip(plain, perm)); _, e, c = gate(site, m); nE.append(e); nC.append(c)
    res[site] = dict(signs_scored=len(rows), exact=ex, consonant=co, null_exact=round(float(np.mean(nE)), 2), null_consonant=round(float(np.mean(nC)), 2),
                     p_exact=float(np.mean([x >= ex for x in nE])), p_consonant=float(np.mean([x >= co for x in nC])), rows=rows)
res["P1"] = dict(holds=res["KN"]["p_exact"] < 0.01); res["P2"] = dict(holds=res["KN"]["p_consonant"] < 0.01)
special = sorted({x for s in LA for x in s if not PLAIN.match(x)})
app = {}
for X in special:
    ws = [s for s in LA if s.count(X) == 1 and all(PLAIN.match(r) for r in s if r != X)]
    for site in ("KN", "PY"):
        v, n = votes(X, ws, site)
        if n: app.setdefault(X, {})[site] = dict(informative=n, candidate_words=len(ws), votes=[(k, round(c, 2)) for k, c in v.most_common(5)],
                                                  examples=[("-".join(s), sorted(set(IDX[site].get((len(s), s.index(X), s[:s.index(X)] + s[s.index(X) + 1:]), [])))) for s in ws if IDX[site].get((len(s), s.index(X), s[:s.index(X)] + s[s.index(X) + 1:]))][:6])
res["P3_P4_special_and_undeciphered"] = app
json.dump(res, open(ROOT + "/data/z255_result.json", "w"), indent=1, ensure_ascii=False)
for site in ("KN", "PY"): print(site, {k: v for k, v in res[site].items() if k != "rows"})
print("P1", res["P1"], "P2", res["P2"])
for X, d in app.items(): print(X, d)
