"""Plan P26 V1 (drafted 08:48Z): how many more Haghia-Triada-layout list documents would the U9 count check need? Effect
sizes come from Linear B (no Linear A fitting): head-count lists (U8): persons counted 1 in 26 of 26, other entries 14 of
100; amount lists (U10): persons 0 of 42, others 57 of 163. Scenario A 'cribs are persons; lists are a mix of both types
in proportion q' (q = share head-count lists, from 0.2 to 0.8): crib P(1) = q, others P(1) = q*0.14 + (1-q)*0.35.
Scenario B 'cribs are a 50/50 mix of persons and terms': half the cribs follow the 'other' rate. Power of a one-sided
Fisher test (alpha 0.05), crib entries n and other entries 12.9 n (the present ratio, 29 vs 373), 2,000 simulations
per n; the n reaching 80% power for A vs no difference, and for A vs B; converted to documents at the present rate of
0.345 crib entries per list document (29 in 84). Writes data/v1_power_lists.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random
from scipy.stats import fisher_exact
rng = random.Random(26)
def power(pc, po, n, sims=int(_os.environ.get("SIMS", 600))):
    m = round(12.9 * n); hit = 0
    for _ in range(sims):
        a = sum(rng.random() < pc for _ in range(n)); b = sum(rng.random() < po for _ in range(m))
        hit += fisher_exact([[a, n - a], [b, m - b]], alternative="greater").pvalue < 0.05
    return hit / sims
out = {"per_q": {}}
for q in (0.2, 0.5, 0.8):
    po = q * 0.14 + (1 - q) * 0.35; pA = q; pB = 0.5 * q + 0.5 * po
    res = {}
    for label, pc in (("A_vs_none", pA), ("B_vs_none", pB)):
        n_need = None
        for n in (10, 20, 30, 50, 75, 100, 150, 200, 300):
            pw = power(pc, po, n)
            if pw >= 0.8: n_need = n; break
        res[label] = dict(crib_p1=round(pc, 3), other_p1=round(po, 3), crib_entries_for_80pct=n_need,
                          list_documents_for_80pct=round(n_need / 0.345) if n_need else None)
    out["per_q"][str(q)] = res; print(q, res, flush=True)
out["present"] = dict(crib_entries=29, list_documents=84, observed_crib_p1=0.345, observed_other_p1=0.332)
json.dump(out, open(ROOT + "/data/v1_power_lists.json", "w"), indent=1)
