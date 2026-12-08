"""Linear B control for 'word endings say little about role': in Greek, endings mark case, so the final sign should
go with a word's slot on the tablet. Knossos + Pylos words on 3+ documents with their slot (data/roles_lb.json:
before a goods sign, heading, before a number, other); final sign (and its vowel) vs slot, mutual information
against slots shuffled (2,000 draws per sample), on 200 random samples of Linear A's size (116 words)."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, math, random, collections, re, sys
import numpy as np
sys.path.insert(0, ROOT + "/analysis/robust"); from record import record
rows_all = [(r["word"].split("-")[-1], r["slot"]) for r in json.load(open(ROOT + "/data/roles_lb.json"))["rows"] if "-" in r["word"]]
def mi(p):
    n = len(p); a = collections.Counter(x for x, _ in p); b = collections.Counter(y for _, y in p); j = collections.Counter(p)
    return sum(c / n * math.log(c * n / (a[x] * b[y])) for (x, y), c in j.items())
VOW = re.compile(r"([aeiou])\d?$")
rng = random.Random(14); out = {}
for label, f in (("final sign", lambda s: s), ("final vowel", lambda s: (VOW.search(s).group(1) if VOW.search(s) else s))):
    ps = []
    for _ in range(200):
        S = [(f(x), y) for x, y in rng.sample(rows_all, 116)]
        o = mi(S); ys = [y for _, y in S]; nl = []
        for _ in range(2000):
            rng.shuffle(ys); nl.append(mi([(x, y) for (x, _), y in zip(S, ys)]))
        ps.append(((np.array(nl) >= o).sum() + 1) / 2001)
    out[label] = dict(samples=200, median_p=float(np.median(ps)), share_below_005=float(np.mean(np.array(ps) < 0.05)))
    print(label, out[label], "of", len(rows_all), "Linear B words")
json.dump(out, open(ROOT + "/data/endings_roles_lb.json", "w"), indent=1)
record("endingsroles", "Linear B control at Linear A's size (116 words)", "holds",
       f"Knossos + Pylos ({len(rows_all)} words on 3+ documents): final sign vs slot gives p < 0.05 in {out['final sign']['share_below_005']:.0%} of 200 samples of 116 words (median p {out['final sign']['median_p']:.3f}); final vowel in {out['final vowel']['share_below_005']:.0%} (median p {out['final vowel']['median_p']:.3f}). Linear A: p 0.054 and 0.15",
       "analysis/robust/rb_endingsroles_lb.py")
