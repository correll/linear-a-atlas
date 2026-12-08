"""Split-half check of 'Prefix signs stand out in Linear A as much as suffix signs': in each random half of the
documents (10 splits), suffix-pair excess over prefix-pair excess (both against position-shuffled vocabularies,
100 shuffles). Greek: suffix excess / prefix excess = 1.5 (Knossos) to 2.2 (Pylos)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, io, contextlib, re, random, collections
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
with contextlib.redirect_stdout(io.StringIO()):
    import affix_inventory as A
import aegean, numpy as np
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
G = collections.defaultdict(list)
for d in aegean.load("lineara"): G[base(d.id)].append(d)
def vocab(ds):
    V = set()
    for d in ds:
        for w in d.words:
            raw = list(w.signs or w.text.split('-'))
            if any(ch in w.text + ''.join(raw) for ch in '[]?⸤⸥'): continue
            s = tuple(x.upper() for x in raw)
            if len(s) >= 2 and all(s) and not any('*' in x or '+' in x or not x.isalpha() and not x[-1] in '₂₃' for x in s): V.add(s)
    return V
def balance(V):
    op, os_ = A.counts(V); ep = es = 0
    for _ in range(100):
        p, s = A.counts(A.pseudo(V)); ep += sum(p.values()); es += sum(s.values())
    ep /= 100; es /= 100
    return (sum(os_.values()) / es) / (sum(op.values()) / ep)
keys = sorted(G); vals = []
for rep in range(10):
    r = random.Random(rep); k = keys[:]; r.shuffle(k)
    for h in (k[:len(k) // 2], k[len(k) // 2:]):
        vals.append(balance(vocab([d for kk in h for d in G[kk]])))
print(np.round(vals, 2))
below = sum(v < 1.5 for v in vals)
record("affixinventory", "split-half check", "holds" if below >= 16 else "weakens",
       f"suffix excess divided by prefix excess in 20 random halves: median {np.median(vals):.2f} (range {min(vals):.2f}–{max(vals):.2f}); below Knossos's 1.5 in {below} of 20 halves", "analysis/robust/rb_affix_splithalf.py")
