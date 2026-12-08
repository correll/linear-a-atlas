"""roles3: which kinds carry the accuracy? Leave-one-out confusion matrix, and the test repeated without each kind in
turn (3 kinds left), 10,000 label shuffles each."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, sys, collections
import numpy as np
src = open(ROOT + "/analysis/roles3.py").read(); exec(src[:src.index("acc = loo(Y)")])
sys.path.insert(0, ROOT + "/analysis/robust"); from record import record
rng = random.Random(12); M0, Y0 = M.copy(), Y[:]
def predict(Mx, Yx):
    ks = sorted(set(Yx)); y = np.array([ks.index(k) for k in Yx]); n = len(Yx)
    S = np.array([Mx[y == c].sum(0) for c in range(len(ks))]); Nn = np.array([(y == c).sum() for c in range(len(ks))], float)
    C = S[None].repeat(n, 0); NN = Nn[None].repeat(n, 0); C[np.arange(n), y] -= Mx; NN[np.arange(n), y] -= 1
    ok = NN > 0; C = C / np.where(ok, NN, 1)[:, :, None]; D = np.linalg.norm(C - Mx[:, None], axis=2); D[~ok] = np.inf
    return [ks[i] for i in D.argmin(1)]
P = predict(M0, Y0); conf = collections.Counter(zip(Y0, P))
kinds = sorted(set(Y0)); print("confusion (true -> predicted):")
for k in kinds: print(" ", k, {p: conf[(k, p)] for p in kinds})
recall = {k: round(conf[(k, k)] / Y0.count(k), 2) for k in kinds}; print("recall", recall)
res = {}
for drop in kinds:
    keep = [i for i, k in enumerate(Y0) if k != drop]; Mx = M0[keep]; Yx = [Y0[i] for i in keep]
    acc = np.mean([a == b for a, b in zip(predict(Mx, Yx), Yx)]); nl = np.empty(10000)
    for j in range(10000):
        y = Yx[:]; rng.shuffle(y); nl[j] = np.mean([a == b for a, b in zip(predict(Mx, y), y)])
    res[drop] = (round(float(acc), 3), round(float(nl.mean()), 3), float(((nl >= acc).sum() + 1) / 10001)); print("without", drop, res[drop])
record("roles3", "which kinds carry it (confusion matrix; each kind left out)", "holds" if all(v[2] < 0.01 for v in res.values()) else "weakens",
       "recall " + ", ".join(f"{k} {v:.0%}" for k, v in recall.items()) + "; without " + "; without ".join(f"{k}: {v[0]:.0%} vs {v[1]:.0%} (p {v[2]:.4f})" for k, v in res.items()),
       "analysis/robust/rb_roles3_classes.py")
