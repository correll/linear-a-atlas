"""Plan P25 U18 (pre-registered 08:18Z): scribal arithmetic with fractions. arith.run() cases (KU-RO / PO-TO-KU-RO totals
with 2+ preceding numerals in their section; match = some run ending just before the total sums to it) split by whether
the section's numerals include a fraction (or the total does). Per group: observed matches and a shuffled-total null
within the group (10,000). Prediction: fraction sections match less often than whole-number sections, both above
their nulls. Writes data/u18_fraction_arith.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import arith
from corpus_corrections import load_lineara
cases, obs, null = arith.run(list(load_lineara()), trials=10)
G = {"fraction": [c for c in cases if c["total"].denominator != 1 or any(v.denominator != 1 for v in c["prev"])],
     "whole": [c for c in cases if c["total"].denominator == 1 and all(v.denominator == 1 for v in c["prev"])]}
out = {}
for k, cs in G.items():
    o = sum(1 for c in cs if c["match"]); rng = random.Random(18); tots = [c["total"] for c in cs]; nl = []
    for _ in range(10000):
        sh = tots[:]; rng.shuffle(sh); nl.append(sum(1 for c, t in zip(cs, sh) if arith.suffix_match(t, c["prev"])))
    out[k] = dict(totals=len(cs), matches=o, rate=round(o / max(1, len(cs)), 3), null_mean=round(sum(nl) / len(nl), 2), p=round((sum(x >= o for x in nl) + 1) / 10001, 4),
                  matched_docs=[c["doc"] for c in cs if c["match"]])
    print(k, out[k])
json.dump(out, open(ROOT + "/data/u18_fraction_arith.json", "w"), indent=1)
