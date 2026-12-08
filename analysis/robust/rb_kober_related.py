"""Are the Kober word-end pairs related words? Pairs of words that differ only in the last sign: those that keep the
consonant (SA-RA / SA-RO) vs those that change it (SA-RA / SA-TI). If the consonant-keeping swaps are forms of one
word, they should share sites and kinds of text more often."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import sys, json, re, collections
sys.path.insert(0, ROOT + "/analysis/robust")
from record import record
from scipy.stats import fisher_exact
SY = re.compile(r"^[A-Z]{0,2}[AEIOU][₂₃]?$")
W = {w["word"]: w for w in json.load(open(ROOT + "/data/words.json"))}
def sites(w): return {s.strip() for s, _ in re.findall(r"([^;(]+?) \((\d+)\)", W[w]["sites"])}
def kind(w): return "R" if "Religious" in W[w]["groups"] else "A" if "Administrative" in W[w]["groups"] else "O"
cons = lambda s: re.match(r"^([A-Z]*?)[AEIOU]$", s.rstrip("₂₃")).group(1) or "Ø"
V = [w for w in W if "-" in w and all(SY.match(s) for s in w.split("-"))]
by = collections.defaultdict(list)
for w in V: by[tuple(w.split("-")[:-1])].append(w)
keep, change = [], []
for L in by.values():
    for i in range(len(L)):
        for j in range(i + 1, len(L)):
            a, b = L[i], L[j]
            (keep if cons(a.split("-")[-1]) == cons(b.split("-")[-1]) else change).append((a, b))
def stats(P): return sum(bool(sites(a) & sites(b)) for a, b in P), sum(kind(a) == kind(b) for a, b in P), len(P)
k, c = stats(keep), stats(change)
ps = fisher_exact([[k[0], k[2] - k[0]], [c[0], c[2] - c[0]]], alternative="greater")[1]
pk = fisher_exact([[k[1], k[2] - k[1]], [c[1], c[2] - c[1]]], alternative="greater")[1]
print(k, c, ps, pk)
record("kober", "are the consonant-keeping pairs related words?", "holds" if ps < 0.05 or pk < 0.05 else "weakens",
       f"word-end pairs that keep the consonant share a site in {k[0]} of {k[2]} cases ({k[0]/k[2]:.0%}), pairs that change it in {c[0]} of {c[2]} ({c[0]/c[2]:.0%}; p {ps:.2f}); same kind of text {k[1]/k[2]:.0%} vs {c[1]/c[2]:.0%} (p {pk:.2f})", "analysis/robust/rb_kober_related.py")
