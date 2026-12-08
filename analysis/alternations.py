"""Which consonants alternate in Linear A? Word pairs that differ in one syllable with the same vowel
(e.g. DA-x / RA-x). Davis's phonology predicts D~R (a dental fricative written d, heard near l/r) and
PU₂~PU / P~W alternations. Observed counts per consonant pair are compared with random relabelling of
consonants (same syllable inventory and words), and with Linear B as a control."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, re, random, collections, itertools
import numpy as np
import aegean
rng = random.Random(10)
def split(s):
    s = s.replace("₂", "2").replace("₃", "3")
    m = re.match(r"^([A-Z]*?)([AEIOU]|AI|AU)(\d?)$", s)
    return (m.group(1) + m.group(3), m.group(2)) if m else None
def words(docs, upper=True):
    W = set()
    for d in docs:
        for w in d.words:
            s = [x.upper() for x in (w.signs if hasattr(w, "signs") and w.signs else w.text.split("-"))]
            if len(s) >= 2 and all(split(x) for x in s):
                W.add(tuple(split(x) for x in s))
    return W
def alternations(W):
    byshape = collections.defaultdict(list)
    for w in W:
        for i in range(len(w)):
            key = tuple(x if j != i else ("*", x[1]) for j, x in enumerate(w))
            byshape[key].append(w[i][0])
    c = collections.Counter()
    for k, cons in byshape.items():
        for a, b in itertools.combinations(sorted(set(cons)), 2):
            c[(a, b)] += 1
    return c
def relabel(W, cons):
    perm = cons[:]; rng.shuffle(perm); m = dict(zip(cons, perm))
    return {tuple((m[c], v) for c, v in w) for w in W}
out = {}
for name, docs in (("Linear A", aegean.load("lineara")), ("Linear B (Knossos)", [d for d in aegean.load("damos") if d.id.startswith("KN")])):
    W = words(docs)
    cons = sorted({c for w in W for c, _ in w})
    obs = alternations(W)
    sims = collections.defaultdict(list)
    for _ in range(10000):
        a = alternations(relabel(W, cons))
        for k in set(obs) | set(a): sims[k].append(a.get(k, 0))
    rows = []
    for k, v in obs.items():
        s = np.array(sims[k] + [0] * (300 - len(sims[k])))
        rows.append(dict(pair="~".join(x or "Ø" for x in k), observed=v, expected=round(float(s.mean()), 2),
                         ratio=round(v / max(s.mean(), 0.05), 2), p=round(float(((s >= v).sum() + 1) / 10001), 5)))
    rows.sort(key=lambda r: (r["p"], -r["ratio"]))
    out[name] = dict(words=len(W), pairs=rows[:40])
    print(name, len(W))
    for r in rows[:15]: print("  ", r)
    for want in ("D~R", "P~P2", "P2~W", "R~T", "D~T"):
        print("   check", want, [r for r in rows if r["pair"] == want])
json.dump(out, open(ROOT + "/data/alternations.json", "w"), indent=1)
