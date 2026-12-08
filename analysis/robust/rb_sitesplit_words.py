"""Site split for word-structure findings: Haghia Triada documents against all other Linear A documents.
- endingspread: entropy of last sign minus middle signs (word types, 3+ signs), equal-size samples
- vowelagree: share of adjacent signs within a word with the same vowel, against signs shuffled within words
Linear B Knossos and Pylos at the same sample size for comparison."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, random, collections, math, re
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import numpy as np, aegean
def words(c, keep):
    W = []
    for d in aegean.load(c):
        if not keep(d): continue
        for w in d.words:
            s = [x.upper().strip('[]?') for x in (w.signs or w.text.split('-'))]
            if len(s) >= 3 and all(s) and all(re.match(r'^[A-Z]+[₂₃]?$', x) for x in s): W.append(tuple(s))
    return sorted(set(W))
def H(c):
    n = sum(c.values()); return -sum(v / n * math.log2(v / n) for v in c.values())
def spread(T): return H(collections.Counter(w[-1] for w in T)) - H(collections.Counter(x for w in T for x in w[1:-1]))
def vow(s): s = s.rstrip('₂₃'); return s[-1] if s[-1] in 'AEIOU' else None
def agree(T):
    a = n = 0
    for w in T:
        for x, y in zip(w, w[1:]):
            if vow(x) and vow(y): n += 1; a += vow(x) == vow(y)
    return a / n
def agree_ratio(T, rng):
    obs = agree(T); null = []
    for _ in range(100):
        S = [tuple(rng.sample(list(w), len(w))) for w in T]; null.append(agree(S))
    return obs / np.mean(null)
C = {"Haghia Triada": words("lineara", lambda d: d.meta.site == "Haghia Triada"),
     "other Linear A sites": words("lineara", lambda d: d.meta.site != "Haghia Triada"),
     "Knossos": words("damos", lambda d: d.id.startswith("KN")), "Pylos": words("damos", lambda d: d.id.startswith("PY"))}
n = min(len(C["Haghia Triada"]), len(C["other Linear A sites"])); print({k: len(v) for k, v in C.items()}, n)
res = {}
for k, T in C.items():
    rs = [spread(random.Random(i).sample(T, n)) for i in range(30)]
    ra = [agree_ratio(random.Random(i).sample(T, n), random.Random(100 + i)) for i in range(10)]
    res[k] = (np.mean(rs), np.std(rs), np.mean(ra)); print(k, [round(float(x), 3) for x in res[k]])
h, o, kn, py = (res[k] for k in C)
record("endingspread", "site split", "holds" if h[0] > kn[0] + 0.4 and o[0] > kn[0] + 0.4 else "weakens",
       f"last − middle entropy in {n}-word samples: Haghia Triada {h[0]:+.2f}, other sites {o[0]:+.2f}, against Knossos {kn[0]:+.2f} and Pylos {py[0]:+.2f} at the same size", "analysis/robust/rb_sitesplit_words.py")
record("vowelagree", "site split", "holds" if h[2] < 1.1 and o[2] < 1.1 else "weakens",
       f"same-vowel neighbours against shuffled words: Haghia Triada {h[2]:.2f}×, other sites {o[2]:.2f}×, Knossos {kn[2]:.2f}×, Pylos {py[2]:.2f}× ({n}-word samples)", "analysis/robust/rb_sitesplit_words.py")
