"""Stricter null for 'Goods were allotted in fixed proportions': re-pair the two commodities only among the entries
that carry both (so the marginal amounts of exactly these entries are kept), instead of drawing from every entry
of each commodity."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, math, random
import numpy as np
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
src = open(ROOT + "/analysis/ratios.py").read().split("# quantities by commodity")[0]
exec(src)
rng = random.Random(5); out = []
for key in (("GRA", "OLE"), ("NI", "VIN"), ("CYP", "NI"), ("*304", "OLE")):
    L = pairs.get(key) or pairs.get(key[::-1])
    if not L: continue
    xs = [x for _, x, _ in L]; ys = [y for _, _, y in L]
    sd = float(np.std([math.log(x / y) for x, y in zip(xs, ys)])); null = []
    for _ in range(5000):
        y2 = ys[:]; rng.shuffle(y2); null.append(float(np.std([math.log(x / y) for x, y in zip(xs, y2)])))
    p = (sum(v <= sd for v in null) + 1) / 5001
    out.append(f"{key[0]}:{key[1]} {len(L)} entries, spread {sd:.2f} vs {np.mean(null):.2f} re-paired (p {p:.4f})"); print(out[-1])
ps = [float(o.split("p ")[-1].rstrip(")")) for o in out]
record("rations", "re-paired within the same entries", "holds" if sum(p < 0.05 for p in ps) >= 2 else "weakens",
       "; ".join(out) + ". Keeping exactly these entries' amounts and only re-pairing them is the stricter null: big entries get big amounts of both goods anyway", "analysis/robust/rb_rations_repair.py")
