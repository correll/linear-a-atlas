"""Power for 'look-alikes of later Cretan place names are not found near those places' (31 of 164 within 25 km,
27.5 expected): how many of the 164 look-alikes would have to be genuine place names, found near their places at
rate q, for the test to reach p < 0.05 with 80% power? Binomial model with the random-word rate (27.5 / 164)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import numpy as np, sys
from scipy.stats import binom
sys.path.insert(0, ROOT + "/analysis/robust"); from record import record
rng = np.random.default_rng(1); n = 164; p0 = 27.5 / n; crit = binom.ppf(0.95, n, p0) + 1; need = {}
for q in (0.5, 0.7, 0.9):
    need[q] = None
    for k in range(1, 100):
        if ((rng.binomial(n - k, p0, 20000) + rng.binomial(k, q, 20000)) >= crit).mean() >= 0.8: need[q] = k; break
print(need)
record("placenamesgeo", "power", "weakens",
       "the test needs about " + ", ".join(f"{k} genuine pairs if {int(q * 100)}% of them lie within 25 km" for q, k in need.items() if k) +
       " (of 164 look-alikes) to reach p < 0.05 with 80% power; so it rules out many genuine look-alikes, not a few", "analysis/robust/rb_placenames_power.py")
