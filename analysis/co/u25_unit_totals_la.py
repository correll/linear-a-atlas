"""Plan P25 U25 (pre-registered 08:42Z): Linear A totals (arith.run cases) over unit sections (every number in the section
is 1) vs amount sections (any number above 1 or a fraction). Per group: balance rate and excess over the group's own
shuffled-total null (10,000). Prediction: unit sections balance more. Writes data/u25_unit_totals_la.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import arith
from corpus_corrections import load_lineara
cases = arith.run(list(load_lineara()), trials=1)[0]
G = {"unit": [c for c in cases if all(v == 1 for v in c["prev"])], "amount": [c for c in cases if not all(v == 1 for v in c["prev"])]}
out = {}
for k, cs in G.items():
    o = sum(1 for c in cs if c["match"]); rng = random.Random(25); tots = [c["total"] for c in cs]; nl = []
    for _ in range(10000):
        sh = tots[:]; rng.shuffle(sh); nl.append(sum(1 for c, t in zip(cs, sh) if arith.suffix_match(t, c["prev"])))
    m = sum(nl) / len(nl)
    out[k] = dict(totals=len(cs), balancing=o, rate=round(o / max(1, len(cs)), 3), null_mean=round(m, 2), excess_per_total=round((o - m) / max(1, len(cs)), 3),
                  p=round((sum(x >= o for x in nl) + 1) / 10001, 4), docs=[c["doc"] for c in cs])
    print(k, out[k])
json.dump(out, open(ROOT + "/data/u25_unit_totals_la.json", "w"), indent=1)
