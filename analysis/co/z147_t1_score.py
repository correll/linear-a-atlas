"""Z147 T1 scoring (pre-registered statistic): for each held-out unit, the share of its bound recurring words whose
CP-SAT optimum (fit with the unit held out) lies in the satisfying set; null = 1,000 random equal-size sets of recurring
words from the same fit (word-list units keep their per-word sets, assigned in order to the drawn words); one-sided
p = (1 + #null >= observed) / 1001; recovered if p < 0.05. PASS if half or more testable secure units are recovered."""
import sys, json, numpy as np
D = json.load(open(sys.argv[1])); MAPDIR = sys.argv[2]; rng = np.random.default_rng(147)
res = {}
for V in (sys.argv[4].split(",") if len(sys.argv) > 4 else ["main", "geo_off", "m2"]):
    rows = []
    for u in D["units"]:
        name = u["unit"].split()[0]; R = json.load(open(f"{MAPDIR}/{V}_{name}.json"))["readings"]; Wall = sorted(R)
        if not u["testable"]: rows.append(dict(unit=u["unit"], grade=u["grade"], testable=False)); continue
        ws = u["scored"]; sets = [u["bound"][w] for w in ws]
        obs = np.mean([R[w] in s for w, s in zip(ws, sets)])
        null = np.array([np.mean([R[x] in s for x, s in zip(rng.choice(Wall, len(ws), replace=False), sets)]) for _ in range(1000)])
        pv = (1 + (null >= obs).sum()) / 1001
        rows.append(dict(unit=u["unit"], grade=u["grade"], testable=True, n=len(ws), observed=round(float(obs), 3),
                         null_mean=round(float(null.mean()), 3), p_value=round(float(pv), 4), recovered=bool(pv < 0.05),
                         readings={w: R[w] for w in ws[:12]}))
    sec = [r for r in rows if r["testable"] and r["grade"].startswith("secure")]
    res[V] = dict(units=rows, secure_testable=len(sec), secure_recovered=sum(r["recovered"] for r in sec),
                  verdict="PASS" if sum(r["recovered"] for r in sec) * 2 >= len(sec) else "FAIL")
json.dump(res, open(sys.argv[3], "w"), indent=1, ensure_ascii=False)
for V, r in res.items():
    print(V, r["verdict"], f'{r["secure_recovered"]}/{r["secure_testable"]}')
    for x in r["units"]:
        if x["testable"]: print("  ", x["unit"][:28].ljust(28), x["grade"][:6], x["n"], x["observed"], x["null_mean"], x["p_value"], "REC" if x["recovered"] else "", list(x["readings"].items())[:3] if x["n"] <= 3 else "")
        else: print("  ", x["unit"], "untestable")
