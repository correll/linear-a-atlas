"""'Each archive kept books on different goods': shuffle whole tablets (faces merged) between sites rather than
single entries, since entries on one tablet are not independent."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, re, collections, random
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import numpy as np, aegean
sys.path.insert(0, ROOT + "/analysis"); from support import support
rng = random.Random(8)
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
def famof(t):
    return ("grain" if t.startswith("GRA") else "wine" if t.startswith("VIN") else "oil" if t.startswith("OLE") else "olives" if t.startswith("OLIV") else "figs" if t == "NI" else "cyperus" if t.startswith("CYP") else "people" if t.startswith("VIR") else None)
tabs = collections.defaultdict(collections.Counter); site = {}
for d in aegean.load("lineara"):
    if support(d) != "Tablet": continue
    cur = None; prev = None
    for t in d.tokens:
        k = t.kind.value
        if k == "logogram":
            f = famof(t.text)
            if f: cur = f
        elif k == "word": prev = t.text
        elif k == "numeral" and cur and prev not in ("KU-RO", "PO-TO-KU-RO") and re.fullmatch(r"\d+", t.text):
            tabs[base(d.id)][cur] += 1; site[base(d.id)] = d.meta.site
S = collections.Counter(site[t] for t in tabs)
keep = [t for t in tabs if S[site[t]] >= 3]
sites = sorted({site[t] for t in keep}); goods = sorted({g for t in keep for g in tabs[t]})
def chi(lab):
    M = np.zeros((len(sites), len(goods)))
    for t, s in zip(keep, lab):
        for g, n in tabs[t].items(): M[sites.index(s), goods.index(g)] += n
    E = M.sum(1, keepdims=True) * M.sum(0, keepdims=True) / M.sum()
    return float((((M - E) ** 2) / np.where(E > 0, E, 1)).sum())
lab = [site[t] for t in keep]; obs = chi(lab); null = []
for _ in range(5000):
    l2 = lab[:]; rng.shuffle(l2); null.append(chi(l2))
p = (sum(x >= obs for x in null) + 1) / 5001
print(len(keep), "tablets", sites, round(obs, 1), round(float(np.mean(null)), 1), p)
record("siteeconomy", "whole tablets shuffled", "holds" if p < 0.01 else "weakens",
       f"{len(keep)} tablets at {len(sites)} sites with 3+ tablets; commodity mix χ² {obs:.0f} against {np.mean(null):.0f} on average when whole tablets (faces merged) are moved between sites (p {p:.4f})", "analysis/robust/rb_siteeconomy.py")
