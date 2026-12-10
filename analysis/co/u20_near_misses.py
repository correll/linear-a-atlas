"""Plan P25 U20 (pre-registered 08:24Z): near misses among KU-RO / PO-TO-KU-RO totals that do not balance (arith.run cases).
For each non-balancing case, the closest suffix-run sum (2+ entries); near miss = |closest - total| < 1 (and > 0).
Null: totals shuffled among all cases (10,000), counting near misses among the shuffled cases that do not balance.
Passes if near misses exceed the null with p < 0.05. Writes data/u20_near_misses.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, sys
from fractions import Fraction as Fr
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import arith
from corpus_corrections import load_lineara
cases, _, _ = arith.run(list(load_lineara()), trials=1)
def near(total, prev):
    if arith.suffix_match(total, prev): return False
    s = Fr(0); best = None
    for n, v in enumerate(reversed(prev), 1):
        s += v
        if n >= 2:
            d = abs(s - total); best = d if best is None or d < best else best
    return best is not None and 0 < best < 1
obs_cases = [c for c in cases if near(c["total"], c["prev"])]; obs = len(obs_cases)
rng = random.Random(20); tots = [c["total"] for c in cases]; ge = 0; nl = []
for _ in range(10000):
    sh = tots[:]; rng.shuffle(sh); v = sum(near(t, c["prev"]) for c, t in zip(cases, sh)); nl.append(v); ge += v >= obs
out = dict(totals=len(cases), balancing=sum(1 for c in cases if c["match"]), near_misses=obs, null_mean=round(sum(nl) / len(nl), 2), p=round((ge + 1) / 10001, 4),
           near_miss_docs=[(c["doc"], str(c["total"])) for c in obs_cases])
out["passes"] = out["p"] < 0.05; print(out); json.dump(out, open(ROOT + "/data/u20_near_misses.json", "w"), indent=1)
