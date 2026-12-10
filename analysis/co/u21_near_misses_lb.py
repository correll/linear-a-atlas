"""Plan P25 U21 (pre-registered 08:29Z): Linear B control for U20. Totals = to-so / to-sa / to-so-de / to-sa-de followed by
a number (logograms dropped from the stream, so "to-so GRA 10" counts), with 2+ numbers in their section (arith.totals conventions, previous total closes a section), Knossos and
Pylos pooled and per site. Balance = some run of 2+ entries ending just before the total sums to it; near miss = not
balancing and the closest such run differs by exactly 1. Null: totals shuffled among cases (10,000). U22: SKIPWORD=1 drops one word standing between a total word and
its number, writing data/u22_near_misses_lb.json. Writes
data/u21_near_misses_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, sys
from fractions import Fraction as Fr
sys.path.insert(0, ROOT + "/analysis"); import aegean, arith
W = ("to-so", "to-sa", "to-so-de", "to-sa-de")
def near(total, prev):
    if arith.suffix_match(total, prev): return False
    s = Fr(0); best = None
    for n, v in enumerate(reversed(prev), 1):
        s += v
        if n >= 2:
            d = abs(s - total); best = d if best is None or d < best else best
    return best == 1
out = {}
for site in ("KN", "PY", "both"):
    cases = []
    for d in aegean.load("damos"):
        if d.id[:2] not in ("KN", "PY") or (site != "both" and d.id[:2] != site): continue
        toks = [(t.kind.value, t.text) for t in d.tokens if t.kind.value not in ("separator", "logogram")]   # logograms dropped: "to-so GRA 10" reads as "to-so 10"
        if _os.environ.get("SKIPWORD"):   # U22: one word allowed between the total word and its number ("to-so-de pe-mo GRA 10")
            toks = [x for i, x in enumerate(toks) if not (x[0] == "word" and i > 0 and toks[i - 1][0] == "word" and toks[i - 1][1] in W and i + 1 < len(toks) and toks[i + 1][0] == "numeral")]
        for w, tot, prev in arith.totals(toks, words=W):
            if tot is not None and len(prev) >= 2 and all(p is not None for p in prev): cases.append((tot, prev))
    bal = sum(1 for t, p in cases if arith.suffix_match(t, p)); nm = sum(near(t, p) for t, p in cases)
    rng = random.Random(21); tots = [t for t, _ in cases]; nl = []; bl = []
    for _ in range(10000):
        sh = tots[:]; rng.shuffle(sh); nl.append(sum(near(t, p) for t, (_, p) in zip(sh, cases))); bl.append(sum(1 for t, (_, p) in zip(sh, cases) if arith.suffix_match(t, p)))
    out[site] = dict(totals=len(cases), balancing=bal, balance_null=round(sum(bl) / len(bl), 2), near_misses=nm, near_null=round(sum(nl) / len(nl), 2),
                     p_near=round((sum(x >= nm for x in nl) + 1) / 10001, 4))
    print(site, out[site], flush=True)
json.dump(out, open(ROOT + "/data/" + ("u22_near_misses_lb" if _os.environ.get("SKIPWORD") else "u21_near_misses_lb") + ".json", "w"), indent=1)
