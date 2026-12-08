"""Split-half replication, second set (same design as rb_splithalf.py):
- vowelagree: same-vowel neighbours / shuffled-within-word < 1.1 (Greek 1.2–1.3)
- signpos: Spearman correlation of word-initial rates with Knossos > 0.4
- phonotactics: sign distribution closer to Knossos than to Pylos (equal-size samples)
- votiveinitials: offering-text word types start with I-/JA-/U- more often than administrative ones"""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, random, re, collections, math
sys.path.insert(0, ROOT + "/analysis/robust"); sys.path.insert(0, ROOT + "/analysis")
from record import record
from support import support
import numpy as np, aegean
from scipy.stats import spearmanr
exec(open(ROOT + "/analysis/robust/rb_splithalf.py").read().split("res = collections.defaultdict(list)")[0].split('"""', 2)[2])
KNV = set(); PYV = set()
for d in aegean.load("damos"):
    for w in d.words:
        s = tuple(x.upper() for x in (w.signs or w.text.split('-')))
        if len(s) >= 2 and all(SY.match(x) for x in s):
            (KNV if d.id.startswith("KN") else PYV if d.id.startswith("PY") else set()).add(s)
def agree(V, rng):
    W = [w for w in V if len(w) >= 2]
    def a(W):
        x = n = 0
        for w in W:
            for p, q in zip(w, w[1:]): n += 1; x += vow(p) == vow(q)
        return x / n
    o = a(W); null = np.mean([a([tuple(rng.sample(list(w), len(w))) for w in W]) for _ in range(30)])
    return o / null
def initrates(V):
    c = collections.Counter(); t = collections.Counter()
    for w in V:
        for i, s in enumerate(w): t[s] += 1; c[s] += i == 0
    return {s: c[s] / t[s] for s in t if t[s] >= 5}
KI = initrates(KNV)
def signpos(V):
    A = initrates(V); S = [s for s in A if s in KI]
    return spearmanr([A[s] for s in S], [KI[s] for s in S]).correlation
def js(a, b):
    k = set(a) | set(b); A = sum(a.values()); B = sum(b.values()); d = 0
    for x in k:
        p = a.get(x, 0) / A; q = b.get(x, 0) / B; m = (p + q) / 2
        if p: d += 0.5 * p * math.log2(p / m)
        if q: d += 0.5 * q * math.log2(q / m)
    return math.sqrt(d)
def phono(V, rng):
    V = sorted(V); n = len(V); K = sorted(KNV); P = sorted(PYV); w = 0
    for _ in range(20):
        a = collections.Counter(s for x in V for s in x)
        w += js(a, collections.Counter(s for x in rng.sample(K, n) for s in x)) < js(a, collections.Counter(s for x in rng.sample(P, n) for s in x))
    return w / 20
def votive(ds):
    vt, ad = set(), set()
    for d in ds:
        sup = support(d)
        for w in d.words:
            s = tuple(w.text.split("-"))
            if len(s) < 2: continue
            (vt if sup in ("Stone vessel", "Metal object", "Stone object") else ad if sup in ("Tablet", "Lames (short thin tablet)") else set()).add(s)
    if not vt or not ad: return None
    h = lambda S: sum(w[0] in ("I", "JA", "U") for w in S) / len(S)
    return h(vt), h(ad)
res = collections.defaultdict(list)
for rep in range(20):
    rng = random.Random(100 + rep); k = keys[:]; rng.shuffle(k)
    for h in (k[:len(k) // 2], k[len(k) // 2:]):
        ds = [d for kk in h for d in groups[kk]]; V = vocab(ds)
        res["vowelagree"].append(agree(V, rng) < 1.1)
        res["signpos"].append(signpos(V) > 0.4)
        res["phonotactics"].append(phono(V, rng) > 0.8)
        v = votive(ds); res["votiveinitials"].append(v is not None and v[0] > v[1])
for fid, L in res.items():
    both = sum(L[i] and L[i + 1] for i in range(0, len(L), 2)); print(fid, both)
    record(fid, "split-half replication", "holds" if both >= 16 else "weakens",
           f"documents split at random into two halves 20 times (tablet faces kept together): the effect points the same way in both halves {both} times of 20 (direction, not significance, in each half)", "analysis/robust/rb_splithalf2.py")
