"""Batch-size sensitivity for 'Whether a nodule was written on depended on the seal' (seal x inscribed table)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, json
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import numpy as np
from scipy.stats import chi2_contingency
S = [r for r in json.load(open(ROOT + "/data/seal_practice.json")) if r["nodules"] >= 5]
M = np.array([[r["inscribed"], r["nodules"] - r["inscribed"]] for r in S], float)
res = {}
for b in (1, 2, 5, 10, 20, 40):
    X = np.round(M / b); X = X[X.sum(1) > 0]
    res[b] = chi2_contingency(X)[1] if (X.sum(0) > 0).all() and len(X) > 1 else None
print(res)
lim = max([b for b, p in res.items() if p is not None and p < 0.05], default=None)
never = [r for r in S if r["inscribed_pct"] <= 20]
record("sealpractice", "batch-size sensitivity", "holds" if lim and lim >= 5 else "weakens",
       f"{len(S)} seals; the seal x written table stays significant if each nodule stood for a batch of up to {lim} (p {res[lim]:.2g}); the never-written seals have {sum(r['nodules'] for r in never)} nodules between them", "analysis/robust/rb_sealpractice.py")
