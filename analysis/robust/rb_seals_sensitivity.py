"""Sensitivity of the seal/mark association ('sealmarks', 'nodulemarks') to batch sealing: shrink every count in the
seal x mark-class table by a factor b (as if nodules came in batches of b identical ones) and find the batch size at
which the association stops being significant (chi-square p > 0.05)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, json, re, collections
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
from scipy.stats import chi2_contingency
import numpy as np
O = json.load(open(ROOT + "/data/objects.json"))
A, B = {"*301", "ZE"}, {"KA", "KU", "SI", "RO", "TE"}
T = collections.defaultdict(lambda: [0, 0])
allmarks = collections.defaultdict(collections.Counter)
for o in O:
    if o["site"] != "Haghia Triada" or o.get("object") != "Nodule" or not o.get("seal"): continue
    r = (o.get("reading") or "").strip()
    if r in A: T[o["seal"]][0] += 1
    elif r in B: T[o["seal"]][1] += 1
    if re.match(r"^(\*?\d+|[A-Z]{1,2}[₂₃]?)$", r): allmarks[o["seal"]][r] += 1
seals = [s for s, (a, b) in T.items() if a + b >= 5]
M = np.array([T[s] for s in seals], float)
print(len(seals), "seals; class A/B totals", M.sum(0))
res = {}
for b in (1, 2, 5, 10, 20, 40):
    X = np.maximum(np.round(M / b), 0)
    X = X[X.sum(1) > 0]
    if (X.sum(0) == 0).any(): res[b] = None; continue
    chi, p, dof, _ = chi2_contingency(X); res[b] = p
print(res)
lim = max([b for b, p in res.items() if p is not None and p < 0.05], default=None)
both = sum(1 for s in seals if T[s][0] and T[s][1])
record("sealmarks", "batch-size sensitivity", "holds" if lim and lim >= 10 else "weakens",
       f"{len(seals)} seals with 5+ nodules of either class; the seal x class association stays significant if every nodule stood for a batch of up to {lim} identical ones (chi-square p {res[lim]:.2g} at that size); only {both} of {len(seals)} seals use both classes", "analysis/robust/rb_seals_sensitivity.py")
# nodulemarks: KU/KA/SI/RO mix by seal
C = ["KU", "KA", "SI", "RO"]
S2 = [s for s in allmarks if sum(allmarks[s][c] for c in C) >= 8]
M2 = np.array([[allmarks[s][c] for c in C] for s in S2], float)
res2 = {}
for b in (1, 2, 3, 5, 8, 10):
    X = np.round(M2 / b); X = X[X.sum(1) > 0]; X = X[:, X.sum(0) > 0]
    if X.shape[0] < 2 or X.shape[1] < 2: res2[b] = None; continue
    res2[b] = chi2_contingency(X)[1]
print(res2)
lim2 = max([b for b, p in res2.items() if p is not None and p < 0.05], default=None)
record("nodulemarks", "batch-size sensitivity", "holds" if lim2 and lim2 >= 5 else "weakens",
       f"KU/KA/SI/RO mix across {len(S2)} seals stays significant if each nodule stood for a batch of up to {lim2} identical ones (p {res2[lim2]:.2g}); beyond that it is lost", "analysis/robust/rb_seals_sensitivity.py")
