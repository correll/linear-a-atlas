"""Plan P15 G32: where does the shared-word tie help? Pylos (weights tuned on Knossos: shared-word 2, room 0.5;
signature calibrated on Knossos) and Knossos (calibrated on Pylos, same weights). Each document's shared-word degree =
number of other documents of its site sharing at least one word with it. Accuracy of signature-only vs full model by
degree bin (0, 1-5, 6-20, 21+). Writes data/fg_degree_lb.json."""
import os as _os; ROOT = _os.environ.get("ATLAS_ROOT") or "/home/claude/linear-a-atlas"
import json, collections, sys, io, contextlib
src = open(ROOT + "/analysis/co/factor_graph_lb.py").read().split("GRID_C = ")[0]
ns = {"__name__": "fg", "__file__": ROOT + "/analysis/co/factor_graph_lb.py"}
sys.path.insert(0, ROOT + "/analysis/co")
_os.environ.setdefault("RESTARTS", "1"); _os.environ.setdefault("SWEEPS", "6")
with contextlib.redirect_stdout(io.StringIO()): exec(compile(src, "fg", "exec"), ns)
D, calib, infer = ns["D"], ns["calib"], ns["infer"]
out = {}
for te, tr in (("PY", "KN"), ("KN", "PY")):
    TE = [x for x in D if x["site"] == te]; L = calib([x for x in D if x["site"] == tr])
    g0 = infer(TE, L, 1.0, 0, 0, 2); g1 = infer(TE, L, 1.0, 2.0, 0.5, 2)
    occ = collections.defaultdict(set)
    for i, x in enumerate(TE):
        for w in x["words"]: occ[w].add(i)
    deg = [len(set().union(*[occ[w] for w in x["words"]]) - {i}) if x["words"] else 0 for i, x in enumerate(TE)]
    b = lambda k: "0" if k == 0 else "1-5" if k <= 5 else "6-20" if k <= 20 else "21+"
    rows = collections.defaultdict(lambda: [0, 0, 0])
    for i, x in enumerate(TE):
        r = rows[b(deg[i])]; r[0] += 1; r[1] += g0[i] == x["truth"]; r[2] += g1[i] == x["truth"]
    out[te] = {k: dict(documents=n, signature=round(a / n, 3), full=round(c / n, 3), gain=round((c - a) / n, 3)) for k, (n, a, c) in sorted(rows.items())}
print(json.dumps(out, indent=1)); json.dump(out, open(ROOT + "/data/fg_degree_lb.json", "w"), indent=1)
