"""Split-half replication of the D~R alternation (finding 'alternations'): documents split at random into halves
20 times (faces together); in each half count D~R pairs against consonant relabelling (100 draws)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, re, random, collections
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import numpy as np, aegean
src = open(ROOT + "/analysis/alternations.py").read().split("out = {}")[0]
exec(src)
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
G = collections.defaultdict(list)
for d in aegean.load("lineara"): G[base(d.id)].append(d)
keys = sorted(G); both = 0; ratios = []
for rep in range(20):
    r2 = random.Random(rep); k = keys[:]; r2.shuffle(k); ok = []
    for h in (k[:len(k) // 2], k[len(k) // 2:]):
        W = words([d for kk in h for d in G[kk]]); cons = sorted({c for w in W for c, _ in w})
        o = alternations(W).get(("D", "R"), 0)
        e = np.mean([alternations(relabel(W, cons)).get(("D", "R"), 0) for _ in range(100)])
        ok.append(o > e); ratios.append(o / max(e, 0.05))
    both += all(ok)
print(both, np.round(ratios, 1))
record("alternations", "split-half replication", "holds" if both >= 16 else "weakens",
       f"D~R pairs exceed relabelled consonants in both random halves {both} times of 20 (ratio per half median {np.median(ratios):.1f}×, range {min(ratios):.1f}–{max(ratios):.1f}×)", "analysis/robust/rb_dr_splithalf.py")
