"""Power check for 'Kober-style sound alternations are not convincing': the same minimal-pair test on Linear B
(known values) at Linear A's vocabulary size. Pairs of same-length words that differ in one sign; score = pairs
whose two differing signs share a consonant / share a vowel; null = values permuted among signs of similar
frequency (bins of 6)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, io, contextlib, random, collections, re
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
with contextlib.redirect_stdout(io.StringIO()):
    from prefix_lb import vocab
import numpy as np
rng = random.Random(9)
def cv(s):
    s = s.rstrip("₂₃"); m = re.match(r"^([A-Z]*?)([AEIOU])$", s); return (m.group(1) or "Ø", m.group(2)) if m else None
def pairs(V):
    P = []; by = collections.defaultdict(list)
    for w in V:
        for i in range(len(w)): by[(len(w), i, w[:i] + w[i + 1:])].append(w[i])
    for k, L in by.items():
        L = sorted(set(L))
        for a in range(len(L)):
            for b in range(a + 1, len(L)): P.append((L[a], L[b]))
    return P
def run(V, n=2000):
    V = {w for w in V if all(cv(s) for s in w)}
    P = pairs(V); signs = sorted({s for w in V for s in w})
    freq = collections.Counter(s for w in V for s in w)
    order = sorted(signs, key=lambda s: -freq[s]); bins = [order[i:i + 6] for i in range(0, len(order), 6)]
    val = {s: cv(s) for s in signs}
    def score(m): return sum(m[a][0] == m[b][0] for a, b in P), sum(m[a][1] == m[b][1] for a, b in P)
    c0, v0 = score(val); cs, vs = [], []
    for _ in range(n):
        m = {}
        for b in bins:
            vv = [val[s] for s in b]; rng.shuffle(vv); m.update(zip(b, vv))
        x, y = score(m); cs.append(x); vs.append(y)
    pc = (sum(x >= c0 for x in cs) + 1) / (n + 1); pv = (sum(y >= v0 for y in vs) + 1) / (n + 1)
    return dict(pairs=len(P), cons=c0, cons_null=round(float(np.mean(cs)), 1), p_c=round(pc, 4), vow=v0, vow_null=round(float(np.mean(vs)), 1), p_v=round(pv, 4))
A = run(vocab("lineara")); print("LA", A)
KNV = sorted(vocab("damos", "KN")); rs = []
for i in range(3):
    S = set(random.Random(i).sample(KNV, len(vocab("lineara")))); rs.append(run(S, 1000)); print("KN sample", rs[-1])
record("kober", "Linear B positive control", "holds" if all(r["p_v"] < 0.01 or r["p_c"] < 0.01 for r in rs) else "weakens",
       f"the same test on Knossos word lists of Linear A's size: shared vowel {', '.join(str(r['vow'])+' vs '+str(r['vow_null']) for r in rs)} (p {', '.join(str(r['p_v']) for r in rs)}); shared consonant p {', '.join(str(r['p_c']) for r in rs)}. Linear A: vowel {A['vow']} vs {A['vow_null']} (p {A['p_v']}), consonant {A['cons']} vs {A['cons_null']} (p {A['p_c']}). The test can detect a known system, so its weak Linear A result is informative", "analysis/robust/rb_kober.py")
