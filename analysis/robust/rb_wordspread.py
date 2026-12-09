"""Robustness for 'wordspread' (formula and account terms Crete-wide, names local): the same permutation test with
Haghia Triada's documents left out, so the largest archive cannot drive the contrast. Records the result."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import sys, json, re, collections, numpy as np
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
from scipy import sparse
O = json.load(open(ROOT + "/data/objects.json")); L = json.load(open(ROOT + "/data/evidence.json"))["ledger"]
docs = collections.defaultdict(set); site = {}
for o in O:
    if o["site"] == "Haghia Triada": continue
    d = re.sub(r"[a-e]$", "", o["id"]); site[d] = o["site"]
    for w in (o.get("words") or "").split():
        if "-" in w and "[" not in w and "?" not in w: docs[d].add(w)
D = sorted(docs); di = {d: i for i, d in enumerate(D)}; S = sorted({site[d] for d in D}); si = {s: i for i, s in enumerate(S)}
occ = collections.defaultdict(list)
for d in D:
    for w in docs[d]: occ[w].append(di[d])
W = [w for w in occ if len(occ[w]) >= 2]
rows = [k for k, w in enumerate(W) for _ in occ[w]]; cols = [i for w in W for i in occ[w]]
P = sparse.csr_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(W), len(D)))
lab = np.array([si[site[d]] for d in D])
def nsites(l):
    Sm = np.zeros((len(D), len(S))); Sm[np.arange(len(D)), l] = 1
    return np.asarray((P @ Sm > 0).sum(1)).ravel()
def kind(w):
    e = L.get(w); return e["label"] if e and float(e["label_p"]) >= .8 else None
terms = np.array([kind(w) in ("transaction", "religious") for w in W]); names = np.array([kind(w) in ("person", "name") for w in W])
obs = nsites(lab); rng = np.random.default_rng(5); N = 10000; NU = np.empty((N, len(W)))
for i in range(N): NU[i] = nsites(rng.permutation(lab))
exp = NU.mean(0)
# per group: mean sites against the same words under shuffled site labels; p from the permutation distribution of the group mean
def grp(mask):
    o = obs[mask].mean(); nm = NU[:, mask].mean(1)
    return o, nm.mean(), float((nm <= o).mean()), float((nm >= o).mean())
nt = grp(names); tt = grp(terms)
# relative: excess of terms over names beyond chance
rel = (obs[terms] - exp[terms]).mean() - (obs[names] - exp[names]).mean()
nullrel = (NU[:, terms] - exp[terms]).mean(1) - (NU[:, names] - exp[names]).mean(1); prel = float((nullrel >= rel).mean())
print(len(W), terms.sum(), names.sum(), nt, tt, rel, prel)
ok = nt[2] < .05 and prel < .1
record("wordspread", "without Haghia Triada", "holds" if ok else "weakens",
       f"outside Haghia Triada ({len(D)} documents, {len(W)} repeated words): names and persons at {nt[0]:.2f} sites against {nt[1]:.2f} by chance (p less {nt[2]:.4f}); transaction and formula words {tt[0]:.2f} against {tt[1]:.2f}; their excess over names beyond chance p {prel:.3f} (only {int(terms.sum())} terms and {int(names.sum())} names repeat)", "analysis/robust/rb_wordspread.py")
