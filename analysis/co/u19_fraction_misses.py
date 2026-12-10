"""Plan P25 U19 (pre-registered 08:19Z): the fraction KU-RO / PO-TO-KU-RO sections of U18 that do not balance. For each:
whether any token of the document is marked damaged or uncertain in the edition (brackets, '?', underdot), the full
section sum and the closest suffix-run sum to the total, and whether the closest miss is under 1. Descriptive; if 3+ of
the misses are under 1, the failures are fraction reading or rounding, not wrong totals. Writes data/u19_fraction_misses.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, re, sys
from fractions import Fraction as Fr
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import arith
from corpus_corrections import load_lineara
docs = {d.id: d for d in load_lineara()}
cases, _, _ = arith.run(list(docs.values()), trials=1)
out = []
for c in cases:
    frac = c["total"].denominator != 1 or any(v.denominator != 1 for v in c["prev"])
    if not frac or c["match"]: continue
    s = Fr(0); best = None
    for n, v in enumerate(reversed(c["prev"]), 1):
        s += v
        if n >= 2 and (best is None or abs(s - c["total"]) < abs(best[1] - c["total"])): best = (n, s)
    dmg = any(re.search(r"[\[\]?̣]", t.text) for t in docs[c["doc"]].tokens)
    r = dict(doc=c["doc"], word=c["word"], total=str(c["total"]), section_sum=str(sum(c["prev"])), closest_run=best[0], closest_sum=str(best[1]),
             miss=str(best[1] - c["total"]), under_one=abs(best[1] - c["total"]) < 1, damaged_or_uncertain=dmg)
    out.append(r); print(r)
res = dict(misses=out, under_one=sum(r["under_one"] for r in out), damaged=sum(r["damaged_or_uncertain"] for r in out))
print(res["under_one"], res["damaged"]); json.dump(res, open(ROOT + "/data/u19_fraction_misses.json", "w"), indent=1)
