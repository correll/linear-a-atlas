"""Z263 (data/z263_key.json): END vs START one-sign replacement matches of Linear A words in Linear B, KN and PY."""
import os, sys, json, re, collections, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis")
import aegean
PLAIN = re.compile(r"^[A-Z]*[AEIOU]$"); norm = lambda x: x.upper().replace("₂", "2").replace("₃", "3").strip("[]?")
LA = set()
for d in aegean.load("lineara"):
    for w in d.words:
        s = tuple(norm(x) for x in (w.signs or w.text.split("-")))
        if len(s) >= 3 and all(PLAIN.match(x) for x in s): LA.add(s)
LA = sorted(LA)
LB = collections.defaultdict(set)
for d in aegean.load("damos"):
    for w in d.words:
        t = tuple(x.upper() for x in w.text.split("-"))
        if len(t) >= 3 and all(PLAIN.match(x) for x in t): LB[d.id.split()[0]].add(t)
IX = {}
for site in ("KN", "PY"):
    E, S = collections.defaultdict(set), collections.defaultdict(set)
    for t in LB[site]: E[t[:-1]].add(t[-1]); S[t[1:]].add(t[0])
    IX[site] = (E, S)
def count(words, site, detail=False):
    E, S = IX[site]; e = s = 0; pairs = collections.Counter()
    for w in words:
        fe = E.get(w[:-1], set()) - {w[-1]}; fs = S.get(w[1:], set()) - {w[0]}
        e += bool(fe); s += bool(fs)
        if detail:
            for x in fe: pairs[(w[-1], x)] += 1 / len(fe)
    return (e, s, pairs) if detail else (e, s)
plain = sorted({x for w in LA for x in w}); rng = random.Random(263); NP = int(os.environ.get("NPERM", 2000))
res = {}
for site in ("KN", "PY"):
    e, s, pairs = count(LA, site, True); ne, ns = [], []; npair = collections.Counter()
    for _ in range(NP):
        p = plain[:]; rng.shuffle(p); m = dict(zip(plain, p)); W = [tuple(m[x] for x in w) for w in LA]
        a, b, pp = count(W, site, True)
        ne.append(a); ns.append(b)
        if site == "KN":
            inv = {v: k for k, v in m.items()}
            for (la, lb), c in pp.items(): npair[(inv[la], lb)] += c / NP
    res[site] = dict(END=e, END_null=round(float(np.mean(ne)), 2), END_p=float(np.mean([x >= e for x in ne])), END_excess=round(e - float(np.mean(ne)), 2),
                     START=s, START_null=round(float(np.mean(ns)), 2), START_p=float(np.mean([x >= s for x in ns])), START_excess=round(s - float(np.mean(ns)), 2))
    if site == "KN":
        res["KN_end_pairs"] = sorted(([f"{a}->{b}", round(c, 2), round(npair[(a, b)], 2)] for (a, b), c in pairs.items()), key=lambda r: -(r[1] - r[2]))[:20]
        lastA = collections.Counter(); lastN = collections.Counter(); repl = collections.Counter(); repN = collections.Counter()
        for (a, b), c in pairs.items(): lastA[a] += c; repl[b[-1]] += c
        for (a, b), c in npair.items(): lastN[a] += c; repN[b[-1]] += c
        res["KN_LA_last_sign"] = sorted(([k, round(v, 2), round(lastN[k], 2)] for k, v in lastA.items()), key=lambda r: -(r[1] - r[2]))[:12]
        res["KN_LB_replacement_vowel"] = {k: [round(repl[k], 2), round(repN[k], 2)] for k in "AEIOU"}
res["n_LA_words"] = len(LA)
k = res["KN"]; res["P1"] = dict(holds=k["END_p"] < 0.01 and k["END_excess"] > k["START_excess"]); res["P2"] = dict(holds=k["START_p"] > 0.05); res["P3"] = dict(holds=res["PY"]["END_p"] > 0.05)
json.dump(res, open(ROOT + "/data/z263_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
