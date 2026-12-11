"""Z149 scoring (pre-registered): share of the L47-bound words whose optimum is a transaction concept vs 1,000 random sets."""
import sys, json, numpy as np
S, D, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
TX = {"received", "delivered", "allotted", "owed", "of which", "contributed", "total", "assessment", "balance"}
B = json.load(open(f"{S}/bound.json"))["bound"]; res = {}
for v in ("sig", "base"):
    R = json.load(open(f"{D}/{v}.json")); r = R["readings"]; W = sorted(r); rng = np.random.default_rng(149)
    obs = np.mean([r[w] in TX for w in B]); null = np.array([np.mean([r[x] in TX for x in rng.choice(W, len(B), replace=False)]) for _ in range(1000)])
    pv = (1 + (null >= obs).sum()) / 1001
    res[v] = dict(status=R["status"], n=len(B), observed=round(float(obs), 3), null_mean=round(float(null.mean()), 3), p_value=round(float(pv), 4),
                  passed=bool(pv < 0.05), readings={w: r[w] for w in B})
    print(v, R["status"], round(float(obs), 3), round(float(null.mean()), 3), round(float(pv), 4), {w: r[w] for w in B})
json.dump(res, open(OUT, "w"), indent=1, ensure_ascii=False)
