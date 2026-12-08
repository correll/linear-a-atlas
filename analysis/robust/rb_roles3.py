"""Robustness for roles3: a different classifier (5 nearest neighbours) and a split that drops the persons
labelled only through the Greek -o/-a adaptation (keeping those named in Linear B or the literature)."""
import json, random, collections, sys, re
import numpy as np
sys.argv = ["x"]
src = open("/home/claude/linear-a-atlas/analysis/roles3.py").read()
src = src[:src.index("acc = loo(Y)")]           # reuse features and labels
exec(src)
rng = random.Random(5)
def knn(Y, k=5):
    hit = 0
    for i in range(len(Y)):
        d = sorted((float(np.linalg.norm(M[i] - M[j])), Y[j]) for j in range(len(Y)) if j != i)[:k]
        c = collections.Counter(y for _, y in d).most_common(); hit += c[0][0] == Y[i]
    return hit / len(Y)
def test(fn, Y, n=1000):
    a = fn(Y); nl = []
    for _ in range(n):
        y = Y[:]; rng.shuffle(y); nl.append(fn(y))
    return a, float(np.mean(nl)), (sum(x >= a for x in nl) + 1) / (n + 1)
print("knn5", test(knn, Y))
K2 = json.load(open("/home/claude/linear-a-atlas/data/knowledge.json"))
other = {f["s"][2:] for f in K2["facts"] if f["p"] in ("in_linear_b_as", "function") and f["s"].startswith("w:")}
keep = [i for i, (w, k) in enumerate(X) if not (k == "person" and w not in other)]
M = M[keep]; Y2 = [Y[i] for i in keep]
print(collections.Counter(Y2)); print("no adapted-only persons", test(loo, Y2))
