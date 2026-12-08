"""Direction 5: replicate Davis's (2026, ch. 8) test that the Phaistos Disc writes the Linear A language,
using his own 14 Disc/Linear B/Linear A homomorphs (his Table 8.2), and add two stricter controls.

Score = word-internal Disc sign pairs (both signs among the 14) whose Linear A homomorph pair occurs
inside a Linear A word.
Null 1 (Davis's): the 14 values permuted among the 14 Disc signs.
Null 2: the Disc scrambled (sign order shuffled within the text, word lengths kept), Davis's mapping kept.
Null 3: frequency-matched random mappings: each Disc sign gets a random Linear A sign of similar
        corpus frequency (tests whether the score just reflects frequent signs meeting frequent signs).
"""
import json, random, collections
import numpy as np
import aegean
rng = random.Random(13)
DISC = json.load(open("/home/claude/work/disc_text.json"))
words = []
for side in ("side_a", "side_b"):
    for g in DISC[side]:
        words.append([s for s in g if s not in ("46", "??")])
# Davis Table 8.2: PD (Evans) -> AB number -> Linear A value
DAVIS = {"19": "DA", "31": "KU", "34": "PI", "12": "QE", "45": "RA₂", "22": "SA", "35": "TE", "25": "*86",
         "08": "I", "16": "KI", "29": "MA", "23": "NA", "36": "NI", "07": "TI"}
norm = lambda s: s.zfill(2)
words = [[norm(s) for s in w] for w in words]
la_pairs = collections.Counter(); la_freq = collections.Counter()
for d in aegean.load("lineara"):
    for w in d.words:
        s = list(w.signs)
        la_freq.update(s)
        for a, b in zip(s, s[1:]):
            la_pairs[(a, b)] += 1
LP = set(la_pairs)
def pairs(ws):
    return [(a, b) for w in ws for a, b in zip(w, w[1:]) if a in DAVIS and b in DAVIS]
def score(ws, mp):
    P = pairs(ws)
    return sum((mp[a], mp[b]) in LP for a, b in P), len(P)
obs, n = score(words, DAVIS)
signs = list(DAVIS); vals = [DAVIS[s] for s in signs]
null1 = []
for _ in range(50000):
    v = vals[:]; rng.shuffle(v); null1.append(score(words, dict(zip(signs, v)))[0])
null1 = np.array(null1)
flat = [s for w in words for s in w]; lens = [len(w) for w in words]
null2 = []
for _ in range(20000):
    f = flat[:]; rng.shuffle(f); it = iter(f)
    null2.append(score([[next(it) for _ in range(L)] for L in lens], DAVIS)[0])
null2 = np.array(null2)
ranked = [s for s, _ in la_freq.most_common() if not s.startswith("*") or s == "*86"]
rank = {s: i for i, s in enumerate(ranked)}
null3 = []
for _ in range(20000):
    mp, used = {}, set()
    for s in signs:
        r = rank.get(DAVIS[s], len(ranked) - 1)
        cands = [x for x in ranked[max(0, r - 4): r + 5] if x not in used]
        x = rng.choice(cands); used.add(x); mp[s] = x
    null3.append(score(words, mp)[0])
null3 = np.array(null3)
p = lambda a: round(float(((a >= obs).sum() + 1) / (len(a) + 1)), 4)
out = dict(disc_pairs_scored=n, observed=obs,
           davis_reported="17/23 (his corpus)",
           null_permuted_values=dict(mean=round(float(null1.mean()), 2), p=p(null1)),
           null_scrambled_disc=dict(mean=round(float(null2.mean()), 2), p=p(null2)),
           null_frequency_matched=dict(mean=round(float(null3.mean()), 2), p=p(null3)),
           mapping=DAVIS, pairs=[f"{a}-{b} -> {DAVIS[a]}-{DAVIS[b]} {'yes' if (DAVIS[a], DAVIS[b]) in LP else 'no'}" for a, b in pairs(words)])
print(json.dumps({k: v for k, v in out.items() if k != "pairs"}, indent=1))
json.dump(out, open("/home/claude/work/anchors/disc_davis.json", "w"), ensure_ascii=False, indent=1)
