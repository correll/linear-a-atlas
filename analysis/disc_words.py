"""Phaistos Disc words read with Davis's 14 homomorph values: how many match whole Linear A words?
Unmapped Disc signs are wildcards; a match needs the same length and at least two mapped signs.
Controls: values permuted among the 14 signs; Disc signs scrambled across the text."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, re
import numpy as np
import aegean
rng = random.Random(21)
DISC = json.load(open("/home/claude/work/disc_text.json"))
words = [[s.zfill(2) for s in g if s not in ("46", "??")] for side in ("side_a", "side_b") for g in DISC[side]]
DAVIS = {"19": "DA", "31": "KU", "34": "PI", "12": "QE", "45": "RA₂", "22": "SA", "35": "TE", "25": "*86",
         "08": "I", "16": "KI", "29": "MA", "23": "NA", "36": "NI", "07": "TI"}
LA = {tuple(w.signs) for d in aegean.load("lineara") for w in d.words if len(w.signs) >= 2}
bylen = {}
for w in LA: bylen.setdefault(len(w), []).append(w)
def matches(ws, mp):
    hits = []
    for w in ws:
        known = [(i, mp[s]) for i, s in enumerate(w) if s in mp]
        if len(known) < 2 or len(w) < 2: continue
        for c in bylen.get(len(w), []):
            if all(c[i] == v for i, v in known):
                hits.append(("-".join(w), "-".join(c), len(known))); break
    return hits
real = matches(words, DAVIS)
signs, vals = list(DAVIS), list(DAVIS.values())
n1 = []
for _ in range(5000):
    v = vals[:]; rng.shuffle(v); n1.append(len(matches(words, dict(zip(signs, v)))))
flat = [s for w in words for s in w]; lens = [len(w) for w in words]
n2 = []
for _ in range(5000):
    f = flat[:]; rng.shuffle(f); it = iter(f); n2.append(len(matches([[next(it) for _ in range(L)] for L in lens], DAVIS)))
n1, n2 = np.array(n1), np.array(n2)
out = dict(matches=len(real), detail=real, permuted_values=dict(mean=round(float(n1.mean()), 2), p=round(float(((n1 >= len(real)).sum() + 1) / 5001), 4)),
           scrambled_disc=dict(mean=round(float(n2.mean()), 2), p=round(float(((n2 >= len(real)).sum() + 1) / 5001), 4)))
print(json.dumps(out, indent=1, ensure_ascii=False))
json.dump(out, open(ROOT + "/data/disc_words.json", "w"), ensure_ascii=False, indent=1)
