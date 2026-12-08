"""SigLA replication of analysis/greek_adaptation.py (words of 3+ signs, Knossos and Pylos, -o / -a / -e)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random, sys
import numpy as np, aegean
rng = random.Random(22)
SY = re.compile(r"^([A-Z]*?)([AEIOU])$")
LA = set()
for o in json.load(open(ROOT + "/data/objects.json")):
    for w in (o.get("sigla_reading") or "").split():
        s = [x.upper() for x in w.split("-")]
        if len(s) >= 3 and all(SY.match(x) for x in s): LA.add(tuple(s))
voc = {k: set() for k in ("KN", "PY")}
for d in aegean.load("damos"):
    p = d.id.split()[0]
    if p in voc:
        for w in d.words: voc[p].add(w.text.upper())
syll = sorted({x for w in LA for x in w})
def hits(m, v, site):
    H = []
    for w in LA:
        t = [m[x] for x in w]
        if SY.match(t[-1]).group(2) == v: continue
        cand = "-".join(t[:-1] + [SY.match(t[-1]).group(1) + v])
        if cand in voc[site] and "-".join(t) not in voc[site]: H.append(("-".join(w), cand))
    return H
res = {}
for site in ("KN", "PY"):
    for v in ("O", "A", "E"):
        obs = hits({s: s for s in syll}, v, site); null = []
        for _ in range(10000):
            p = syll[:]; rng.shuffle(p); null.append(len(hits(dict(zip(syll, p)), v, site)))
        null = np.array(null)
        res[f"{site} -{v.lower()}"] = dict(observed=len(obs), shuffled_mean=round(float(null.mean()), 2), p=round(float(((null >= len(obs)).sum() + 1) / 10001), 5), pairs=sorted(obs))
        print(site, v, len(obs), round(null.mean(), 2), res[f"{site} -{v.lower()}"]["p"], sorted(obs))
json.dump(res, open(ROOT + "/data/greek_adaptation_sigla.json", "w"), indent=1, ensure_ascii=False)
