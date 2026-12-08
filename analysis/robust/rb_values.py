"""Robustness of 'Linear B sound values work on Linear A' and 'Knossos Linear B kept Minoan names':
(a) shuffle sign values only among signs of similar frequency (stricter null), (b) words of 4+ signs only."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, collections, random
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import numpy as np, aegean
rng = random.Random(11)
LAall = set()
for d in aegean.load("lineara"):
    for w in d.words:
        if len(w.signs) >= 3 and not any(s.startswith("*") or "+" in s for s in w.signs): LAall.add(tuple(w.signs))
LB = set(); KN = set()
for d in aegean.load("damos"):
    for w in d.words:
        LB.add(w.text.upper())
        if d.id.startswith("KN"): KN.add(w.text.upper())
freq = collections.Counter(s for w in LAall for s in w)
syll = sorted(freq, key=lambda s: -freq[s])
bins = [syll[i:i + 6] for i in range(0, len(syll), 6)]
def count(LA, m, V): return sum('-'.join(m[s] for s in w) in V for w in LA)
def strat():
    m = {}
    for b in bins:
        p = b[:]; rng.shuffle(p); m.update(zip(b, p))
    return m
for minlen in (3, 4):
    LA = {w for w in LAall if len(w) >= minlen}
    ident = {s: s for s in syll}
    for label, V, fid in (("any Linear B", LB, "values"), ("Knossos", KN, "knossosnames")):
        obs = count(LA, ident, V)
        null = np.array([count(LA, strat(), V) for _ in range(10000)])
        p = (int((null >= obs).sum()) + 1) / 10001
        print(minlen, label, obs, round(null.mean(), 2), null.max(), p)
        if minlen == 3:
            record(fid, "frequency-matched shuffle", "holds" if p < 0.01 else "weakens",
                   f"values shuffled only among signs of similar frequency (bins of 6): {obs} Linear A words of 3+ signs in {label} against {null.mean():.2f} on average, {null.max()} at most (p {p:.4f})", "analysis/robust/rb_values.py")
        else:
            record(fid, "4+ signs only", "holds" if p < 0.05 else "weakens",
                   f"words of 4+ signs: {obs} in {label} against {null.mean():.2f} with frequency-matched shuffles (p {p:.4f})", "analysis/robust/rb_values.py")
