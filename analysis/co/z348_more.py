"""How much more material would settle the attributions of Haghia Triada hands by the test of co/z348.py? Projection, no test:
the estimates stay as they are, and their bootstrap errors shrink with the square root of the number of tablets and hands.
argv[1]: distances written by co/z348_dist.py. Writes data/z348_more.json."""
import os, sys, json
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]; s = open(ROOT + "/analysis/co/z348.py").read(); old = json.load(open(ROOT + "/data/z348_result.json")); N = 10000
exec(s[s.index("Z = np.load(sys.argv[1])"):s.index('out["drawings"]')]); assert abs(lo - old["drawings"]["ratio_95"][0]) < 1e-3 and abs(hi_ - old["drawings"]["ratio_95"][1]) < 1e-3
low = lambda m: np.percentile((dh + (B[:, 0] - dh) / m ** .5) / (df + (B[:, 1] - df) / m ** .5), 2.5); Ms = [round(1 + .1 * i, 1) for i in range(91)]; L = {m: float(low(m)) for m in Ms}
out = dict(note="projection at the present estimate; errors shrink with the square root of the material", tablets_with_hand_and_drawing=old["drawings"]["tablets_with_hand"], lower_end={str(m): round(L[m], 3) for m in (1.0, 1.5, 2.0, 3.0, 4.0)}, factor_needed={}, yardstick_exact_lower_end=round(float(np.percentile(B[:, 0] / df, 2.5)), 3))
for a_ in ("PY", "KN"): need = old["archives"][a_]["pair_excess_at_q_star"]; out["factor_needed"][a_] = next((m for m in Ms if L[m] > need), None)
out["drawn_tablets_without_hand"] = len(set(t[~att]) - set(t[att])); json.dump(out, open(ROOT + "/data/z348_more.json", "w"), indent=1); print(json.dumps(out))
