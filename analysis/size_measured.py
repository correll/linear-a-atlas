"""Measured tablet size (SigLA): does it cluster by scribe, by site; does it track text length? Shuffle controls."""
import json, collections, random, re, numpy as np
random.seed(17)
O = [o for o in json.load(open("out/objects.json")) if o["object"] == "Tablet" and o["h_cm"]]
T = {}
for o in O:
    b = re.sub(r"[ab]$", "", o["id"])
    t = T.setdefault(b, {"id": b, "h": o["h_cm"], "w": o["w_cm"], "th": o["t_cm"], "scribe": o["scribe"], "site": o["site"], "n": 0})
    t["n"] += o["n_signs"]
rows = list(T.values()); print("tablets", len(rows), collections.Counter(r["site"] for r in rows).most_common(5))
def within(X, g):
    d = collections.defaultdict(list)
    for x, k in zip(X, g): d[k].append(x)
    return float(np.mean([np.var(v, axis=0).sum() for v in d.values() for _ in v]))
def test(rows, key, feat, label, scope, minc=3, n=10000):
    rr = [r for r in rows if r[key]]; c = collections.Counter(r[key] for r in rr); rr = [r for r in rr if c[r[key]] >= minc]
    X = np.array([feat(r) for r in rr]); g = [r[key] for r in rr]; obs = within(X, g); null = []
    for _ in range(n): gg = g[:]; random.shuffle(gg); null.append(within(X, gg))
    m = float(np.mean(null))
    return {"test": f"{label} by {key}", "scope": scope, "n": len(rr), "groups": len(set(g)), "ratio": round(obs / m, 2), "p": round((1 + sum(v <= obs for v in null)) / (n + 1), 4)}
size = lambda r: np.array([np.log(r["h"]), np.log(r["w"])])
aspect = lambda r: np.array([np.log(r["h"] / r["w"])])
thick = lambda r: np.array([np.log(r["th"])])
res = []
for scope in ["all", "Haghia Triada", "Khania"]:
    sub = [r for r in rows if scope == "all" or r["site"] == scope]
    res.append(test(sub, "scribe", size, "size (height, width)", scope))
    res.append(test(sub, "scribe", aspect, "shape (height/width)", scope))
    res.append(test([r for r in sub if r["th"]], "scribe", thick, "thickness", scope))
res.append(test(rows, "site", size, "size (height, width)", "all"))
res.append(test([r for r in rows if r["th"]], "site", thick, "thickness", "all"))
for r in res: print(r)
A = np.array([r["h"] * r["w"] for r in rows if r["n"]]); S = np.array([r["n"] for r in rows if r["n"]])
print("corr log area ~ log signs", round(float(np.corrcoef(np.log(A), np.log(S))[0, 1]), 2), len(A))
json.dump(res, open("out/size_tests.json", "w"), indent=0)
