"""Robustness for goodslexicon: (1) one site each (Haghia Triada vs Knossos); (2) guess threshold 40% and 70%;
(3) role lexicon without the 10 commonest words (KU-RO and other list words could carry the role result).
50 splits each, 10,000 draws per split."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, random, collections, sys
import numpy as np
sys.path.insert(0, ROOT + "/analysis/robust"); from record import record
G = open(ROOT + "/analysis/lexicon_cv.py").read(); G = G[:G.index("out = {}")]
ns = {}; exec(G, ns)
O = {o["id"]: o.get("site") for o in json.load(open(ROOT + "/data/objects.json"))}
def many(D, seed, k=50):
    R = [r for r in (ns["run"](D, random.Random(seed + i)) for i in range(k)) if r]
    return dict(splits=len(R), median_excess=round(float(np.median([r["excess"] for r in R])), 3), significant=sum(r["p"] < 0.05 for r in R), median_words=float(np.median([r["words"] for r in R])))
HT = ns["load"]("lineara", lambda i: O.get(i) == "Haghia Triada"); KN = ns["load"]("damos", lambda i: i[:2] == "KN")
kk = sorted(KN); rs = random.Random(4); KNs = {k: KN[k] for k in rs.sample(kk, len(HT))}
a, b = many(HT, 10), many(KNs, 20); print("HT", len(HT), a, "KN", b)
record("goodslexicon", "one site each (Haghia Triada vs Knossos at the same size)", "n/a" if b["median_words"] < 5 else ("holds" if b["median_excess"] > 2 * a["median_excess"] else "weakens"),
       f"Haghia Triada {len(HT)} documents: held-out excess {a['median_excess']:+.2f}, {a['significant']} of {a['splits']} splits; Knossos at the same size {b['median_excess']:+.2f}, {b['significant']} of {b['splits']} (median {b['median_words']:.0f} guessable words)", "analysis/robust/rb_goodslexicon.py")
src = ns["run"].__code__
res = {}
for thr in (0.4, 0.7):
    G2 = G.replace("if sh[c] >= 0.5", f"if sh[c] >= {thr}"); n2 = {}; exec(G2, n2)
    LA = n2["load"]("lineara", lambda i: True); LB = n2["load"]("damos", lambda i: i[:2] in ("KN", "PY")); kb = sorted(LB)
    RA = [r for r in (n2["run"](LA, random.Random(30 + i)) for i in range(50)) if r]
    RB = [r for r in (n2["run"]({k: LB[k] for k in random.Random(60 + i).sample(kb, len(LA))}, random.Random(90 + i)) for i in range(50)) if r]
    res[thr] = (float(np.median([r["excess"] for r in RA])), sum(r["p"] < 0.05 for r in RA), len(RA), float(np.median([r["excess"] for r in RB])), sum(r["p"] < 0.05 for r in RB), len(RB))
    print(thr, res[thr])
record("goodslexicon", "guess threshold 40% and 70%", "holds" if all(v[3] > 2 * v[0] for v in res.values()) else "weakens",
       "; ".join(f"{int(t * 100)}%: Linear A {v[0]:+.2f} ({v[1]} of {v[2]} splits), Linear B {v[3]:+.2f} ({v[4]} of {v[5]})" for t, v in res.items()), "analysis/robust/rb_goodslexicon.py")
# role lexicon without the 10 commonest words
R = open(ROOT + "/analysis/role_cv.py").read(); R = R[:R.index("LA = load(")]
nr = {}; exec(R, nr)
LA = nr["load"]("lineara", lambda i: True)
cnt = collections.Counter(w for v in LA.values() for w, _ in v); top = {w for w, _ in cnt.most_common(10)}
LA2 = {k: [x for x in v if x[0] not in top] for k, v in LA.items()}; LA2 = {k: v for k, v in LA2.items() if v}
RR = [r for r in (nr["run"](LA2, random.Random(400 + i)) for i in range(50)) if r]
acc = float(np.median([r["accuracy"] for r in RR])); nul = float(np.median([r["null"] for r in RR])); sig = sum(r["p"] < 0.05 for r in RR)
print("roles without top 10", sorted(top), acc, nul, sig, len(RR))
record("goodslexicon", "role lexicon without the 10 commonest words", "holds" if sig >= 0.8 * len(RR) else "weakens",
       f"leaving out {', '.join(sorted(top))}: held-out role right {acc:.0%} vs {nul:.0%} shuffled, {sig} of {len(RR)} splits", "analysis/robust/rb_goodslexicon.py")
