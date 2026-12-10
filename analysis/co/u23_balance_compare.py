"""Plan P25 U23 (pre-registered 08:36Z): is Linear A arithmetic more often exact than Linear B's, each against its own
shuffled-total null? Cases: Linear A KU-RO / PO-TO-KU-RO (arith.run), Linear B to-so / to-sa / to-so-de / to-sa-de at
Knossos and Pylos (U22 conventions: logograms dropped, one word allowed between total word and number). Excess = (balancing
- mean balancing under shuffled totals) / cases. Bootstrap over cases (10,000; the null recomputed with 200 shuffles per
resample) for the difference Linear A minus Linear B. Prediction: no difference (95% interval covers 0).
U24: SINGLE=1 keeps only Linear B documents with at most one logogram family, writing
data/u24_balance_single_lb.json. Writes data/u23_balance_compare.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, random, sys
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean, arith
from corpus_corrections import load_lineara
LA = [(c["total"], c["prev"]) for c in arith.run(list(load_lineara()), trials=1)[0]]
W = ("to-so", "to-sa", "to-so-de", "to-sa-de"); LB = []
for d in aegean.load("damos"):
    if d.id[:2] not in ("KN", "PY"): continue
    if _os.environ.get("SINGLE") and len({__import__("re").split(r"[+:;\[]", t.text)[0] for t in d.tokens if t.kind.value == "logogram"}) > 1: continue   # U24: one logogram family only
    toks = [(t.kind.value, t.text) for t in d.tokens if t.kind.value not in ("separator", "logogram")]
    toks = [x for i, x in enumerate(toks) if not (x[0] == "word" and i > 0 and toks[i - 1][0] == "word" and toks[i - 1][1] in W and i + 1 < len(toks) and toks[i + 1][0] == "numeral")]
    for w, tot, prev in arith.totals(toks, words=W):
        if tot is not None and len(prev) >= 2 and all(p is not None for p in prev): LB.append((tot, prev))
def excess(cases, rng, n=200):
    obs = sum(1 for t, p in cases if arith.suffix_match(t, p)); tots = [t for t, _ in cases]; nl = 0
    for _ in range(n):
        sh = tots[:]; rng.shuffle(sh); nl += sum(1 for t, (_, p) in zip(sh, cases) if arith.suffix_match(t, p))
    return (obs - nl / n) / len(cases)
rng = random.Random(23); ea, eb = excess(LA, rng, 2000), excess(LB, rng, 2000); D = []
for _ in range(int(_os.environ.get("NBOOT", 2000))):
    a = [rng.choice(LA) for _ in LA]; b = [rng.choice(LB) for _ in LB]; D.append(excess(a, rng, 50) - excess(b, rng, 50))
D.sort(); lo, hi = D[int(0.025 * len(D))], D[int(0.975 * len(D))]
out = dict(linear_a_cases=len(LA), linear_b_cases=len(LB), excess_linear_a=round(ea, 3), excess_linear_b=round(eb, 3), difference=round(ea - eb, 3),
           ci95=[round(lo, 3), round(hi, 3)], bootstrap=len(D), covers_zero=bool(lo <= 0 <= hi))
print(out); json.dump(out, open(ROOT + "/data/" + ("u24_balance_single_lb" if _os.environ.get("SINGLE") else "u23_balance_compare") + ".json", "w"), indent=1)
