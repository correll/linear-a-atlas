"""Direction 5, Cretan Hieroglyphic: Davis (2026, Table 9.2) 21 CH/LB/LA homomorphs, tested on the
complete index of CH sign groups (Civitillo, appendix to 'Cretan Hieroglyphic', CUP 2024), with
three controls as for the Phaistos Disc. Same test against Linear B as comparison."""
import json, re, random, collections
import numpy as np
import aegean
rng = random.Random(17)
txt = open("anchors/texts_CH_appendix.txt").read()
seqs = []
for line in txt.splitlines():
    for m in re.finditer(r"(?<![\d-])((?:\d{3})(?:-\d{3})+)(?![\d-])", line):
        seqs.append(m.group(1).split("-"))
# keep distinct sequences (the index lists each sequence once per document; use sequence types)
types = sorted({tuple(s) for s in seqs})
print("CH sequences found:", len(seqs), "distinct:", len(types))
MAP = {"042": "A", "094": "E", "008": "I", "038": "JA", "007": "MI", "012": "MU", "052": "NE", "095": "RA", "031": "RE",
       "010": "RI", "070": "RO", "092": "RU", "019": "SA", "025": "TE", "049": "TI", "041": "WA", "005": "ZU", "017": "AU",
       "006": "NWA", "069": "RA₂", "040": "*86"}
def corpus_pairs(docs, key):
    P = set(); F = collections.Counter()
    for d in docs:
        for w in d.words:
            s = [x.upper() for x in key(w)]
            F.update(s)
            P.update(zip(s, s[1:]))
    return P, F
LAP, LAF = corpus_pairs(aegean.load("lineara"), lambda w: list(w.signs))
LBP, LBF = corpus_pairs(aegean.load("damos"), lambda w: w.text.split("-"))
missing = [v for v in MAP.values() if v not in LAF]
print("values missing from Linear A corpus:", missing)
def pairs(ss):
    return sorted({(a, b) for s in ss for a, b in zip(s, s[1:]) if a in MAP and b in MAP})
def score(ss, mp, P):
    pr = pairs(ss)
    return sum((mp[a], mp[b]) in P for a, b in pr), len(pr)
res = {}
signs = list(MAP); vals = [MAP[s] for s in signs]
flat = [x for s in types for x in s]; lens = [len(s) for s in types]
for name, P, F in (("Linear A", LAP, LAF), ("Linear B", LBP, LBF)):
    obs, n = score(types, MAP, P)
    n1 = []
    for _ in range(20000):
        v = vals[:]; rng.shuffle(v); n1.append(score(types, dict(zip(signs, v)), P)[0])
    n1 = np.array(n1)
    ranked = [s for s, _ in F.most_common() if not s.startswith("*") or s == "*86"]
    rank = {s: i for i, s in enumerate(ranked)}
    n3 = []
    for _ in range(10000):
        mp, used = {}, set()
        for s in signs:
            r = rank.get(MAP[s], len(ranked) - 1)
            c = [x for x in ranked[max(0, r - 4): r + 5] if x not in used] or [x for x in ranked if x not in used]
            x = rng.choice(c); used.add(x); mp[s] = x
        n3.append(score(types, mp, P)[0])
    n3 = np.array(n3)
    n2 = []
    for _ in range(10000):
        f = flat[:]; rng.shuffle(f); it = iter(f)
        sc, m = score([[next(it) for _ in range(L)] for L in lens], MAP, P)
        n2.append(sc / m if m else 0)
    n2 = np.array(n2)
    p = lambda a, o: round(float(((a >= o).sum() + 1) / (len(a) + 1)), 4)
    res[name] = dict(pairs=n, observed=obs, hit_rate=round(obs / n, 3),
                     permuted_values=dict(mean=round(float(n1.mean()), 1), p=p(n1, obs)),
                     frequency_matched=dict(mean=round(float(n3.mean()), 1), p=p(n3, obs)),
                     scrambled_ch=dict(mean_hit_rate=round(float(n2.mean()), 3), p=p(n2, obs / n)))
res["davis_reported"] = "CH vs LA 32/60; CH vs LB 40/60"
res["sequences"] = dict(found=len(seqs), distinct=len(types))
print(json.dumps(res, indent=1))
json.dump(res, open("anchors/ch_davis.json", "w"), ensure_ascii=False, indent=1)
