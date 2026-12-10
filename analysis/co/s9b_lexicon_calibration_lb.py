"""Plan S9b (pre-registered 11:30Z): honest confidence for the co/factors.py lexicon. On Linear B (Knossos + Pylos), hand key
(lb_gold.py mapped with factors.MAP_LB), leave-one-word-out: fit the Linear B likelihood tables (factors.table, probs with
m = 1e9, i.e. Linear B only) on all other gold words, compute the held-out word's posterior with a prior from the other
words, and record (spread bin, top kind, top probability, right?). Report the hit rate of 0.8+ calls per spread bin
('1' use vs 2+). Prediction: 0.8+ on 1-use words is right well under 80%. Writes data/s9b_lexicon_calibration_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, sys, io, contextlib
sys.path.insert(0, ROOT + "/analysis"); sys.path.insert(0, ROOT + "/analysis/co")
import aegean, factors as F
from lb_gold import GOLD
lb_docs = [d for d in aegean.load("damos") if d.id[:2] in ("KN", "PY")]
FB = F.extract(lb_docs, lambda i: i[:2], lambda i: " Z" in i)
gold = {w: F.MAP_LB[k] for w, k in GOLD.items() if k in F.MAP_LB and w in FB}
values = {f: sorted({FB[w][f] for w in FB}) for f in F.FACTORS}
rows = []
for w, k in gold.items():
    rest = {x: y for x, y in gold.items() if x != w}
    T, n = F.table(FB, rest); P = F.probs(T, n, T, n, 1e9, values)
    nn = collections.Counter(rest.values()); prior = {kk: (nn[kk] + 1) / (len(rest) + len(F.KINDS)) for kk in F.KINDS}
    po = F.posterior(FB[w], P, prior); best = max(po, key=po.get)
    rows.append((FB[w]["spread"], best, po[best], best == k))
out = {}
for b in sorted({r[0] for r in rows}):
    R = [r for r in rows if r[0] == b]; hi = [r for r in R if r[2] >= 0.8]
    out[b] = dict(words=len(R), at_80=len(hi), right_at_80=round(sum(r[3] for r in hi) / len(hi), 3) if hi else None, accuracy_all=round(sum(r[3] for r in R) / len(R), 3))
one = [r for r in rows if r[0] == "1" and r[2] >= 0.8]; more = [r for r in rows if r[0] != "1" and r[2] >= 0.8]
out["summary"] = dict(gold_words=len(rows), right_at_80_one_use=round(sum(r[3] for r in one) / len(one), 3) if one else None, n_one=len(one),
                      right_at_80_two_plus=round(sum(r[3] for r in more) / len(more), 3) if more else None, n_more=len(more))
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/s9b_lexicon_calibration_lb.json", "w"), indent=1)
