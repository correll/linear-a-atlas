"""Z260 (data/z260_key.json): cross-script sign company, Linear A signs vs Knossos Linear B signs."""
import os, sys, json, re, collections, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; sys.path.insert(0, ROOT + "/analysis")
import aegean
PLAIN = re.compile(r"^[A-Z]*[AEIOU]$"); OKB = re.compile(r"^[A-Z0-9*+]+$")
norm = lambda x: x.upper().replace("₂", "2").replace("₃", "3").strip("[]?")
cons = lambda x: "V" if x in "AEIOU" else re.match(r"^([A-Z]*?)[AEIOU]$", x).group(1)
LA = set()
for d in aegean.load("lineara"):
    for w in d.words:
        s = tuple(norm(x) for x in (w.signs or w.text.split("-")))
        if len(s) >= 2 and all(s) and all(OKB.match(x) for x in s): LA.add(s)
LB = set()
for d in aegean.load("damos"):
    if d.id.split()[0] != "KN": continue
    for w in d.words:
        t = tuple(x.upper() for x in w.text.split("-"))
        if len(t) >= 2 and all(OKB.match(x) for x in t): LB.add(t)
cntA = collections.Counter(x for s in LA for x in s)
LBP = sorted({x for t in LB for x in t if PLAIN.match(x)})
NB = LBP; ni = {s: i for i, s in enumerate(NB)}
def profiles(words, signs):
    F = {X: np.zeros(2 * len(NB) + 3) for X in signs}
    for w in words:
        for i, x in enumerate(w):
            if x not in F: continue
            if i > 0 and w[i - 1] in ni and w[i - 1] != x: F[x][ni[w[i - 1]]] += 1
            if i < len(w) - 1 and w[i + 1] in ni and w[i + 1] != x: F[x][len(NB) + ni[w[i + 1]]] += 1
            F[x][2 * len(NB) + (0 if i == 0 else 2 if i == len(w) - 1 else 1)] += 1
    out = {}
    for X, f in F.items():
        parts = [f[:len(NB)], f[len(NB):2 * len(NB)], f[2 * len(NB):]]
        out[X] = np.sqrt(np.concatenate([p / p.sum() if p.sum() else p for p in parts]) / 3)
    return out
PB = profiles(LB, LBP); MB = np.array([PB[y] for y in LBP])
TARGET = sorted(x for x, c in cntA.items() if c >= 5)
KNOWN = [x for x in TARGET if PLAIN.match(x)]
def predict(words):
    PA = profiles(words, TARGET); return {X: [LBP[j] for j in np.argsort(-(MB @ PA[X]))[:3]] for X in TARGET}
def score(pred): return sum(cons(pred[X][0]) == cons(X) for X in KNOWN), sum(pred[X][0] == X for X in KNOWN)
pred = predict(LA); c, e = score(pred)
plainA = sorted(x for x in cntA if PLAIN.match(x)); rng = random.Random(260); NC, NE = [], []
for _ in range(int(os.environ.get("NPERM", 1000))):
    p = plainA[:]; rng.shuffle(p); m = dict(zip(plainA, p))
    pp = predict({tuple(m.get(x, x) for x in w) for w in LA})
    a, b = score(pp); NC.append(a); NE.append(b)
byf = {}
for lo, hi in [(5, 19), (20, 49), (50, 99999)]:
    xs = [X for X in KNOWN if lo <= cntA[X] <= hi]; byf[f"{lo}-{hi}"] = dict(consonant=f"{sum(cons(pred[X][0]) == cons(X) for X in xs)}/{len(xs)}", exact=f"{sum(pred[X][0] == X for X in xs)}/{len(xs)}")
res = dict(known=len(KNOWN), consonant=c, null_cons=round(float(np.mean(NC)), 2), p_cons=float(np.mean([x >= c for x in NC])),
           exact=e, null_exact=round(float(np.mean(NE)), 2), p_exact=float(np.mean([x >= e for x in NE])), by_frequency=byf,
           known_rows={X: pred[X] for X in KNOWN}, other_signs={X: dict(uses=cntA[X], top3=pred[X]) for X in TARGET if X not in KNOWN})
res["P1"] = dict(holds=res["p_cons"] < 0.01); res["P2"] = dict(holds=res["p_exact"] < 0.01)
json.dump(res, open(ROOT + "/data/z260_result.json", "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in res.items() if k not in ("known_rows", "other_signs")})
for X, v in res["other_signs"].items(): print(X, v)
