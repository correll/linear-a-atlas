"""D~R alternation with 3,000 consonant relabellings (the finding used 300)."""
import sys
sys.path.insert(0, "/home/claude/linear-a-atlas/analysis/robust")
from record import record
import numpy as np, aegean
exec(open("/home/claude/linear-a-atlas/analysis/alternations.py").read().split("out = {}")[0])
W = words(aegean.load("lineara")); cons = sorted({c for w in W for c, _ in w})
o = alternations(W).get(("D", "R"), 0)
null = np.array([alternations(relabel(W, cons)).get(("D", "R"), 0) for _ in range(3000)])
p = (int((null >= o).sum()) + 1) / 3001
print(o, null.mean(), np.percentile(null, [50, 95, 99]), null.max(), p)
record("alternations", "more relabellings", "holds" if p < 0.01 else "weakens",
       f"with 3,000 random relabellings of the consonants: D~R {o} pairs against {null.mean():.1f} on average (95th percentile {np.percentile(null,95):.0f}, maximum {null.max()}), p {p:.4f}", "analysis/robust/rb_dr_moreperms.py")
