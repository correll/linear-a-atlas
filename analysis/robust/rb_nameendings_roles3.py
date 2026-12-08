"""nameendings beyond the labelled lists: train the word-kind model WITHOUT the -RE/-RU feature on the outside
labels, predict the kind of every unlabelled word used 3+ times, and ask whether the predicted persons end in
-RE/-RU (or any -U) more often than the other predicted words, at Haghia Triada and elsewhere."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"   # repository root (set ATLAS_ROOT elsewhere)
import json, sys, collections, re
import numpy as np
from scipy.stats import fisher_exact
src = open(ROOT + "/analysis/roles3.py").read(); exec(src[:src.index("acc = loo(Y)")])
sys.path.insert(0, ROOT + "/analysis/robust"); from record import record
cols = [0, 1, 2, 3, 4, 5, 6, 7]       # all features except the ending
F0 = np.array([feat(w) for w, _ in X])[:, cols]; mu, sd = F0.mean(0), F0.std(0) + 1e-9
Ms = (F0 - mu) / sd; cents = {k: Ms[[j for j in range(len(Y)) if Y[j] == k]].mean(0) for k in set(Y)}
site_of = collections.defaultdict(collections.Counter)
for d in docs:
    for t in d.tokens:
        if t.kind.value == "word": site_of[t.text][d.meta.site] += 1
pred = {}
for w, s in st.items():
    if w in lab or s["n"] < 3 or "-" not in w: continue
    v = (np.array(feat(w))[cols] - mu) / sd
    pred[w] = min(cents, key=lambda k: np.linalg.norm(v - cents[k]))
SY = re.compile(r"^([A-Z]*?)([AEIOU])[₂₃]?$")
re_ru = lambda w: w.split("-")[-1] in ("RE", "RU"); any_u = lambda w: bool(SY.match(w.split("-")[-1])) and SY.match(w.split("-")[-1]).group(2) == "U"
out = {}
for scope, keep in (("all", lambda w: True), ("Haghia Triada", lambda w: site_of[w].most_common(1)[0][0] == "Haghia Triada"), ("other sites", lambda w: site_of[w].most_common(1)[0][0] != "Haghia Triada")):
    W = [w for w in pred if keep(w)]; P = [w for w in W if pred[w] == "person"]; Q = [w for w in W if pred[w] != "person"]
    r = {}
    for name, f in (("-RE/-RU", re_ru), ("any -U", any_u)):
        a, b = sum(map(f, P)), sum(map(f, Q))
        r[name] = dict(persons=f"{a} of {len(P)}", others=f"{b} of {len(Q)}", p=round(float(fisher_exact([[a, len(P) - a], [b, len(Q) - b]], alternative="greater")[1]), 4) if P and Q else None)
    out[scope] = r; print(scope, r)
json.dump(out, open(ROOT + "/data/nameendings_roles3.json", "w"), indent=1)
a = out["all"]; o = out["other sites"]
record("nameendings", "predicted persons beyond the lists (kind model without the ending feature)", "holds" if a["-RE/-RU"]["p"] is not None and a["-RE/-RU"]["p"] < 0.05 else "weakens",
       f"words predicted as persons from usage alone (no ending feature): -RE/-RU {a['-RE/-RU']['persons']} vs {a['-RE/-RU']['others']} other words (p {a['-RE/-RU']['p']}); any -U {a['any -U']['persons']} vs {a['any -U']['others']} (p {a['any -U']['p']}); outside Haghia Triada -RE/-RU {o['-RE/-RU']['persons']} vs {o['-RE/-RU']['others']} (p {o['-RE/-RU']['p']})",
       "analysis/robust/rb_nameendings_roles3.py")
