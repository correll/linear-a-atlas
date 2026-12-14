"""Z278 (data/z278_key.json): implication tests between formula roles under a fixed-margin null."""
import os, json, random
import numpy as np
ROOT = os.environ["ATLAS_ROOT"]
src = open(ROOT + "/analysis/co/z235.py").read(); src = src[:src.index("# P1: within each formula")] if "# P1: within each formula" in src else src[:src.index("def inversions")]
g = {"__name__": "p"}; exec(compile(src, "z235p", "exec"), g)
by, role, FORM = g["by"], g["role"], g["FORM"]
ROLES = [0, 2, 3, 4, 5]; NAME = {0: "opener", 2: "SA-SA-RA-ME", 3: "U-NA-KA-NA-SI", 4: "I-PI-NA-MA", 5: "SI-RU-TE"}
docs = sorted(d for d in FORM if any(role(o["w"]) in ROLES for o in by[d]))
M = np.array([[int(any(role(o["w"]) == r for o in by[d])) for r in ROLES] for d in docs])
def viol(M): return {(a, b): int(((M[:, i] == 1) & (M[:, j] == 0)).sum()) for i, a in enumerate(ROLES) for j, b in enumerate(ROLES) if a != b}
obs = viol(M); rng = random.Random(278); X = M.copy(); n, k = X.shape; cnt = {p: 0 for p in obs}; mean = {p: 0.0 for p in obs}; N = 10000
def swaps(X, m):
    for _ in range(m):
        r1, r2 = rng.sample(range(n), 2); c1, c2 = rng.sample(range(k), 2)
        if X[r1, c1] == X[r2, c2] and X[r1, c2] == X[r2, c1] and X[r1, c1] != X[r1, c2]:
            X[r1, c1], X[r1, c2], X[r2, c1], X[r2, c2] = X[r1, c2], X[r1, c1], X[r2, c2], X[r2, c1]
swaps(X, 20000)
for _ in range(N):
    swaps(X, 2000); v = viol(X)
    for p in obs: cnt[p] += v[p] <= obs[p]; mean[p] += v[p] / N
res = dict(texts=len(docs), per_role={NAME[r]: int(M[:, i].sum()) for i, r in enumerate(ROLES)}, matrix={d: "".join(map(str, row)) for d, row in zip(docs, M.tolist())},
           pairs={f"{NAME[a]} needs {NAME[b]}": dict(violations=obs[(a, b)], null_mean=round(mean[(a, b)], 2), p=round((cnt[(a, b)] + 1) / (N + 1), 4)) for (a, b) in obs})
res["P1"] = dict(holds=res["pairs"]["U-NA-KA-NA-SI needs SA-SA-RA-ME"]["p"] < 0.05); res["P2"] = dict(holds=res["pairs"]["SI-RU-TE needs I-PI-NA-MA"]["p"] < 0.05)
json.dump(res, open(ROOT + "/data/z278_result.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(res, indent=1, ensure_ascii=False))
