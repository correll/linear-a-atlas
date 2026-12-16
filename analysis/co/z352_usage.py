"""Z352, usage part (key data/z352_key.json): the rates of the usage clue (Z325 A) with known words as uncertain as Linear A's. Same 30 draws
of 42 labelled words, same bins, same 20,000 refits. Each labelled person keeps its place among the examples only at the rate of
co/known_noise.py; otherwise a word that is no person, with the features it has, stands there labelled person. The scored words and their
true classes are those of Z325; a word that has taken a person's place is left out of the examples when it is scored itself.
Writes data/z352_usage.json ('dry': 20 refits, counts only; CLEANKNOWN=1: the certain known words of Z325, check only, nothing written)."""
import os, sys, json, random, collections
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; DRY = "dry" in sys.argv[1:]; CLEAN = bool(os.environ.get("CLEANKNOWN")); sys.path[:0] = [ROOT + "/analysis", ROOT + "/analysis/co"]
s = open(ROOT + "/analysis/co/z325.py").read(); G = {"__name__": "x"}; exec(s[:s.index("def loo(")], G); KC, votes, K4 = G["KC"], G["votes"], G["K4"]; M = 20 if DRY else 20000
import known_noise as KN
Fb, Yb, Wb = KC.lb_data(); _, Yla, _ = KC.la_data(); mix = collections.Counter(Yla)
KC.K4 = K4 + ["title", "goods", "qualifier"]; Fx, Yx, Wx = KC.lb_data(); KC.K4 = K4; KX = dict(zip(Wx, Yx)); FE = {w: Fx[i] for i, w in enumerate(Wx)}; FE.update({w: Fb[i] for i, w in enumerate(Wb)}); KX.update(dict(zip(Wb, Yb)))
X = [w for w in sorted(Wx) if w not in set(Wb)]; by = collections.defaultdict(list)
for i, k in enumerate(Yb): by[k].append(i)
weight = 42 / len(Wb); rng = np.random.default_rng(325); a = []; b = []; swapped = []
def score(ex, lab, T):
    """votes for the words T from the examples ex (word -> features), scaled on the examples"""
    F = np.array([FE[w] for w in ex]); mu, sd = F.mean(0), F.std(0) + 1e-9; return votes((F - mu) / sd, np.array([K4.index(k) for k in lab]), (np.array([FE[w] for w in T]) - mu) / sd, M, rng)
for d in range(30):
    r = random.Random(100 + d); idx = [i for k, m in mix.items() for i in r.sample(by[k], min(m, len(by[k])))]; W = [Wb[i] for i in idx]; known = {w: KX[w] for w in W}
    nz = KN.noisy(known, KX, d); gone = [w for w in W if w not in nz]; new = sorted(w for w in nz if w not in known); swapped.append(len(new)); ex = W if not new else [w for w in W if w in nz] + new; lab = [nz[w] for w in ex]
    for w in W:   # each of the 42 scored from the others; if its place was taken, the word that took it is left out too, so that 41 examples remain
        out = {w} | ({new[gone.index(w)]} if w in gone else set()); k = [i for i, v in enumerate(ex) if v not in out]; v = score([ex[i] for i in k], [lab[i] for i in k], [w])[0]; a.append((float(v.max()), int(K4[int(v.argmax())] == KX[w])))
    rest = [w for w in X if w not in new]; V = list(zip(rest, score(ex, lab, rest)))
    for w in X:
        if w in new: k = [i for i, v in enumerate(ex) if v != w]; V.append((w, score([ex[i] for i in k], [lab[i] for i in k], [w])[0]))
    for w, v in V: b.append((float(v.max()), int(KX[w] == "title" and K4[int(v.argmax())] == "person")))
out = {}
for lo, hi in KC.BINS:
    p = [c for t, c in a if lo <= t < hi]; q = [c for t, c in b if lo <= t < hi]
    out[f"{lo:.1f}-{min(hi, 1):.1f}"] = dict(four_class_cases=len(p), added_cases=len(q)) if DRY else dict(four_class_cases=len(p), four_class_right=round(sum(p) / len(p), 3), added_cases=len(q), added_right=sum(q), incl=round((sum(p) + weight * sum(q)) / (len(p) + weight * len(q)), 3))
print("scored", len(a), len(b), "places taken per draw", np.mean(swapped)); print(json.dumps(out, indent=1))
if not DRY and not CLEAN: json.dump(dict(test="Z352, usage part", refits=M, rate_of_known_persons=round(KN.RATE, 4), places_taken_per_draw=round(float(np.mean(swapped)), 2), bins=out, certain_known_words=json.load(open(ROOT + "/data/z325_result.json"))["bins"]), open(ROOT + "/data/z352_usage.json", "w"), indent=1)
