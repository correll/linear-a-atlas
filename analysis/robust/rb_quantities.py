"""Robustness of 'People are counted whole; goods are measured': tablet level (each tablet counted once per commodity,
faces merged) and by site."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, re, collections
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
import aegean
from scipy.stats import fisher_exact
base = lambda k: re.sub(r"[a-e]$", "", k.split("+")[0])
def famof(t):
    return ("grain" if t.startswith("GRA") else "wine" if t.startswith("VIN") else "oil" if t.startswith("OLE") else "olives" if t.startswith("OLIV") else "figs" if t == "NI" else "cyperus" if t.startswith("CYP") else "people" if t.startswith("VIR") else None)
E_ = []   # (tablet, site, commodity, has_fraction)
for d in aegean.load("lineara"):
    cur = None; prev = None
    for t in d.tokens:
        k = t.kind.value
        if k == "logogram":
            f = famof(t.text)
            if f: cur = f
        elif k == "word": prev = t.text
        elif k == "numeral" and cur and prev not in ("KU-RO", "PO-TO-KU-RO"):
            E_.append((base(d.id), d.meta.site, cur, not re.fullmatch(r"\d+", t.text)))
tab = collections.defaultdict(bool)
for tb, s, c, fr in E_: tab[(tb, s, c)] |= fr
def share(c, site=None):
    L = [v for (tb, s, cc), v in tab.items() if cc == c and (site is None or (s == site) == (site != "other") if site != "other" else s != "Haghia Triada")]
    return sum(L), len(L)
pp = share("people"); goods = [share(c) for c in ("cyperus", "wine", "oil", "figs", "grain")]
ga = sum(a for a, n in goods); gn = sum(n for a, n in goods)
p = fisher_exact([[pp[0], pp[1] - pp[0]], [ga, gn - ga]])[1]
record("quantities", "tablet level", "holds" if p < 0.05 and pp[0] / pp[1] < ga / gn / 3 else "weakens",
       f"tablets with any fraction: people {pp[0]} of {pp[1]}, goods {ga} of {gn} (Fisher p {p:.2g}); faces merged", "analysis/robust/rb_quantities.py")
ht = [v for (tb, s, c), v in tab.items() if s == "Haghia Triada"]; ot = [(c, v) for (tb, s, c), v in tab.items() if s != "Haghia Triada"]
pht = [v for (tb, s, c), v in tab.items() if s == "Haghia Triada" and c == "people"]; pot = [v for c, v in ot if c == "people"]
got = [v for c, v in ot if c != "people"]
record("quantities", "site split", "holds" if sum(pot) <= 0.2 * max(len(pot), 1) else "weakens",
       f"outside Haghia Triada: people tablets with fractions {sum(pot)} of {len(pot)}, goods {sum(got)} of {len(got)}; at Haghia Triada people {sum(pht)} of {len(pht)}", "analysis/robust/rb_quantities.py")
