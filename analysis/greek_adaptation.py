"""Direction 1 extension: Minoan words adapted into Greek. Linear A names ending in -RE / -RU turn up in Linear B as
-ro (DI-DE-RU / di-de-ro, PA-JA-RE / pa-ja-ro; Steele & Meissner 2017). Search systematically: for every Linear A
word of 2+ signs, replace the vowel of its last sign by -o and look for the result in Knossos and Pylos Linear B.
Exact matches are excluded (they are counted in 'Knossos Linear B kept Minoan names'). Control: Linear A sign values
shuffled among signs (10,000 draws), and the same search with -a and -e instead of -o."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import collections, random, json, re
import numpy as np, aegean
rng = random.Random(21)
import sys
MINLEN = int(sys.argv[1]) if len(sys.argv) > 1 else 2
SY = re.compile(r"^([A-Z]*?)([AEIOU])$")
LA = set()
for d in aegean.load("lineara"):
    for w in d.words:
        s = [x.upper() for x in (w.signs or w.text.split("-"))]
        if len(s) >= MINLEN and all(SY.match(x) for x in s): LA.add(tuple(s))
voc = {k: set() for k in ("KN", "PY")}
for d in aegean.load("damos"):
    p = d.id.split()[0]
    if p in voc:
        for w in d.words: voc[p].add(w.text.upper())
syll = sorted({x for w in LA for x in w})
def swap(s, v):
    m = SY.match(s); c = m.group(1)
    return c + v
def hits(m, v, site):
    H = []
    for w in LA:
        t = [m[x] for x in w]
        if SY.match(t[-1]).group(2) == v: continue
        cand = "-".join(t[:-1] + [swap(t[-1], v)])
        if cand in voc[site] and "-".join(t) not in voc[site]: H.append(("-".join(w), cand))
    return H
ident = {s: s for s in syll}
res = {}
for site in ("KN", "PY"):
    for v in ("O", "A", "E"):
        obs = hits(ident, v, site); null = []
        for _ in range(10000):
            p = syll[:]; rng.shuffle(p); null.append(len(hits(dict(zip(syll, p)), v, site)))
        null = np.array(null)
        res[f"{site} -{v.lower()}"] = dict(observed=len(obs), shuffled_mean=round(float(null.mean()), 2), p=round(float(((null >= len(obs)).sum() + 1) / 10001), 5),
                                           pairs=sorted(obs))
        print(site, v, len(obs), round(null.mean(), 2), res[f"{site} -{v.lower()}"]["p"], sorted(obs)[:20])
json.dump(res, open(ROOT + f"/data/greek_adaptation{'' if MINLEN == 2 else '_3plus'}.json", "w"), indent=1, ensure_ascii=False)
