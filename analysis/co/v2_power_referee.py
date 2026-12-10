"""Plan P26 V2 (drafted 08:48Z): power of the only referee that passes on Linear B at both sites (R13: a word recurring
with varying numbers is rarely a person). Linear B rates among classed words: P(varies | person) and P(varies | non-person)
per site (data/lengthfree_cues_lb.json tables). For a Linear A split that is as accurate as the Linear B anchor model
(balanced accuracy acc = 0.75 or 0.90, applied symmetrically) and a true non-person share PI (default 0.3; first draft
fixed the PREDICTED share at 30% instead, which made acc 0.75 nonsensical), the
expected 'varies' rates in the two predicted groups; power of a one-sided Fisher test (alpha 0.05) by number of words
N (2,000 simulations); compared with Linear A's present 765. V4: VP=0.42 sets the persons' 'varies' rate to
the Pylos amount-list rate (U14), writing data/v4_power_amountlist.json. Writes data/v2_power_referee.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random
from scipy.stats import fisher_exact
L = json.load(open(ROOT + "/data/lengthfree_cues_lb.json"))["sites"]
def rates(site):
    t = L[site]["cues"]["qspread"]["table"]; P = sum(t[k].get("person", 0) for k in t); N = sum(sum(v for c, v in t[k].items() if c != "person") for k in t)
    return t["varies"].get("person", 0) / P, sum(v for c, v in t["varies"].items() if c != "person") / N
PI = float(_os.environ.get("PI", 0.3)); rng = random.Random(2); SIMS = int(_os.environ.get("SIMS", 600)); out = {}
for site in ("KN", "PY"):
    vp, vn = rates(site)
    if _os.environ.get("VP"): vp = float(_os.environ["VP"])   # V4: persons' 'varies' rate set to the Pylos amount-list rate (0.42)
    out[site] = {"p_varies_person": round(vp, 3), "p_varies_nonperson": round(vn, 3)}
    for acc in (0.75, 0.90):
        # true non-person share PI (default 0.3, Linear A's unknown); symmetric accuracy acc; predicted non-person share q
        pi = PI; q = pi * acc + (1 - pi) * (1 - acc)
        a = pi * acc / q; b = pi * (1 - acc) / (1 - q)   # share truly non-person among predicted non-persons / predicted persons
        r_np = a * vn + (1 - a) * vp; r_p = b * vn + (1 - b) * vp
        res = {"pred_nonperson_share": round(q, 3), "pred_nonperson_varies": round(r_np, 3), "pred_person_varies": round(r_p, 3)}
        for n in (200, 400, 765, 1500, 3000):
            k = round(q * n); m = n - k; hit = 0
            for _ in range(SIMS):
                x = sum(rng.random() < r_np for _ in range(k)); y = sum(rng.random() < r_p for _ in range(m))
                hit += fisher_exact([[x, k - x], [y, m - y]], alternative="greater").pvalue < 0.05
            res["power_N%d" % n] = round(float(hit) / SIMS, 3)
        out[site]["acc_%.2f" % acc] = res; print(site, acc, res, flush=True)
out["linear_a_observed"] = "U4: varies 16 of 229 predicted non-persons (7.0%) vs 47 of 536 persons (8.8%)"
json.dump(out, open(ROOT + "/data/" + ("v4_power_amountlist" if _os.environ.get("VP") else "v2_power_referee") + ".json", "w"), indent=1)
