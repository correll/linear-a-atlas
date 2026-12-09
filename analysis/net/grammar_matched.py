"""The other grammar measures with the matched design: Linear B drawn (whole documents) to Linear A's vocabulary size.
  ending entropy   entropy of the last sign minus mean entropy of middle signs (words of 3+ signs), bits
  e/o last:first   share of e/o syllables in the last vs the first syllable (words of 3+ signs)
  position rho     Spearman correlation of word-initial (and word-final) rates of shared signs between two corpora:
                   Linear A vs a Knossos sample, against Pylos sample vs Knossos sample (same language) at the same size
Writes data/grammar_matched.json."""
import os, json, math, random, collections
import numpy as np
from scipy.stats import spearmanr
ROOT = os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import aegean
rng = random.Random(31); ND = int(os.environ.get("DRAWS", 200))
def wt(d):
    out = set()
    for t in d.tokens:
        if t.kind.value != "word" or any(c in t.text for c in "[]?⸤⸥⌞⌟̣*"): continue
        s = tuple(x.upper().replace("₂", "2").replace("₃", "3") for x in t.text.split("-"))
        if len(s) >= 2 and all(x.isalnum() for x in s): out.add(s)
    return out
def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values()) if n else 0
def ending_entropy(V):
    W = [w for w in sorted(V) if len(w) >= 3]
    last = collections.Counter(w[-1] for w in W); mid = collections.Counter(x for w in W for x in w[1:-1])
    return H(last) - H(mid)
def vowel(x): return x[-1] if x[-1] in "AEIOU" else (x[-2] if len(x) > 1 and x[-2] in "AEIOU" else None)
def eo_ratio(V):
    W = [w for w in V if len(w) >= 3]
    f = np.mean([vowel(w[0]) in ("E", "O") for w in W]); l = np.mean([vowel(w[-1]) in ("E", "O") for w in W])
    return l / f if f else float("nan")
def rates(V):
    """positional propensity, as in the original sign-position test: of a sign's occurrences in word types, the share
    that are word-initial (word-final); signs seen 5+ times"""
    occ = collections.Counter(x for w in V for x in w); ini = collections.Counter(w[0] for w in V); fin = collections.Counter(w[-1] for w in V)
    return {s: ini[s] / occ[s] for s in occ if occ[s] >= 5}, {s: fin[s] / occ[s] for s in occ if occ[s] >= 5}
FREQ = None
def rho(V1, V2, which):
    a, b = rates(V1)[which], rates(V2)[which]; S = sorted(set(a) & set(b))
    if FREQ is not None: S = [x for x in S if x in FREQ]
    return spearmanr([a[s] for s in S], [b[s] for s in S])[0] if len(S) > 5 else float("nan")
LA = set().union(*[wt(d) for d in aegean.load("lineara")]); target = len(LA)
KN = [d for d in aegean.load("damos") if d.id.startswith("KN")]; PY = [d for d in aegean.load("damos") if d.id.startswith("PY")]
def draw(D, k):
    D = D[:]; rng.shuffle(D); V = set()
    for d in D:
        V |= wt(d)
        if len(V) >= k: break
    return V
res = {"Linear A": dict(vocab=target, ending_entropy=round(ending_entropy(LA), 3), eo_last_first=round(eo_ratio(LA), 2))}
E, R, RI, RF, LI, LF = [], [], [], [], [], []
for _ in range(ND):
    K = draw(KN, target); P = draw(PY, target)
    E.append(ending_entropy(K)); R.append(eo_ratio(K)); RI.append(rho(P, K, 0)); RF.append(rho(P, K, 1)); LI.append(rho(LA, K, 0)); LF.append(rho(LA, K, 1))
def summ(v): v = np.array([x for x in v if x == x]); return dict(mean=round(float(v.mean()), 3), p5=round(float(np.percentile(v, 5)), 3), p95=round(float(np.percentile(v, 95)), 3))
res["Linear B (Knossos) matched"] = dict(draws=ND, ending_entropy=dict(summ(E), share_at_or_above_linear_a=round(float(np.mean(np.array(E) >= res["Linear A"]["ending_entropy"])), 4)),
                                         eo_last_first=dict(summ(R), share_at_or_above_linear_a=round(float(np.mean(np.array(R) >= res["Linear A"]["eo_last_first"])), 4)))
# same correlations on frequent shared signs only (in 10+ Linear A word types), as in the original sign-position test
FREQ = {x for x, n in collections.Counter(x for w in LA for x in set(w)).items() if n >= 10}
FI, FF, PI_, PF_ = [], [], [], []
for _ in range(ND):
    K = draw(KN, target); P = draw(PY, target); FI.append(rho(LA, K, 0)); FF.append(rho(LA, K, 1)); PI_.append(rho(P, K, 0)); PF_.append(rho(P, K, 1))
res["position rho, frequent signs"] = dict(signs=len(FREQ), initial=dict(linear_a_vs_knossos=summ(FI), pylos_vs_knossos=summ(PI_)), final=dict(linear_a_vs_knossos=summ(FF), pylos_vs_knossos=summ(PF_)))
# against the whole Knossos archive (the original test): Linear A vs a Pylos sample of Linear A's size
KF = set().union(*[wt(d) for d in KN]); FREQ = {x for x, n in collections.Counter(x for w in LA for x in set(w)).items() if n >= 10}
PW0 = [rho(draw(PY, target), KF, 0) for _ in range(ND)]; rng.seed(77); PW1 = [rho(draw(PY, target), KF, 1) for _ in range(ND)]
res["position rho vs whole Knossos, frequent signs"] = dict(initial=dict(linear_a=round(float(rho(LA, KF, 0)), 3), pylos_sample=summ(PW0)), final=dict(linear_a=round(float(rho(LA, KF, 1)), 3), pylos_sample=summ(PW1)))
FREQ = None
res["position rho"] = dict(initial=dict(linear_a_vs_knossos=summ(LI), pylos_vs_knossos=summ(RI)), final=dict(linear_a_vs_knossos=summ(LF), pylos_vs_knossos=summ(RF)),
                           final_share_linear_a_at_or_above_same_language=round(float(np.mean(np.array(LF)[:, None] >= np.array(RF)[None, :])), 4))
print(json.dumps(res, indent=0))
json.dump(res, open(ROOT + "/data/grammar_matched.json", "w"), indent=1)
