"""'Haghia Triada's entries are larger than Khania's' (site economy): one median per tablet (faces merged) instead of
every entry, Mann-Whitney between sites, for cyperus, figs and people."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, re, collections
sys.path.insert(0, ROOT + "/analysis/robust"); sys.path.insert(0, ROOT + "/analysis")
from record import record
from support import support
import numpy as np, aegean
from scipy.stats import mannwhitneyu
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
fam = lambda t: "cyperus" if t.startswith("CYP") else "figs" if t == "NI" else "people" if t.startswith("VIR") else None
V = collections.defaultdict(list)
for d in aegean.load("lineara"):
    if support(d) != "Tablet" or d.meta.site not in ("Haghia Triada", "Khania"): continue
    cur = None; prev = None
    for t in d.tokens:
        k = t.kind.value
        if k == "logogram":
            f = fam(t.text); cur = f if f else (None if t.text in ("GRA", "VIN", "OLE", "OLIV") or t.text.startswith(("GRA", "VIN", "OLE", "OLIV")) else cur)
        elif k == "word": prev = t.text
        elif k == "numeral" and cur and prev not in ("KU-RO", "PO-TO-KU-RO") and re.fullmatch(r"\d+", t.text):
            V[(d.meta.site, base(d.id), cur)].append(int(t.text))
out = []
for g in ("cyperus", "figs", "people"):
    a = [np.median(v) for (s, t, c), v in V.items() if c == g and s == "Haghia Triada"]
    b = [np.median(v) for (s, t, c), v in V.items() if c == g and s == "Khania"]
    if len(a) >= 2 and len(b) >= 2:
        p = mannwhitneyu(a, b, alternative="two-sided").pvalue
        out.append(f"{g}: Haghia Triada median of tablet medians {np.median(a):g} ({len(a)} tablets), Khania {np.median(b):g} ({len(b)}), p {p:.3f}")
        print(out[-1])
ps = [float(x.split("p ")[-1]) for x in out]
record("siteeconomy", "scale, one value per tablet", "holds" if sum(p < 0.05 for p in ps) >= 2 else "weakens", "; ".join(out), "analysis/robust/rb_sitescale.py")
